"""시험용 명령 대역을 PATH 폴더에 만든다 (F-PL-24·F-PL-26 project-start).

제품 코드는 `glab`을 이름으로 부른다. Windows에서 Python의 하위 프로세스는 `.exe`만 이름으로 찾으므로
POSIX에서는 shebang 스크립트, Windows에서는 Python 설치본의 pip에 든 distlib 실행기(t64.exe)에
스크립트 zip을 붙인 실행 파일을 만든다(pip이 console script를 만드는 방식과 같다). 새 도구는 설치하지 않는다.
실행기를 찾지 못하면 RuntimeError — 부른 쪽은 미확인으로 멈춘다.
"""

from __future__ import annotations

import importlib.util
import io
import os
import sys
import zipfile
from pathlib import Path


def launcher() -> bytes:
    spec = importlib.util.find_spec("pip")
    if spec is None or spec.origin is None:
        raise RuntimeError("pip의 distlib 실행기를 찾지 못함")
    path = Path(spec.origin).parent / "_vendor/distlib/t64.exe"
    if not path.is_file():
        raise RuntimeError("pip의 distlib 실행기를 찾지 못함")
    return path.read_bytes()


def make_cli(folder: Path, name: str, script: Path) -> Path:
    """`folder/name`(Windows는 `name.exe`): 받은 인자로 `script`를 `__main__`으로 실행한다."""
    folder.mkdir(parents=True, exist_ok=True)
    # runpy.run_path는 sys.argv[0]을 스크립트 경로로 바꾼다. 대역이 argv[0]의 이름(gh·glab)으로 동작을 고르므로
    # 직접 compile·exec해서 argv[0]을 명령 이름으로 둔다.
    body = (f"import sys\nsys.argv[0] = {name!r}\nsys.dont_write_bytecode = True\n"
            f"path = {str(script)!r}\n"
            "with open(path, encoding='utf-8') as source:\n"
            "    code = compile(source.read(), path, 'exec')\n"
            "exec(code, {'__name__': '__main__', '__file__': path})\n")
    if os.name != "nt":
        target = folder / name
        target.write_text(f"#!{sys.executable}\n{body}", encoding="utf-8")
        target.chmod(0o755)
        return target
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("__main__.py", body)
    target = folder / f"{name}.exe"
    target.write_bytes(launcher() + b'#!"' + os.fsencode(sys.executable) + b'"\n' + archive.getvalue())
    return target
