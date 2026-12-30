#!/usr/bin/env python3
import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


TIMECODE = r"(\d{2,}:[0-5]\d:[0-5]\d,\d{3})"
CUE_RANGE = re.compile(
    rf"{TIMECODE}[ \t]+-->[ \t]+{TIMECODE}(?:[ \t]+(?:X1|X2|Y1|Y2):\d+)*"
)
TIMELINE_TOLERANCE = 0.001
MIN_SYNC_TOLERANCE = 0.050


def run(*command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode or result.stderr.strip():
        detail = result.stderr.strip() or f"exit status {result.returncode}"
        raise ValueError(f"{command[0]}: {detail}")
    return result.stdout


def probe(path, *options):
    if not path.is_file():
        raise ValueError(f"Expected a local video file at {path}")
    return json.loads(run("ffprobe", "-v", "error", *options, "-of", "json", str(path)))


def number(stream, key):
    value = stream.get(key)
    return float(value) if value not in (None, "N/A") else None


def stream_timing(stream):
    start = number(stream, "start_time")
    duration = number(stream, "duration")
    if start is None or duration is None or duration <= 0:
        raise ValueError("stream start or duration unavailable")
    return start, duration


def picture_info(stream, path):
    rate_text = stream.get("avg_frame_rate", "0/0")
    rate = Fraction(0 if rate_text == "0/0" else rate_text)
    if rate <= 0:
        raise ValueError("video frame rate unavailable")
    frames = stream.get("nb_frames")
    if frames in (None, "N/A", "0"):
        counts = probe(
            path, "-select_streams", "V:0", "-count_frames", "-show_entries",
            "stream=nb_read_frames",
        )
        frames = counts["streams"][0].get("nb_read_frames")
    if frames in (None, "N/A") or int(frames) <= 0:
        raise ValueError("video frame count unavailable")
    start, duration = stream_timing(stream)
    return rate, int(frames), start, duration


def check_audio(audio_streams, picture, tolerance, errors):
    if not audio_streams:
        errors.append("No audio stream")
    _, _, picture_start, picture_duration = picture
    for stream in audio_streams:
        label = f"Audio stream {stream['index']}"
        try:
            start, duration = stream_timing(stream)
        except ValueError as error:
            errors.append(f"{label} timing: {error}")
            continue
        start_delta = start - picture_start
        end_delta = start_delta + duration - picture_duration
        print(
            f"{label}: {stream['codec_name']}, {stream.get('channels', '?')} channels, "
            f"{stream.get('sample_rate', '?')} Hz, "
            f"audio minus video start {start_delta * 1000:+.1f} ms, "
            f"end {end_delta * 1000:+.1f} ms"
        )
        if max(abs(start_delta), abs(end_delta)) > tolerance + TIMELINE_TOLERANCE:
            errors.append(f"{label} differs from the video by over {tolerance * 1000:.1f} ms")


def compare_picture(reference, picture, errors):
    data = probe(reference, "-select_streams", "V:0", "-show_streams", "-show_format")
    if not data.get("streams"):
        errors.append(f"Reference has no video stream: {reference}")
        return None
    baseline = picture_info(data["streams"][0], reference)
    for field, actual, expected in zip(
        ("frame rate", "frame count", "video start", "video duration"), picture, baseline
    ):
        tolerance = TIMELINE_TOLERANCE if isinstance(actual, float) else 0
        if abs(actual - expected) > tolerance:
            errors.append(f"Reference {field} differs: export {actual}, reference {expected}")
    return number(data["format"], "duration")


def srt_seconds(timestamp):
    hours, minutes, seconds = timestamp.split(":")
    return 3600 * int(hours) + 60 * int(minutes) + float(seconds.replace(",", "."))


def check_srt(path, duration, errors):
    cues = []
    body = path.read_text(encoding="utf-8-sig").strip()
    if not body:
        errors.append(f"{path.name}: no cues")
        return []
    previous_end = 0.0
    for ordinal, block in enumerate(re.split(r"\n(?:[ \t]*\n)+", body), 1):
        lines = block.splitlines()
        label = f"{path.name}, cue {ordinal}"
        timing = CUE_RANGE.fullmatch(lines[1].strip()) if len(lines) > 1 else None
        if not timing or not lines[0].strip().isdigit() or len(lines) < 3:
            errors.append(f"{label}: expected a cue number, timing, and text")
            continue
        if any(CUE_RANGE.fullmatch(line.strip()) for line in lines[2:]):
            errors.append(f"{label}: missing blank line before the next cue")
            continue
        start, end = map(srt_seconds, timing.groups())
        if end <= start:
            errors.append(f"{label}: end must follow start")
            continue
        if start < previous_end:
            errors.append(f"{label}: overlaps an earlier cue or is out of order")
        previous_end = max(previous_end, end)
        if end > duration + TIMELINE_TOLERANCE:
            errors.append(f"{label}: ends at {end:.3f}s after the video ends at {duration:.3f}s")
            continue
        cues.append(start + (end - start) / 2)
    print(f"SubRip {path.name}: {len(cues)} timed cue(s) within the picture")
    indices = {0, len(cues) // 2, len(cues) - 1} if cues else set()
    return [cues[index] for index in sorted(indices)]


def contact_sheet(source, destination, picture, size, extra_samples):
    if destination.suffix.lower() not in (".jpg", ".jpeg"):
        raise ValueError("Contact sheet destination must end in .jpg or .jpeg")
    if os.path.lexists(destination):
        raise ValueError(f"Contact sheet already exists: {destination}")
    rate, _, _, duration = picture
    last_frame = max(0.0, duration - 2 / float(rate))
    samples = [0, 0.5, 1.9, 2.5, 3.3, duration * 0.25, duration * 0.5,
               duration * 0.75, duration * 0.9, last_frame]
    times = sorted({round(min(time, last_frame), 3)
                    for time in samples + extra_samples if time < duration})
    columns = min(4, len(times))
    rows = math.ceil(len(times) / columns)
    width, height = (270, 480) if size[1] > size[0] else (384, 216)
    fit = (f"scale={width}:{height}:force_original_aspect_ratio=decrease:"
           f"force_divisible_by=2,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1")
    with tempfile.TemporaryDirectory(dir=destination.parent) as directory:
        work = Path(directory)
        for index, timestamp in enumerate(times):
            frame = work / f"{index:03d}.png"
            run("ffmpeg", "-v", "error", "-nostdin", "-ss", f"{timestamp:.3f}",
                "-i", str(source), "-map", "0:V:0", "-frames:v", "1", "-vf", fit, str(frame))
            if not frame.is_file():
                raise ValueError(f"Could not decode a contact sheet frame at {timestamp:.3f}s")
        sheet = work / "sheet.jpg"
        run("ffmpeg", "-v", "error", "-nostdin", "-i", str(work / "%03d.png"),
            "-vf", f"tile={columns}x{rows}:nb_frames={len(times)}:padding=4",
            "-frames:v", "1", "-q:v", "2", str(sheet))
        os.link(sheet, destination)
    print(f"Contact sheet: {destination}")
    print("Panel seek times, left to right and top to bottom:")
    for offset in range(0, len(times), columns):
        print("  ".join(f"{index + 1}: {times[index]:.3f}s"
                        for index in range(offset, min(offset + columns, len(times)))))


def parse_size(value):
    if not re.fullmatch(r"[1-9]\d*x[1-9]\d*", value):
        raise argparse.ArgumentTypeError("expected WIDTHxHEIGHT, for example 1080x1920")
    return tuple(map(int, value.split("x")))


def parse_sample(value):
    try:
        seconds = float(value)
    except ValueError:
        seconds = float("nan")
    if not math.isfinite(seconds) or seconds < 0:
        raise argparse.ArgumentTypeError("expected a finite, nonnegative number of seconds")
    return seconds


def check(args, errors):
    source = args.video.absolute()
    data = probe(source, "-show_streams", "-show_format")
    video = next((stream for stream in data.get("streams", [])
                  if stream["codec_type"] == "video"
                  and not stream.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise ValueError("No video stream")
    picture = picture_info(video, source)
    rate, frames, start, duration = picture
    container_duration = number(data["format"], "duration")
    size = video["width"], video["height"]
    print(f"Video: {video['codec_name']}, {size[0]}x{size[1]}, {rate} fps, "
          f"{frames} frames, start {start:.6f}s, duration {duration:.6f}s")
    if container_duration is not None:
        print(f"Container duration: {container_duration:.6f}s")
    print("Color: " + ", ".join(f"{label} {video.get(key, 'unspecified')}" for label, key in (
        ("pixel format", "pix_fmt"), ("range", "color_range"), ("matrix", "color_space"),
        ("transfer", "color_transfer"), ("primaries", "color_primaries"),
    )))
    if args.size and size != args.size:
        errors.append(f"Expected {args.size[0]}x{args.size[1]}, got {size[0]}x{size[1]}")
    audio = [stream for stream in data["streams"] if stream["codec_type"] == "audio"]
    check_audio(audio, picture, max(MIN_SYNC_TOLERANCE, 1 / float(rate)), errors)
    if args.master:
        if size != (1920,1080) or video["codec_name"] != "h264":
            errors.append("Expected 1920x1080 H.264 master")
        if len(audio)!=1 or any(a.get("codec_name")!="aac" or a.get("channels")!=2
                                or a.get("sample_rate")!="48000" for a in audio):
            errors.append("Expected a single stereo 48 kHz AAC mix")
        if frames != args.frames or rate != args.fps:
            errors.append("Frame count or rate differs from the locked timeline")
        scan = subprocess.run([
            "ffmpeg","-nostdin","-hide_banner","-nostats","-xerror","-i",str(source),
            "-map","0:V:0","-map","0:a:0",
            "-vf","freezedetect=n=-60dB:d=0.40,blackdetect=d=0.25:pix_th=0.05",
            "-af","ebur128=peak=true:framelog=verbose","-f","null","-"
        ],capture_output=True,text=True)
        if scan.returncode:
            raise ValueError(scan.stderr[-600:])
        summary = scan.stderr.rsplit("Summary:",1)[-1]
        metrics = re.findall(r"(?:I:|Peak:)\s+(-?[0-9.]+|-inf) (?:LUFS|dBFS)",summary)
        if len(metrics)!=2 or not all(math.isfinite(float(v)) for v in metrics):
            errors.append("Cannot verify integrated loudness and true peak")
        else:
            print(f"Decoded mix {metrics[0]} LUFS, true peak {metrics[1]} dBTP")
            if float(metrics[1])>=0:
                errors.append("Peak at or above full scale")
            elif float(metrics[1])>-1:
                print("REVIEW: less than 1 dB peak headroom")
        for line in scan.stderr.splitlines():
            if "black_start:" in line or "lavfi.freezedetect." in line:
                print("REVIEW:",line.split("] ")[-1])
    if args.reference:
        before_comparison = len(errors)
        reference_duration = compare_picture(args.reference.absolute(), picture, errors)
        if reference_duration is not None and container_duration is not None:
            if abs(container_duration - reference_duration) > TIMELINE_TOLERANCE:
                errors.append(
                    f"Reference container duration differs: export {container_duration:.6f}s, "
                    f"reference {reference_duration:.6f}s"
                )
        if len(errors) == before_comparison:
            print(f"Picture timing matches reference: {args.reference.name}")
    caption_samples = []
    for path in args.srt:
        try:
            caption_samples.extend(check_srt(path, duration, errors))
        except (OSError, UnicodeError) as error:
            errors.append(f"{path.name}: {error}")
    if args.full_decode:
        run("ffmpeg", "-v", "error", "-nostdin", "-xerror", "-abort_on", "empty_output_stream",
            "-i", str(source), "-map", "0:V", "-map", "0:a?", "-f", "null", "-")
        print("Full video and audio decode passed" if audio else "Full video decode passed")
    if args.contact_sheet:
        invalid_samples = [timestamp for timestamp in args.sample if timestamp >= duration]
        for timestamp in invalid_samples:
            errors.append(f"Sample {timestamp:g}s falls outside the {duration:.3f}s picture")
        if not invalid_samples:
            contact_sheet(source, args.contact_sheet.absolute(), picture, size,
                          caption_samples + args.sample)


def main():
    parser = argparse.ArgumentParser(description="Check an anime export using FFmpeg and ffprobe.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--reference", type=Path, help="compare picture timing with another edit")
    parser.add_argument("--size", type=parse_size, metavar="WIDTHxHEIGHT", help="expected coded size")
    parser.add_argument("--srt", type=Path, action="append", default=[], help="validate a SubRip file")
    parser.add_argument("--contact-sheet", type=Path, metavar="JPG",
                        help="write decoded frames for visual review without overwriting")
    parser.add_argument("--sample", type=parse_sample, metavar="SECONDS", action="append", default=[],
                        help="include a review timestamp in the contact sheet (repeatable)")
    parser.add_argument("--full-decode", action="store_true", help="decode every video and audio stream")
    parser.add_argument("--master", action="store_true", help="decode standard 1080p master and scan loudness, holds and black")
    parser.add_argument("--frames", type=int, help="expected sequence frame count for --master")
    parser.add_argument("--fps", type=Fraction, help="expected rational rate for --master")
    args = parser.parse_args()
    if args.master and (not args.frames or not args.fps):
        parser.error("--master requires --frames and --fps")
    if args.sample and not args.contact_sheet:
        parser.error("--sample requires --contact-sheet")
    errors = []
    try:
        check(args, errors)
    except (OSError, ValueError) as error:
        errors.append(str(error))
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("Technical checks passed. Review visuals and dialogue sync in playback.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
