# Audit and QC

## audit

Review the actual cut in place. “Audit full” means inspect the whole episode. A request to fix a specific issue after review authorizes only that repair, after reporting. Never change a timeline, create a persistent report, collect assets or start production as part of inspection.

1. Identify the requested cut, revision, frame rate, frame count and runtime. Prefer the supplied file or active saved sequence. If multiple plausible revisions exist, ask which is current. If no footage is available, ask for the cut or accessible project. A script review must be labelled as such.
2. Watch at speed with sound. Note where you first understand the goal, when it changes and whether the ending pays it off. Listen again in mono. If limited to sampled frames, a transcript or measurements, state the exact coverage. Never infer complete playback.
3. Run the **qc** pass below. At each suspicious time, compare adjacent frames and source handles. Trace the outgoing pose, prop hand, damage, light and audio tail across the next cut. Distinguish intentional holds from duplicated action.
4. Inspect every visible line against speech. Check mouth opening and release, speaker, translation, reading time, occlusion and stale captions over cuts. Listen for lost consonants, clipped breaths, a masked punchline, earlier impacts louder than the climax and abrupt ambience changes. Compare alternate takes only if supplied.
5. Return the most important issues first. Give source and coverage, then a table of severity, in–out time, observed evidence, viewer impact, smallest fix preserving runtime and how to retest. Separate blockers, distractions and optional polish. End with what to preserve and any unverified checks. If nothing is confirmed, say so without manufacturing notes.

Example of the required specificity for a hypothetical 24 fps cut — “00:06.500–00:06.750 · The caption hides the handoff for six frames. Move this cue above the wrist. Check the first frame where the key changes hands.” Never reuse example times as findings.

## qc

Use the same read-only scope. Focus on delivery readiness. From the installed skill directory, use Python 3.9+, FFmpeg and ffprobe with absolute paths to the student's files.

```sh
python3 scripts/inspect_cut.py "/path/to/cut.mp4"
python3 scripts/check_export.py "/path/to/cut.mp4" --full-decode
```

The first command measures picture holds, black, silence and mix levels. Treat timestamps as review candidates. The second checks streams, timing and complete decoding. Add `--srt` for each available subtitle file. For a locked standard master use the expected frame count and exact rate from the approved timeline as described in [Review](review.md). Use [dialogue checks](review.md) when measured cues exist. Check the whole encoded picture, stereo, mono, first frame and final tail. Classify each check as passed, failed or unverified and list timestamped corrections. A successful process exit alone never proves editorial quality.
