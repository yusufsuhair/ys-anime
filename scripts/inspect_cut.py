"""Read-only FFmpeg scan. Print candidate intervals, never editorial verdicts."""
import argparse
import json
from pathlib import Path
import re
import subprocess


def inspect(path):
    if not path.is_file():
        raise ValueError("Provide a local video file")
    source = str(path.resolve())
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,channels,start_time",
        "-of", "json", source]))
    streams = data["streams"]
    if not any(s["codec_type"] == "video" for s in streams):
        raise ValueError("No video stream")
    sound = any(s["codec_type"] == "audio" for s in streams)
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-i", source,
           "-map", "0:V:0", "-vf", "blackdetect=d=0.15,freezedetect=n=-60dB:d=0.4"]
    if sound:
        cmd += ["-map", "0:a:0", "-af",
                "silencedetect=noise=-45dB:d=0.35,ebur128=peak=true:framelog=verbose"]
    run = subprocess.run(cmd + ["-f", "null", "-"], capture_output=True, text=True)
    if run.returncode:
        raise ValueError(run.stderr[-800:])
    events = []
    for line in run.stderr.splitlines():
        if "Parsed_" not in line:
            continue
        for key, value in re.findall(r'(black_start|black_end|freeze_start|freeze_end|silence_start|silence_end):\s*([-+0-9.eE]+)', line):
            events.append({"event": key, "seconds": float(value)})
    summary = run.stderr.rsplit("Summary:", 1)[-1]
    metrics = dict(re.findall(r'(I|Peak):\s+(-?[\d.]+|-inf) (?:LUFS|dBFS)', summary))
    return {"file": path.name, "streams": streams, "duration": data.get("format", {}).get("duration"),
            "scope": "first video and first audio stream" if sound else "picture only, no audio stream",
            "candidates": sorted(events, key=lambda e: e["seconds"]),
            "integrated_lufs": metrics.get("I"), "true_peak_dbtp": metrics.get("Peak")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    try:
        print(json.dumps(inspect(parser.parse_args().video), indent=2))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Scan incomplete: {exc}\n")
