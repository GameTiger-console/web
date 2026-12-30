#!/usr/bin/env python3
"""Record Media Player (.gtv) playback demos from GameTiger-full.uf2 in QEMU.

Usage:
    python3 scripts/demos/media.py --gtv path/to/bad-apple.gtv --out static/demos/bad-apple.gif
    python3 scripts/demos/media.py --video path/to/movie.mp4 --out static/demos/big-buck-bunny.gif
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
WEB_ROOT = SCRIPTS_DIR.parent
MEDIA_CONVERTER = WEB_ROOT.parent / "media" / "tools" / "video.py"
sys.path.insert(0, str(SCRIPTS_DIR))

from capture import QemuConsole, temp_sdcard
from fetch_firmware import ensure_firmware


def convert_to_gtv(video: Path, out_gtv: Path) -> Path:
    if not MEDIA_CONVERTER.is_file():
        raise SystemExit(f"Missing media converter: {MEDIA_CONVERTER}")
    subprocess.run(
        [sys.executable, str(MEDIA_CONVERTER), str(video), "-o", str(out_gtv)],
        check=True,
    )
    return out_gtv


def record_gtv(firmware: Path, gtv_path: Path, out_gif: Path, seconds: float = 6.0, fps: int = 25, qemu: str | None = None) -> None:
    print(f"[media] Playing {gtv_path.name} -> {out_gif}")
    with temp_sdcard([(gtv_path, f"videos/{gtv_path.name}")], size_mb=128) as card_img:
        with QemuConsole(firmware=firmware, card=card_img, qemu=qemu) as console:
            console.wait(3.2)
            # Home order: Doom (0), Game Boy (1), Media (2)
            console.press("R", hold=0.08, after=0.2)
            console.press("R", hold=0.08, after=0.2)
            console.press("A", hold=0.08, after=1.5)  # Open Media list
            console.press("A", hold=0.08, after=0.5)  # Start video

            with console.record(out_gif, fps=fps):
                console.wait(seconds)
    print(f"  wrote {out_gif}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--gtv", type=Path, help="Existing .gtv file to play in QEMU")
    src.add_argument("--video", type=Path, help="Source video (.mp4/.mkv) to convert via media/tools/video.py")
    parser.add_argument("--out", type=Path, required=True, help="Output GIF path")
    parser.add_argument("--seconds", type=float, default=6.0, help="Seconds of playback to record")
    parser.add_argument("--fps", type=int, default=25, help="Target capture FPS")
    parser.add_argument("--firmware", type=Path)
    parser.add_argument("--qemu")
    args = parser.parse_args()

    fw = ensure_firmware(firmware=args.firmware)
    if args.gtv:
        record_gtv(fw, args.gtv.resolve(), args.out.resolve(), seconds=args.seconds, fps=args.fps, qemu=args.qemu)
    else:
        with tempfile.TemporaryDirectory(prefix="gt-media-", dir="/tmp") as tmp:
            gtv = convert_to_gtv(args.video.resolve(), Path(tmp) / "clip.gtv")
            record_gtv(fw, gtv, args.out.resolve(), seconds=args.seconds, fps=args.fps, qemu=args.qemu)


if __name__ == "__main__":
    main()
