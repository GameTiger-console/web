"""Virtual FAT32 microSD card builder for QEMU demo scripts.

Wraps firmware/tools/qemu/card.py so demo scripts can easily build clean temporary
FAT32 images populated with ROMs, videos, Python scripts, or x86 disk images.
"""
from __future__ import annotations

import contextlib
import sys
import tempfile
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parent.parent.parent
FIRMWARE_QEMU_DIR = WEB_ROOT.parent / "firmware" / "tools" / "qemu"


def _load_card_module():
    if not (FIRMWARE_QEMU_DIR / "card.py").is_file():
        raise SystemExit(
            f"Virtual SD card helper requires {FIRMWARE_QEMU_DIR / 'card.py'} "
            "(clone the sibling firmware repository next to web)."
        )
    if str(FIRMWARE_QEMU_DIR) not in sys.path:
        sys.path.insert(0, str(FIRMWARE_QEMU_DIR))
    import card  # type: ignore

    return card


@contextlib.contextmanager
def temp_sdcard(files: list[tuple[Path | bytes, str]], size_mb: int = 64):
    """Create a temporary sparse FAT32 microSD image containing `files`.

    `files` is a list of `(source_path_or_bytes, dest_path_on_card)` tuples, e.g.:
        [(Path("matrixrain.gb"), "roms/Matrix Rain.gb")]
    `size_mb` must be a power of two >= 64 (QEMU SD requirement).
    """
    card = _load_card_module()
    with tempfile.TemporaryDirectory(prefix="gt-card-", dir="/tmp") as tmp:
        tmp_dir = Path(tmp)
        img = tmp_dir / "card.img"
        card.create(str(img), size_mb << 20)
        for idx, (source, dest) in enumerate(files):
            if isinstance(source, bytes):
                src_path = tmp_dir / f"blob_{idx}"
                src_path.write_bytes(source)
            else:
                src_path = Path(source).resolve()
            card.add(str(img), str(src_path), dest)
        yield img
