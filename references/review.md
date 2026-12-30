# Review and delivery

Watch once at speed for story and emotion. Then inspect joins, contacts, captions, quiet dialogue and the final sound tail. Report timecode, observed evidence, viewer impact, smallest correction and how to verify it. Separate confirmed faults from suggestions. With no footage, give a checklist and name the missing input.

## Optional local checks

Run from the installed skill folder. Use Python 3.9+ and trusted local files. On Windows use `py -3 -X utf8` in place of `python3`. Audio and video checks need FFmpeg and ffprobe on PATH.

```sh
python3 scripts/check_dialogue.py examples/cues.json
python3 scripts/check_export.py "episode.mp4" --master --frames 360 --fps 24
```

Replace the file and timing with the actual project values. The example has 15 seconds at 24 fps. For fractional rates use e.g. 24000/1001 and the real frame count. For a different format use `--full-decode --size 1080x1920` instead of the master arguments. Add `--srt "captions.srt"` for an external subtitle file. Use `--contact-sheet "review.jpg"` with a fresh name for a sampled visual review.

Cue ranges are zero-based frames with the ending frame excluded. Measure speech and visible captions separately. Use `--audio "dialogue.wav"` for optional speech-band estimates on a timeline-aligned stem. Read both **flagged** and **issues**. A zero exit code can still contain review flags. The script cannot judge translation accuracy or lip motion.

The standard master is 1920×1080 H.264, stereo AAC at 48 kHz, source timing preserved. Inspect decoded holds, black sections, loudness, true peak, color, subtitle edges and the final frame. Intentional pauses can trigger warnings. Reopen the encoded file and listen through before reporting completion.
