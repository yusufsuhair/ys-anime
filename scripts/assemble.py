"""Make a review copy from a local frame-based cut list. No project mutations."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
from check_export import picture_info, probe


def assemble(plan, destination):
    if destination.exists() or destination.is_symlink() or destination.suffix.lower() != ".mp4":
        raise ValueError("Use a new MP4 destination")
    spec = json.loads(plan.read_text(encoding="utf-8-sig"))
    rate = Fraction(str(spec["fps"]))
    if rate <= 0 or not spec["shots"]:
        raise ValueError("Specify a positive frame rate and at least one shot")
    root = plan.resolve().parent
    command = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    graph, pairs, total = [], [], 0
    for i, shot in enumerate(spec["shots"]):
        src = (root / shot["file"]).resolve()
        if not src.is_relative_to(root) or not src.is_file():
            raise ValueError("Use files inside the cut list's project directory")
        info = probe(src, "-show_streams")["streams"]
        videos = [s for s in info if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]
        mixes = [s for s in info if s["codec_type"] == "audio"]
        if len(videos) != 1 or len(mixes) > 1:
            raise ValueError("Use one video and at most one aligned mix per shot")
        v = videos[0]
        fps, count, start, duration = picture_info(v, src)
        if (fps != rate or Fraction(v["r_frame_rate"]) != rate
                or v.get("color_transfer") in ("smpte2084", "arib-std-b67")
                or v.get("sample_aspect_ratio") not in ("1:1", "N/A", None)):
            raise ValueError(f"Use matching constant-rate, square-pixel SDR clips: {src.name}")
        a, b = shot["in"], shot["out"]
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= count:
            raise ValueError(f"Invalid source frames on shot {i+1}")
        if mixes and abs(float(mixes[0].get("start_time", 0)) - start) > 0.5 / float(fps):
            raise ValueError("Align source audio before assembly")
        command += ["-i", str(src)]
        graph.append(f"[{i}:V:0]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,"
                     "scale=1920:1080:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                     f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[v{i}]")
        samples = round((total+b-a)*48000/rate) - round(total*48000/rate)
        audio = (f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,"
                 f"atrim=start_sample={round(a*48000/rate)},apad" if mixes else "anullsrc=r=48000:cl=stereo")
        graph.append(f"{audio},atrim=end_sample={samples},asetpts=PTS-STARTPTS[a{i}]")
        pairs.append(f"[v{i}][a{i}]")
        print(f"Shot {i+1}: {src.name} [{a},{b}) -> [{total},{total+b-a})", "mix" if mixes else "silence")
        total += b-a
    graph.append("".join(pairs) + f"concat=n={len(pairs)}:v=1:a=1[cut][mix]")
    graph.append(f"[cut]settb=expr={rate.denominator}/{rate.numerator},setpts=N[picture]")
    subprocess.run(command + ["-filter_complex", ";".join(graph), "-map", "[picture]", "-map", "[mix]",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-r", str(rate),
                   "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(destination.absolute())], check=True)
    output = probe(destination.absolute(), "-select_streams", "V:0", "-show_streams")["streams"][0]
    if picture_info(output, destination)[:2] != (rate, total):
        raise ValueError("Review copy timing differs from the cut list")
    print(f"Verified {total} frames at {rate} fps")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        assemble(args.plan, args.destination)
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Assembly incomplete. Hold any partial output. {exc}\n")
