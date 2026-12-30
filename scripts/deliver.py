"""Render a verified copy of a flat SDR cut with one approved mix."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from check_export import picture_info, probe


def render(args):
    source, dest = args.source.resolve(), args.output.absolute()
    if not source.is_file() or dest.exists() or dest.is_symlink() or dest.suffix.lower() != ".mp4":
        raise ValueError("Supply a local source and a new .mp4 output")
    streams = probe(source, "-show_streams")["streams"]
    video = [s for s in streams if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]
    if len(video) != 1 or sum(s["codec_type"] == "audio" for s in streams) != 1:
        raise ValueError("Use one approved picture stream and one approved mix")
    if any(s["codec_type"] == "subtitle" for s in streams):
        raise ValueError("Resolve embedded subtitle tracks before flattening")
    v = video[0]
    if v.get("color_transfer") in ("smpte2084", "arib-std-b67") or v.get("sample_aspect_ratio") not in (None, "N/A", "1:1"):
        raise ValueError("Use an SDR source with square pixels")
    fps, frames, _, _ = picture_info(v, source)
    size = "1080x1920" if args.mode == "vertical" else "1920x1080"
    if args.mode == "upscale":
        if not re.fullmatch(r"[1-9]\d{1,3}x[1-9]\d{1,3}", args.size or ""):
            raise ValueError("For upscale supply --size WIDTHxHEIGHT")
        size = args.size
    elif args.size:
        raise ValueError("--size applies only to upscale")
    w, h = map(int, size.split("x"))
    if w % 2 or h % 2 or max(w, h) > 8192:
        raise ValueError("Choose even dimensions up to 8192")
    if args.mode == "upscale" and (w < v["width"] or h < v["height"] or (w, h) == (v["width"], v["height"])):
        raise ValueError("Choose a larger target for upscale")
    if args.focus is None:
        vf = (f"scale={w}:{h}:flags=lanczos:force_original_aspect_ratio=decrease:force_divisible_by=2,"
              f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1")
    else:
        if args.mode != "vertical" or not 0 <= args.focus <= 1:
            raise ValueError("Use --focus from 0 to 1 for vertical only")
        vf = (f"scale={w}:{h}:flags=lanczos:force_original_aspect_ratio=increase:force_divisible_by=2,"
              f"crop={w}:{h}:(iw-ow)*{args.focus}:(ih-oh)/2,setsar=1")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", "-i", str(source),
                    "-map", "0:V:0", "-map", "0:a:0", "-map_metadata", "-1", "-vf", vf,
                    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-fps_mode", "passthrough",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                    "-movflags", "+faststart", str(dest)], check=True)
    check = [sys.executable, str(Path(__file__).with_name("check_export.py")), str(dest),
             "--size", size, "--full-decode"]
    if args.mode == "export":
        check += ["--master", "--frames", str(frames), "--fps", str(fps)]
    subprocess.run(check, check=True)
    out = probe(dest, "-select_streams", "V:0", "-show_streams")["streams"][0]
    if picture_info(out, dest)[:2] != (fps, frames):
        raise ValueError("Output rate or frame count changed. Hold delivery.")
    print("Checked output", dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["export", "vertical", "upscale"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--size")
    parser.add_argument("--focus", type=float)
    try:
        render(parser.parse_args())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Delivery incomplete. Hold any partial file for review. {error}\n")
