"""Check the published master or a local rebuild using FFmpeg and Python."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
from fractions import Fraction

from src.shots import frames

MASTER = "7080c35a91dddac6de4861aa7638287a30ac678111f592e8899ad404f9a40781"


def check(path, original):
    if original:
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != MASTER:
                raise ValueError("File differs from the v1.0.0 release")
    encoder = os.getenv("FFMPEG")
    if not encoder:
        from imageio_ffmpeg import get_ffmpeg_exe
        encoder = get_ffmpeg_exe()
    command = [encoder, "-nostdin", "-v", "error", "-xerror", "-i", str(path)]
    records = subprocess.check_output(command + [
        "-map", "0:v:0", "-c", "copy", "-f", "framecrc", "-"
    ], text=True).splitlines()
    if "#dimensions 0: 3840x2160" not in records:
        raise ValueError("Expected UHD video")
    unit = Fraction(next(line.split()[-1] for line in records if line.startswith("#tb 0:")))
    pts = sorted(int(line.split(",")[2]) for line in records if line.startswith("0,"))
    if len(pts) != frames or any(timestamp * unit != Fraction(i, 60)
                                 for i, timestamp in enumerate(pts)):
        raise ValueError("Unexpected frame count or timestamp discontinuity")
    subprocess.run(command + ["-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], check=True)
    print(f"Verified {frames} frames at 60 fps and decoded both tracks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film", type=Path)
    parser.add_argument("--original", action="store_true", help="Require the published SHA-256")
    args = parser.parse_args()
    check(args.film, args.original)
