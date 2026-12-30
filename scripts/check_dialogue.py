#!/usr/bin/env python3
"""Compare speech intervals with actual subtitle clips. Optional per-line audio screening."""
import argparse
from array import array
from fractions import Fraction
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys


def measure(audio, rate, end):
    # One mono speech-band decode. This proxy includes any music and FX in the input.
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-xerror", "-i", str(audio), "-map", "0:a:0",
           "-t", str(float(end/rate)), "-af", "highpass=f=220,lowpass=f=4400",
           "-ar", "16000", "-ac", "1", "-f", "f32le", "-"]
    samples = array("f")
    samples.frombytes(subprocess.check_output(cmd))
    if sys.byteorder != "little":
        samples.byteswap()
    if len(samples) < int((end-1)*16000/rate):
        raise ValueError("Audio ends before final line. Check timeline origin.")
    def level(start, stop):
        x = samples[round(start*16000/rate):round(stop*16000/rate)]
        # 50 ms windows reduce sensitivity to pauses and isolated sample peaks.
        powers = sorted(sum(y*y for y in x[j:j+800])/len(x[j:j+800])
                        for j in range(0, len(x), 800))
        if not powers:
            raise ValueError("Empty audio interval")
        return round(10*math.log10(max(1e-12, powers[int(.8*len(powers))])), 1)
    return level


def review(lines, fps, frames, clips=None, level=None):
    if not lines or fps <= 0 or frames <= 0:
        raise ValueError("Need speech cues and positive frame count and rate")
    issues, rows, used = [], [], set()
    previous = None
    for n, line in enumerate(lines, 1):
        text = line["text"].strip()
        a, b = line["speech"]
        if not text or not all(type(j) is int for j in (a,b)) or not 0 <= a < b <= frames:
            raise ValueError(f"Invalid speech or text on line {n}")
        flags = []
        if clips is not None:
            ids = line["clips"]
            if not ids or any(k not in clips for k in ids):
                issues.append(f"Line {n} missing active subtitle clip")
                continue
            if used.intersection(ids) or len(set(ids)) != len(ids):
                flags.append("reused clip")
            used.update(ids)
            spans = [clips[k] for k in ids]
            if any(x[1]!=y[0] for x,y in zip(spans,spans[1:])):
                flags.append("split cue gap or overlap")
            start, stop = spans[0][0], spans[-1][1]
        else:
            start, stop = line["subtitle"]
        if not all(type(j) is int for j in (start,stop)) or not 0 <= start < stop <= frames:
            raise ValueError(f"Invalid subtitle on line {n}")
        if previous:
            if start < previous[1]:
                flags.append("overlap or unordered")
            if text == previous[2] and start <= previous[1]+1:
                flags.append("possible duplicate")
        previous = start, stop, text
        if abs(start-a)>2:
            flags.append("onset")
        if not 3 <= stop-b <= 5:
            flags.append("release")
        if (stop-start)/fps < .65 or len(text)*fps/(stop-start)>22:
            flags.append("reading time")
        row = dict(line=n, text=text, speech=[a,b], subtitle=[start,stop],
                   offset=[start-a,stop-b], review=flags)
        if level:
            row["band_dbfs"] = level(a,b)
        rows.append(row)
    if clips is not None and set(clips)-used:
        issues.append(f"Unmapped active clips {sorted(set(clips)-used)}")
    if level and rows:
        median = statistics.median(row["band_dbfs"] for row in rows)
        for row in rows:
            diff = row["band_dbfs"]-median
            if abs(diff)>4 or row["band_dbfs"] < -45:
                row["review"].append("check quiet or masked speech" if diff<0 or row["band_dbfs"] < -45 else "check loud speech")
    return dict(rows=rows, issues=issues, flagged=sum(bool(r["review"]) for r in rows))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cues", help="JSON file or - for stdin")
    ap.add_argument("--project", type=Path, help="saved FilmCraft file for actual overlay spans")
    ap.add_argument("--sequence", type=int)
    ap.add_argument("--track", help="subtitle video track, e.g. V5")
    ap.add_argument("--audio", type=Path, help="timeline-aligned dialogue stem or mix")
    a = ap.parse_args()
    data = json.load(sys.stdin) if a.cues=="-" else json.loads(Path(a.cues).read_text(encoding="utf-8-sig"))
    fps = Fraction(str(data["fps"]))
    clips = None
    if a.project:
        if a.sequence is None or not a.track or not a.track.startswith("V") or int(a.track[1:])<1:
            ap.error("Supply --sequence ID and --track Vn for saved project mode")
        seq = json.loads(a.project.read_text(encoding="utf-8-sig"))["project"]["items"][str(a.sequence)]["kind"]["Sequence"]
        r = seq["settings"]["frame_rate"]
        if fps!=Fraction(r["num"],r["den"]):
            raise ValueError("Cue and timeline rates differ")
        track = seq["video_tracks"][int(a.track[1:])-1]
        if not track["enabled"]:
            raise ValueError("Subtitle track disabled")
        def frame(t):
            return round(t*fps/254016000000)
        clips = {c["id"]:(frame(c["start"]),frame(c["start"]+c["duration"]))
                 for c in track["items"] if c["enabled"]}
    level = measure(a.audio,fps,data["frames"]) if a.audio else None
    result = review(data["lines"],fps,data["frames"],clips,level)
    print(json.dumps(result,ensure_ascii=False))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, IndexError, TypeError, ZeroDivisionError, subprocess.SubprocessError) as exc:
        sys.exit(f"Dialogue check incomplete: {exc}")
