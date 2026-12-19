"""Windows의 로컬 경로를 한 단계씩 열고 검사하는 읽기 전용 도우미."""

import ctypes
from ctypes import wintypes
import msvcrt
import os
from pathlib import Path
import stat


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
create_file = kernel.CreateFileW
create_file.restype = wintypes.HANDLE
create_file.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
close_handle = kernel.CloseHandle
close_handle.argtypes = (wintypes.HANDLE,)
INVALID_HANDLE = ctypes.c_void_p(-1).value
OPEN_EXISTING = 3
OPEN_REPARSE_POINT = 0x00200000
BACKUP_SEMANTICS = 0x02000000  # 디렉터리 핸들
SHARE_READ_WRITE = 3
GENERIC_READ = 0x80000000


def child(parent, name):
    # 드라이브·절대 경로·대체 데이터 스트림이 상위 경로를 대체하지 않도록 한다.
    if not name or any(c in name for c in "/\\:") or name.endswith((" ", ".")):
        raise OSError("invalid file name")
    stem = name.split(".", 1)[0].rstrip().upper()
    if stem in {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} or (
        len(stem) == 4 and stem[:3] in ("COM", "LPT") and stem[3] in "0123456789¹²³"
    ):
        raise OSError("reserved device name")
    return parent / name


def metadata(path):
    info = path.lstat()
    if info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise OSError("reparse point")
    return info


def open_entry(path, *, folder):
    # 디렉터리를 내려가는 동안 이름 교체를 허용하지 않는다. 링크 자체를 열고
    # 핸들을 유지한 채 재분석 지점을 거부하므로 링크 대상의 내용을 읽지 않는다.
    flags = OPEN_REPARSE_POINT | (BACKUP_SEMANTICS if folder else 0)
    handle = create_file(str(path), GENERIC_READ, SHARE_READ_WRITE,
                         None, OPEN_EXISTING, flags, None)
    if handle == INVALID_HANDLE:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        info = metadata(path)
        if not (stat.S_ISDIR(info.st_mode) if folder else stat.S_ISREG(info.st_mode)):
            raise OSError("wrong entry type")
        if folder:
            return handle
        return msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        close_handle(handle)
        raise


def directory_path(path, parent):
    if parent is not None:
        return child(parent, path)
    # 검증한 로컬 드라이브에만 확장 경로 접두어를 붙인다. 경로 길이 때문에
    # 실제 파일을 '조회 도중 사라짐'으로 오인하지 않도록 열기와 열거에 같이 쓴다.
    root = Path(path)
    if not root.is_absolute() or len(root.drive) != 2 or root.drive[1] != ":" or ".." in root.parts:
        raise OSError("local drive required")
    return Path("\\\\?\\" + str(root))
