"""Read bounded snapshots and pinned Git evidence for an ontology query."""

from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, field
import errno
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "harness" / "checks"))
from pre_commit import data_rules, protected_rule


class Unknown(Exception):
    def __init__(self, reason, **details):
        self.reason = reason
        self.details = details


class MappingError(Exception):
    pass


@dataclass
class Budget:
    max_files: int = 2_000
    single_bytes: int = 5 * 1024**2
    total_bytes: int = 64 * 1024**2
    seconds: float = 60
    clock: object = time.monotonic
    started: float = field(init=False)
    files: int = 0
    used: int = 0

    def __post_init__(self):
        self.started = self.clock()

    def remaining(self):
        left = self.seconds - (self.clock() - self.started)
        if left <= 0:
            raise Unknown("limit", limit="time")
        return left

    def add_file(self):
        self.remaining()
        self.files += 1
        if self.files > self.max_files:
            raise Unknown("limit", limit="files")

    def read(self, file):
        self.remaining()
        before = os.fstat(file.fileno())
        size = before.st_size
        room = min(self.single_bytes, self.total_bytes - self.used)
        self.check_size(size)
        data = file.read(room + 1)
        self.check_size(len(data))
        self.used += len(data)
        after = os.fstat(file.fileno())
        if (size, before.st_mtime_ns, before.st_ctime_ns) != (
            len(data), after.st_mtime_ns, after.st_ctime_ns
        ):
            raise OSError("file changed while reading")
        self.remaining()
        return data, bool(before.st_mode & stat.S_IXUSR)

    def check_size(self, size):
        if size > self.single_bytes:
            raise Unknown("limit", limit="single_bytes")
        if size + self.used > self.total_bytes:
            raise Unknown("limit", limit="total_bytes")


def unavailable(repo=None):
    details = {"stage": "source" if repo else "input"}
    if repo:
        details["repo"] = repo
    return Unknown("unavailable", **details)


def physical_path(path):
    """Normalize macOS's system aliases without resolving user-controlled links."""
    path = Path(path).absolute()
    if sys.platform == "darwin" and path.parts[1:2] in (("tmp",), ("var",)):
        path = Path("/private").joinpath(*path.parts[1:])
    return path


if os.name == "nt":
    import windows_io
else:
    DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK


def entry_stat(fd, name):
    if os.name == "nt":
        return windows_io.metadata(windows_io.child(fd, name))
    return os.stat(name, dir_fd=fd, follow_symlinks=False)


@contextmanager
def directory(path, parent=None):
    if os.name == "nt":
        target = windows_io.directory_path(path, parent)
        handle = windows_io.open_entry(target, folder=True)
        try:
            yield target
        finally:
            windows_io.close_handle(handle)
        return
    fd = os.open(path, DIR_FLAGS, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def has_git(fd):
    try:
        entry_stat(fd, ".git")
    except FileNotFoundError:
        return False
    return True


@contextmanager
def descend(fd, parts, *, source):
    if not parts:
        yield fd
        return
    # Iterate so deep source trees do not consume the Python recursion limit.
    with ExitStack() as opened:
        for part in parts:
            try:
                fd = opened.enter_context(directory(part, fd))
            except OSError as exc:
                if source and exc.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP):
                    yield None
                    return
                raise
            if source and has_git(fd):
                yield None
                return
        yield fd


@contextmanager
def regular_file(fd, name):
    try:
        metadata = entry_stat(fd, name)
        if not stat.S_ISREG(metadata.st_mode):
            yield None
            return
        if os.name == "nt":
            descriptor = windows_io.open_entry(windows_io.child(fd, name), folder=False)
        else:
            descriptor = os.open(name, FILE_FLAGS, dir_fd=fd)
    except (FileNotFoundError, IsADirectoryError):
        yield None
        return
    with os.fdopen(descriptor, "rb") as file:
        yield file if stat.S_ISREG(os.fstat(descriptor).st_mode) else None


@contextmanager
def absolute_directory(path):
    if ".." in path.parts:
        raise OSError("parent component")
    with directory(path.anchor) as root, descend(root, path.parts[1:], source=False) as fd:
        yield fd


def read_config(path, budget):
    try:
        with absolute_directory(path.parent) as fd, regular_file(fd, path.name) as file:
            if file is None:
                raise unavailable()
            return budget.read(file)
    except OSError:
        raise unavailable() from None


def protection(config):
    globs, _ = data_rules(config)
    if globs is None:
        raise Unknown("invalid_policy")
    return globs


def protected(path, globs):
    parts = [path, *(parent.as_posix() for parent in PurePosixPath(path).parents
                     if parent != PurePosixPath("."))]
    return protected_rule(parts, globs, []) is not None


def plain(path):
    return not path.is_symlink() and not getattr(path.lstat(), "st_file_attributes", 0) & 1024


def is_relative_file(path):
    return all(part not in ("", ".", "..", ".git") for part in path.split("/"))


def git_env():
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(
        GIT_OPTIONAL_LOCKS="0",
        GIT_NO_LAZY_FETCH="1",
        GIT_ALLOW_PROTOCOL="",
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_TERMINAL_PROMPT="0",
        LC_ALL="C",
    )
    return env


GIT_FLAGS = ("--no-pager", "--no-replace-objects", "--literal-pathspecs",
             "-c", "core.fsmonitor=false", "-c", "core.attributesFile=/dev/null",
             "-c", "core.excludesFile=/dev/null", "-c", "core.untrackedCache=false",
             "-c", "mailmap.file=/dev/null", "-c", "blame.ignoreRevsFile=")
if os.name == "nt":
    # Python이 읽은 긴 경로를 Git의 ignore 검사와 blame에서도 같은 범위로 취급한다.
    GIT_FLAGS += ("-c", "core.longpaths=true")
SHA = re.compile(rb"[a-f0-9]{40}(?:[a-f0-9]{24})?")


def metadata_bytes(fd, name):
    # Only small Git control files enter memory. Git objects and indexes stay
    # with Git and are not part of the source/config analysis byte count.
    with regular_file(fd, name) as file:
        if file is None:
            raise OSError("invalid Git metadata")
        data = file.read(1024 * 1024 + 1)
        if len(data) > 1024 * 1024 or b"\0" in data:
            raise OSError("invalid Git metadata")
        return data


def check_git_entry(fd, name, path, globs):
    if protected(path, globs):
        raise OSError("restricted Git metadata")
    mode = entry_stat(fd, name).st_mode
    if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
        raise OSError("invalid Git metadata")
    return stat.S_ISDIR(mode)


def check_git_tree(fd, prefix, globs, budget):
    # Includes loose and packed object names, symbolic refs and pack indexes.
    for name in os.listdir(fd):
        budget.remaining()
        path = f"{prefix}/{name}"
        if path.lower() in (".git/objects/info/alternates", ".git/objects/info/http-alternates"):
            raise OSError("alternate Git object store")
        if check_git_entry(fd, name, path, globs):
            with directory(name, fd) as child:
                check_git_tree(child, path, globs, budget)


@dataclass
class Repository:
    name: str
    root: Path
    budget: Budget
    head: str = ""
    tree: dict = field(default_factory=dict)
    restricted_metadata: set = field(default_factory=set)

    def git(self, *args, allow_one=False, payload=None, excludes=os.devnull, cwd=None):
        # check-ignore rejects literal pathspec magic. Feed only ./-prefixed paths via stdin.
        flags = GIT_FLAGS
        if args[0] == "check-ignore":
            overrides = {"--literal-pathspecs": "--no-literal-pathspecs",
                         "core.excludesFile=/dev/null": f"core.excludesFile={excludes}"}
            flags = tuple(overrides.get(flag, flag) for flag in flags)
        try:
            env = git_env()
            if cwd is None:
                # A malformed checkout must not trigger parent discovery.
                env.update(GIT_DIR=str(self.root / ".git"), GIT_WORK_TREE=str(self.root))
            result = subprocess.run(
                ["git", *flags, *args], cwd=cwd or self.root, env=env,
                stdin=subprocess.DEVNULL if payload is None else None, input=payload,
                capture_output=True, timeout=self.budget.remaining(),
            )
        except subprocess.TimeoutExpired:
            raise Unknown("limit", limit="time") from None
        except OSError:
            raise unavailable(self.name) from None
        self.budget.remaining()
        # Git may skip an unreadable directory or ignore file with only a warning,
        # even when check-ignore returns the normal "no match" code.
        if result.stderr and args[0] in ("check-ignore", "ls-files"):
            raise unavailable(self.name)
        if result.returncode and not (allow_one and result.returncode == 1):
            raise unavailable(self.name)
        return result.stdout

    def check_metadata(self, fd, globs):
        # Inspect local configuration before any Git process can discover it.
        # Parse only key names, with includes off, outside the checkout.
        for name in os.listdir(fd):
            self.budget.remaining()
            path = f".git/{name}"
            if name.lower() in ("refs", "objects", "reftable"):
                check_git_entry(fd, name, path, globs)
                with directory(name, fd) as child:
                    check_git_tree(child, path, globs, self.budget)
            elif name.lower() in ("config", "config.worktree"):
                check_git_entry(fd, name, path, globs)
                self.check_config(metadata_bytes(fd, name))
            elif name.lower() in ("head", "index", "packed-refs", "shallow", "commondir") or name.lower().startswith("sharedindex."):
                check_git_entry(fd, name, path, globs)
            elif name.lower() == "info":
                self.check_info(fd, globs)

    def check_info(self, fd, globs):
        # info/exclude is optional and guarded separately for untracked files.
        with directory("info", fd) as info:
            for name in os.listdir(info):
                if name.lower() in ("attributes", "grafts", "sparse-checkout"):
                    check_git_entry(info, name, f".git/info/{name}", globs)

    def check_config(self, data):
        keys = self.git("config", "--no-includes", "--file", "-", "--null", "--name-only", "--list",
                        payload=data, cwd=self.root.anchor)
        for key in keys.split(b"\0"):
            if key.lower().startswith((b"include.", b"includeif.")) or key.lower() in (b"core.worktree", b"mailmap.blob"):
                raise unavailable(self.name)

    def check_git_root(self, fd, globs):
        metadata = entry_stat(fd, ".git")
        # A gitfile points at another checkout's administrative area.
        # Never open that target, even to inspect its config.
        if stat.S_ISREG(metadata.st_mode):
            raise unavailable(self.name)
        if not stat.S_ISDIR(metadata.st_mode):
            raise MappingError("저장소 루트가 필요합니다")
        try:
            with directory(".git", fd) as admin:
                if any(name.lower() == "commondir" for name in os.listdir(admin)):
                    raise unavailable(self.name)
                self.check_metadata(admin, globs)
        except (OSError, RecursionError):
            raise unavailable(self.name) from None

    def pin(self, globs, roots):
        # Git reads the worktree marker and repository metadata on its own.
        # Reject protected inputs before even asking Git to identify HEAD.
        required = (".git", ".git/config", ".git/HEAD", ".git/index", ".git/objects", ".git/refs")
        if any(protected(path, globs) for path in required):
            raise unavailable(self.name)
        try:
            with absolute_directory(self.root) as fd:
                # Lexically different names can refer to the same directory on
                # case-insensitive volumes. Compare the opened roots, not labels.
                root = fd.stat() if os.name == "nt" else os.fstat(fd)
                identity = root.st_dev, root.st_ino
                if identity in roots:
                    raise MappingError("서로 다른 저장소에는 각각 다른 경로가 필요합니다")
                roots.add(identity)
                self.check_git_root(fd, globs)
        except FileNotFoundError:
            if self.root.is_dir():
                raise MappingError("저장소 루트가 필요합니다") from None
            raise unavailable(self.name) from None
        except OSError:
            raise unavailable(self.name) from None
        if self.git("rev-parse", "--show-prefix").strip():
            raise MappingError("저장소 루트가 필요합니다")
        self.check_promisor()
        head = self.git("rev-parse", "--verify", "--quiet", "HEAD^{commit}", allow_one=True).strip()
        if not head:
            raise Unknown("no_head", repo=self.name)
        self.head = head.decode("ascii")
        self.tree = tree_entries(self.git("ls-tree", "-rz", self.head))

    def check_promisor(self):
        # Git versions predating GIT_NO_LAZY_FETCH can fetch missing promisor objects.
        settings = self.git("config", "--null", "--get-regexp",
                            r"^(extensions\.partialclone|remote\..*\.promisor)$", allow_one=True)
        for entry in settings.split(b"\0"):
            key, _, value = entry.partition(b"\n")
            if key == b"extensions.partialclone" or (key and value.lower() not in (
                b"false", b"no", b"off", b"0", b""
            )):
                raise unavailable(self.name)

    def check_metadata_path(self, path, globs):
        if path.lower().endswith((".gitignore", ".gitattributes", ".mailmap")) and protected(path, globs):
            self.restricted_metadata.add(path.lower())

    def worktree_files(self, globs, tracked):
        # Names alone need no Git ignore decision. Consult the rules only
        # for untracked Python candidates or an inaccessible directory that
        # might contain one. An allowed tracked file always requires access.
        required = {parent.as_posix() for path in tracked for parent in PurePosixPath(path).parents}
        pending = [()]
        with absolute_directory(self.root) as root:
            while pending:
                self.budget.remaining()
                parts = pending.pop()
                try:
                    with descend(root, parts, source=True) as fd:
                        if fd is not None:
                            yield from self.entries(fd, parts, globs, pending)
                except PermissionError:
                    path = "/".join(parts)
                    if not path or path in required or path not in self.ignored_paths({path}, globs):
                        raise

    def entries(self, fd, parts, globs, children):
        with os.scandir(fd) as entries:
            for entry in entries:
                self.budget.remaining()
                if entry.name.lower() == ".git":
                    continue
                path = "/".join((*parts, entry.name))
                self.check_metadata_path(path, globs)
                if protected(path, globs):
                    continue
                # 저장소 내부의 정션은 POSIX의 심볼릭 링크와 같이 탐색에서 제외한다.
                # 명시한 저장소 루트나 Git 메타데이터의 정션은 여전히 조회 전체를 중단한다.
                if os.name == "nt" and (entry.stat(follow_symlinks=False).st_file_attributes
                                        & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                    continue
                if entry.is_dir(follow_symlinks=False):
                    children.append((*parts, entry.name))
                elif path.endswith(".py") and entry.is_file(follow_symlinks=False):
                    yield path

    def python_paths(self, globs):
        tracked = set()
        for entry in self.git("ls-files", "--cached", "-z").split(b"\0"):
            self.budget.remaining()
            path = os.fsdecode(entry)
            self.check_metadata_path(path, globs)
            if path.endswith(".py") and not protected(path, globs):
                tracked.add(path)
        try:
            paths = set(self.worktree_files(globs, tracked))
        except OSError:
            raise unavailable(self.name) from None
        return sorted(paths - self.ignored_paths(paths - tracked, globs))

    def guard_metadata(self, path, filename):
        if self.restricted_metadata and any(
            str(parent / filename).lower() in self.restricted_metadata for parent in PurePosixPath(path).parents
        ):
            raise unavailable(self.name)

    def guard_info_exclude(self, globs):
        # A linked worktree may share another checkout's ignore rules. Never
        # probe that file, or ask check-ignore to read it, outside this root.
        raw = self.git("rev-parse", "--path-format=absolute", "--git-path", "info/exclude")
        path = physical_path(Path(os.fsdecode(raw.removesuffix(b"\n"))))
        if not path.is_relative_to(self.root) or ".." in path.parts:
            raise unavailable(self.name)
        relative = path.relative_to(self.root).as_posix()
        try:
            with absolute_directory(path.parent) as fd:
                # Stat without following links. Absent optional rules have no
                # effect, but even a dangling link must not be treated as absent.
                entry_stat(fd, path.name)
                if protected(".git/info/exclude", globs) or protected(relative, globs):
                    raise unavailable(self.name)
                with regular_file(fd, path.name) as file:
                    if file is None:
                        raise unavailable(self.name)
        except FileNotFoundError:
            return
        except OSError:
            raise unavailable(self.name) from None

    def custom_excludes(self, globs):
        # The final value is our -c override. The preceding entry, if present,
        # is Git's effective setting, including any worktree-specific override.
        raw = self.git("config", "--null", "--path", "--get-all", "core.excludesFile")
        values = raw.split(b"\0")
        if values[-2:] != [b"/dev/null", b""]:
            raise unavailable(self.name)
        if len(values) == 2 or values[-3] in (b"/dev/null", os.fsencode(os.devnull)):
            return "/dev/null"
        path = physical_path(self.root / os.fsdecode(values[-3]))
        if not path.is_relative_to(self.root):
            raise unavailable(self.name)
        relative = path.relative_to(self.root).as_posix()
        if not is_relative_file(relative) or protected(relative, globs):
            raise unavailable(self.name)
        with self.source_file(relative) as file:
            if file is None:
                raise unavailable(self.name)
        return path

    def ignored_paths(self, paths, globs):
        if not paths:
            return set()
        self.guard_info_exclude(globs)
        excludes = self.custom_excludes(globs)
        # Check each parent before its descendants. A rule that excludes a
        # directory makes every nested ignore file irrelevant to this query.
        active = {path: path.split("/") for path in paths}
        ignored = set()
        depth = 1
        while active:
            level = {path: "/".join(parts[:depth]) for path, parts in active.items()}
            excluded = self.check_ignore(set(level.values()), excludes)
            for path, prefix in level.items():
                if prefix in excluded:
                    ignored.add(path)
                if prefix in excluded or prefix == path:
                    del active[path]
            depth += 1
        return ignored

    def check_ignore(self, paths, excludes):
        for path in paths:
            self.budget.remaining()
            self.guard_metadata(path, ".gitignore")
        payload = b"".join(b"./" + os.fsencode(path) + b"\0" for path in sorted(paths))
        raw = self.git("check-ignore", "--no-index", "-z", "--stdin", payload=payload, allow_one=True,
                       excludes=excludes)
        return {os.fsdecode(entry[2:]) for entry in raw.split(b"\0") if entry}

    @contextmanager
    def source_file(self, path):
        parts = path.split("/")
        try:
            with absolute_directory(self.root) as root:
                with descend(root, parts[:-1], source=True) as parent:
                    if parent is None:
                        yield None
                    else:
                        with regular_file(parent, parts[-1]) as file:
                            yield file
        except OSError:
            raise unavailable(self.name) from None

    def read_source(self, path):
        with self.source_file(path) as file:
            if file is not None:
                self.budget.add_file()
                return self.budget.read(file)
        return None

    def changed(self, path, snapshot):
        data, executable = snapshot
        entry = self.tree.get(path)
        if not entry or entry[0] not in (b"100644", b"100755"):
            return True
        # Windows 작업 트리에서는 Git 실행 비트가 보존되지 않는다. POSIX에서는 모드도 대조한다.
        if os.name != "nt" and executable != (entry[0] == b"100755"):
            return True
        algorithm = "sha1" if len(self.head) == 40 else "sha256"

        def matches(content):
            digest = hashlib.new(algorithm, f"blob {len(content)}\0".encode("ascii"))
            digest.update(content)
            return digest.hexdigest() == entry[1]

        if matches(data):
            return False
        # Windows의 전체 CRLF 변환은 행과 코드가 동일하다. 혼합 줄바꿈과 실제 편집은 제외한다.
        if os.name == "nt" and b"\r\n" in data and data.count(b"\n") == data.count(b"\r\n"):
            return not matches(data.replace(b"\r\n", b"\n"))
        return True

    def blame(self, path, lines):
        """Read only blame metadata for the matched lines at the pinned revision."""
        self.guard_metadata(path, ".gitattributes")
        self.guard_metadata(path, ".mailmap")
        evidence = {}
        lines = sorted(set(lines))
        for index in range(0, len(lines), 128):
            group = lines[index:index + 128]
            ranges = [f"-L{line},{line}" for line in group]
            raw = self.git("blame", "--no-follow", "--incremental", "--no-textconv", "--root",
                           *ranges, self.head, "--", path)
            evidence.update(blame_entries(raw))
        if not set(lines) <= evidence.keys():
            raise unavailable(self.name)
        return evidence


def tree_entries(raw):
    entries = {}
    for entry in raw.split(b"\0"):
        if entry:
            metadata, path = entry.split(b"\t", 1)
            mode, kind, oid = metadata.split()
            if kind == b"blob":
                entries[os.fsdecode(path)] = mode, oid.decode("ascii")
    return entries


# CP-32: issue evidence comes from the leading ticket token of a local commit.
ISSUE_PREFIX = re.compile(rb"\[#([1-9][0-9]*)\](?=\s|$)")


def blame_entries(raw):
    summaries = {}
    entries = {}
    for row in raw.split(b"\n"):
        fields = row.split()
        if len(fields) == 4 and SHA.fullmatch(fields[0]):
            oid = fields[0].decode("ascii")
            first, count = int(fields[2]), int(fields[3])
        elif row.startswith(b"summary "):
            match = ISSUE_PREFIX.match(row[8:])
            # 같은 커밋이 여러 행 묶음에 등장해도 blame은 요약을 한 번만 줄 수 있다. 커밋별로 이슈 번호를 기억한다.
            summaries[oid] = match[1].decode("ascii") if match else None
        elif row.startswith(b"filename "):
            entries.update((line, (oid, summaries.get(oid))) for line in range(first, first + count))
    return entries
