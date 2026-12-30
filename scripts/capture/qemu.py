"""Headless QEMU (gametiger-v3) runner and pixel-perfect GIF/PNG recorder.

Uses only the Python standard library + ffmpeg so web demo scripts need no virtualenv.
"""
from __future__ import annotations

import contextlib
import json
import os
import shutil
import socket
import subprocess
import tempfile
import threading
import time
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_QEMU = WEB_ROOT.parent / "emulator" / "build" / "qemu-system-arm"
FLASH_SIZE = 8 << 20

KEYS = {
    "U": "up",
    "D": "down",
    "L": "left",
    "R": "right",
    "A": "x",
    "B": "z",
    "S": "ret",
    "E": "backspace",
}


def find_qemu(explicit: Path | str | None = None) -> Path:
    candidate = Path(explicit or os.environ.get("GAMETIGER_QEMU") or DEFAULT_QEMU)
    if candidate.is_file():
        return candidate
    resolved = shutil.which(str(candidate))
    if resolved:
        return Path(resolved)
    raise SystemExit(
        f"QEMU emulator not found at {candidate}.\n"
        "Build ../emulator (scripts/setup.sh && scripts/build.sh) or set GAMETIGER_QEMU."
    )


def _escape_qemu_opt(value: str | Path) -> str:
    return str(value).replace(",", ",,")


def encode_png(ppm_path: Path, out_png: Path, scale: int = 1) -> None:
    """Convert a QEMU PPM screendump to a crisp pixel-art PNG."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    vf = f"scale=iw*{scale}:ih*{scale}:flags=neighbor" if scale > 1 else "null"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(ppm_path),
            "-vf",
            vf,
            str(out_png),
        ],
        check=True,
    )


def encode_gif(frames_dir: Path, out_gif: Path, fps: float = 15, scale: int = 1) -> None:
    """Encode sequential frame_%05d.ppm files into a crisp, palette-optimized GIF."""
    out_gif.parent.mkdir(parents=True, exist_ok=True)
    scale_filter = f"scale=iw*{scale}:ih*{scale}:flags=neighbor," if scale > 1 else ""
    filter_complex = (
        f"[0:v]{scale_filter}split[s0][s1];"
        "[s0]palettegen=max_colors=256:stats_mode=diff[p];"
        "[s1][p]paletteuse=dither=none:diff_mode=rectangle"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-framerate",
            f"{fps:.2f}",
            "-i",
            str(frames_dir / "frame_%05d.ppm"),
            "-filter_complex",
            filter_complex,
            "-loop",
            "0",
            str(out_gif),
        ],
        check=True,
    )


class QemuConsole:
    """Headless GameTiger V3 emulator driven via QMP."""

    def __init__(
        self,
        firmware: Path,
        card: Path | None = None,
        flash: Path | None = None,
        qemu: Path | str | None = None,
        battery_mv: int = 3950,
        usb_power: bool = False,
    ) -> None:
        self.firmware = Path(firmware).resolve()
        self.card = Path(card).resolve() if card else None
        self.flash = Path(flash).resolve() if flash else None
        self.qemu = find_qemu(qemu)
        self.battery_mv = battery_mv
        self.usb_power = usb_power
        self._lock = threading.Lock()

    def _build_command(self) -> list[str]:
        machine = f"gametiger-v3,battery-mv={self.battery_mv}"
        if self.usb_power:
            machine += ",usb-power=on"
        if self.flash:
            if not self.flash.exists():
                self.flash.parent.mkdir(parents=True, exist_ok=True)
                self.flash.write_bytes(b"\xff" * FLASH_SIZE)
            machine += f",flash-file={_escape_qemu_opt(self.flash)}"

        cmd = [
            str(self.qemu),
            "-M",
            machine,
            "-serial",
            "none",
            "-monitor",
            "none",
            "-display",
            "none",
            "-audio",
            "none",
            "-kernel",
            str(self.firmware),
            "-qmp",
            "stdio",
        ]
        if self.card:
            cmd += ["-drive", f"if=sd,format=raw,file={_escape_qemu_opt(self.card)}"]
        return cmd

    def __enter__(self) -> QemuConsole:
        self._tmp = tempfile.TemporaryDirectory(prefix="gt-web-", dir="/tmp")
        self._tmp_dir = Path(self._tmp.name)
        self._log = open(self._tmp_dir / "qemu.log", "w+", encoding="utf-8")
        self._proc = subprocess.Popen(
            self._build_command(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=self._log,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        try:
            assert self._proc.stdin is not None and self._proc.stdout is not None
            self._stdin = self._proc.stdin
            self._stdout = self._proc.stdout
            greeting = self._stdout.readline()
            if not greeting:
                self._proc.wait(5)
                self.check_running()
                raise RuntimeError("QEMU closed QMP stdio before greeting")
            self.send("qmp_capabilities")
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *_) -> None:
        if hasattr(self, "_proc") and self._proc.poll() is None:
            try:
                self.send("quit")
                self._proc.wait(5)
            except Exception:
                self._proc.kill()
                self._proc.wait()
        for attr in ("_stdin", "_stdout", "_log"):
            obj = getattr(self, attr, None)
            if obj:
                with contextlib.suppress(Exception):
                    obj.close()
        if hasattr(self, "_tmp"):
            self._tmp.cleanup()

    def check_running(self) -> None:
        if self._proc.poll() is None:
            return
        self._log.seek(0)
        raise RuntimeError("QEMU exited unexpectedly:\n" + self._log.read()[-1000:])

    def send(self, command: str, **arguments):
        with self._lock:
            payload = {"execute": command}
            if arguments:
                payload["arguments"] = arguments
            try:
                self._stdin.write(json.dumps(payload) + "\n")
                self._stdin.flush()
                while True:
                    line = self._stdout.readline()
                    if not line:
                        raise ConnectionError("QMP closed")
                    msg = json.loads(line)
                    if "error" in msg:
                        raise RuntimeError(f"QMP {command}: {msg['error']['desc']}")
                    if "return" in msg:
                        return msg["return"]
            except (BrokenPipeError, ConnectionError, OSError):
                if command == "quit":
                    return None
                self._proc.wait(5)
                self.check_running()

    def set_key(self, key: str, down: bool) -> None:
        self.send(
            "input-send-event",
            events=[
                {
                    "type": "key",
                    "data": {
                        "down": down,
                        "key": {"type": "qcode", "data": KEYS[key]},
                    },
                }
            ],
        )

    def press(self, key: str, hold: float = 0.08, after: float = 0.12) -> None:
        self.set_key(key, True)
        time.sleep(hold)
        self.set_key(key, False)
        if after > 0:
            time.sleep(after)

    def hold(self, key: str, seconds: float, after: float = 0.1) -> None:
        self.press(key, hold=seconds, after=after)

    def wait(self, seconds: float) -> None:
        time.sleep(seconds)
        self.check_running()

    def restart(self) -> None:
        self.send("system_reset")

    def screendump(self, ppm_path: Path) -> Path:
        self.send("screendump", filename=str(ppm_path))
        return ppm_path

    def screenshot(self, out_png: Path, scale: int = 1) -> Path:
        ppm = self._tmp_dir / "shot.ppm"
        self.screendump(ppm)
        encode_png(ppm, out_png, scale=scale)
        return out_png

    @contextlib.contextmanager
    def record(self, out_gif: Path, fps: int = 20, scale: int = 1, speed: float = 1.0):
        """Record frames in the background while scripted inputs run, then encode at real-time speed."""
        frames_dir = Path(tempfile.mkdtemp(prefix="frames-", dir=self._tmp_dir))
        stop = threading.Event()
        errors: list[BaseException] = []
        interval = 1.0 / fps
        frame_count = 0
        started_at = time.monotonic()

        def _capture_loop() -> None:
            nonlocal frame_count
            next_tick = time.monotonic()
            while not stop.is_set():
                try:
                    self.screendump(frames_dir / f"frame_{frame_count:05d}.ppm")
                    frame_count += 1
                except BaseException as exc:  # pragma: no cover
                    errors.append(exc)
                    break
                next_tick += interval
                sleep_for = next_tick - time.monotonic()
                if sleep_for > 0:
                    stop.wait(sleep_for)

        worker = threading.Thread(target=_capture_loop, daemon=True)
        worker.start()
        try:
            yield
        finally:
            stop.set()
            worker.join(timeout=10)
            elapsed = max(time.monotonic() - started_at, 0.1)
            if errors:
                raise errors[0]
            actual_fps = max(1.0, (frame_count / elapsed) * speed)
            encode_gif(frames_dir, out_gif, fps=actual_fps, scale=scale)
            shutil.rmtree(frames_dir, ignore_errors=True)
