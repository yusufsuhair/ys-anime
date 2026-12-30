"""Render a separate 1080p SDR preview from a student clip. Requires FFmpeg."""
import argparse
import json
import math
from pathlib import Path
import subprocess

assets = Path(__file__).resolve().parents[1] / "assets"
presets = json.loads((assets / "presets/edits.json").read_text(encoding="utf8"))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("preset", choices=presets)
parser.add_argument("clip", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--at", type=float, default=0, help="Cue point in seconds")
args = parser.parse_args()
if not args.clip.is_file() or args.output.suffix.lower() != ".mp4" or args.output.exists():
    parser.error("Provide an existing clip and a new .mp4 destination")
clip = str(args.clip.resolve())
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                          "-show_format", "-of", "json", clip]))
duration = float(info["format"]["duration"])
if not math.isfinite(args.at) or not 0 <= args.at < duration:
    parser.error("Choose a cue inside the clip")
video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
if not video or video.get("color_transfer") in ("smpte2084", "arib-std-b67"):
    parser.error("Use an SDR video clip")
preset = presets[args.preset]
cmd = ["ffmpeg", "-v", "error", "-nostdin", "-n", "-i", clip]
filters = ["[0:v:0]setpts=PTS-STARTPTS,scale=1920:1080:force_original_aspect_ratio=decrease,"
           "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1," + preset["picture"] + "[base]"]
picture = "[base]"
mix = []
if any(s["codec_type"] == "audio" for s in info["streams"]):
    filters.append("[0:a:0]aresample=48000,asetpts=PTS-STARTPTS[original]")
    mix.append("[original]")
for i, (name, offset, *level) in enumerate(preset["layers"], 1):
    path = (assets / name).resolve()
    if not path.is_relative_to(assets) or not path.is_file():
        parser.error("Missing local layer " + name)
    cmd += ["-i", str(path)]
    start = args.at + offset
    if path.suffix == ".mov":
        filters.append(f"[{i}:v]setpts=PTS-STARTPTS+({start})/TB[layer{i}]")
        filters.append(f"{picture}[layer{i}]overlay=eof_action=pass:repeatlast=0[v{i}]")
        picture = f"[v{i}]"
    else:
        trim = max(0, -start)
        delay = max(0, round(start * 1000))
        filters.append(f"[{i}:a]atrim=start={trim},asetpts=PTS-STARTPTS,"
                       f"volume={level[0]}dB,adelay={delay}:all=1[s{i}]")
        mix.append(f"[s{i}]")
if mix:
    filters.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,"
                   "alimiter=limit=0.89:level=0:latency=1,apad[mix]")
cmd += ["-filter_complex", ";".join(filters), "-map", picture]
if mix:
    cmd += ["-map", "[mix]", "-shortest", "-c:a", "aac", "-ar", "48000", "-ac", "2"]
cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(args.output.resolve())]
subprocess.run(cmd, check=True)
