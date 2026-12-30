# Full episode workflow

## full

Use this workflow for full production. Respect exclusions such as “plan only”, “no music” or “keep the duration”. Read-only requests take priority. Track each stage in the conversation as complete, pending, skipped by request or blocked with a reason. Continue every independent step that can be completed with the available material.

1. **Find the starting point.** Identify goal, language, aspect, timing, supplied media, latest approved revision and locked changes. A brief starts at step 2, raw clips at 3, an edited timeline at 4 and an approved final at 6. Preserve student edits. Work on a revision in their project, never in the installed package.
2. **Preproduction.** Run plan, cast, storyboard and prompt. Give contiguous time ranges, one prompt per generation, reference assignments, expected last pose and review criteria. Prepare the sound plan and continuity checklist. With no footage, deliver these now and request the first clip. Leave generation to the student. Later prompts remain provisional until actual endings are known.
3. **Select and assemble.** Review all available takes, mark in/out and handles, check continuity and build the rough cut using post. Respect protected shots. Establish frame count and rate before effects. If a join fails, inspect source handles before proposing new footage.
4. **Perform and finish.** Add only treatments motivated by the brief. Align approved voice takes, lipsync and reaction beats. Spot environment, actions and score. Balance dialogue and mix, then time subtitles against final speech. Apply polish last. Recheck any changed join and line. With a locked cut, preserve picture timing.
5. **Save and inspect.** Save the requested revision and reopen it. Run audit and qc. Correct confirmed issues within the brief on the working revision and rerun affected checks. When the editor is unavailable, provide an executable local alternative where possible or an exact edit list. Label unapplied operations.
6. **Deliver.** Export only when requested. Use export, then optional vertical, upscale, cover, caption and release only within scope. Upload prepares a handoff for the student. End with actual paths, runtime, completed checks, outstanding decisions and the exact next input. Never mark an unrendered episode complete.

## post

Start from actual files. For each edit record source path, source in/out, timeline in/out, track, operation and reason. Use the student's connected editor where available. Preserve the original and manual changes, keep dialogue, effects, score, overlays and subtitles separate. Cut on intent, retain the entire contact and let reactions land. Compare the rough cut to the locked duration. Resolve gaps before mixing. Follow [editing](editing.md) and [performance](performance.md). Save and reopen the timeline and compare first, middle and last frames plus the final audio tail. Report the revision or any edit-list-only handoff. Post alone stops before a master export.

## Local assembly without an editor

For requested assembly with no connected timeline, copy [the editable cut list](../templates/cut.json) into the student's project. Set the exact fps (for example 24000/1001). List the selected shots in timeline order, each with a project-relative file, inclusive start frame and exclusive end frame. Review source paths before running. Keep all sources below the cut list directory.

```sh
python3 scripts/assemble.py "/project/cut.json" "/project/rough-v02.mp4"
python3 scripts/inspect_cut.py "/project/rough-v02.mp4"
```

The helper makes a new 1080p review copy with straight cuts and source sound. It needs FFmpeg with libx264, ffprobe and square-pixel, constant-rate SDR clips at the same frame rate. Silent clips receive silence. Short audio tails are padded. Check each join by ear. Retain the editable list. Change it and render another revision for timing adjustments. Handle layered effects, titles, alternate takes and mix automation separately. This rough cut is distinct from a saved editor project and a final delivery.
