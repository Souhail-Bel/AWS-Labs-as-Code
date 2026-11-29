import io
import platform
import shutil
import subprocess
import zipfile
from pathlib import Path


HERE = Path(__file__).parent
BUILD = HERE.parent / "build" / "package"

# match host machine, because funtions run on Docker host's CPU
ARM = platform.machine().lower() in ("arm64", "aarch64")
ARCHITECTURE = "arm64" if ARM else "x86_64"
_WHEEL_PLATFORM = "aarch64-manylinux2014" if ARM else "x86_64-manylinux2014"


def build_zip() -> bytes:
    # the Lambda Python runtime does not ship Pillow
    # we ask Linux wheel explicitly, so other hosts work (Mac/Windows)


    shutil.rmtree(BUILD, ignore_errors=True)
    try:
        subprocess.run(
            [
                "uv", "pip", "install", "pillow",
                "--target", str(BUILD),
                "--python-platform", _WHEEL_PLATFORM,
                "--python-version", "3.13",
                "--only-binary", ":all:",
            ],
            check=True,
            capture_output=True,
        )
    except subprocess.CalledProcessError as e:
        print(e.stderr.decode())
        raise
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in BUILD.rglob("*"):
            if path.is_file() and path.name != ".lock" and "__pycache__" not in path.parts:
                archive.write(path, path.relative_to(BUILD))
        archive.write(HERE / "create_thumbnail.py", "create_thumbnail.py")
    return buffer.getvalue()
