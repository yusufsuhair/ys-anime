# Using the command menu

Use the same words after the skill name in either app. Start with `/ys-anime help audit` in Claude Code or `$ys-anime help audit` in Codex. These are chat commands. Run Python helpers in a terminal only when working directly with local files.

## Audit a finished cut

Attach the cut or give the actual path. Supply original clips if you want take comparisons.

```text
/ys-anime audit full Review "Episode 02 v3.mp4". Focus on the handoff, subtitle timing and whether the final line is audible. Keep the 30-second runtime. Leave files untouched.
```

```text
$ys-anime audit full Review "Episode 02 v3.mp4". Focus on the handoff, subtitle timing and whether the final line is audible. Keep the 30-second runtime. Leave files untouched.
```

Expect coverage, prioritized findings with timestamps, specific fixes and details to preserve. A black frame or held pose is only a candidate until the scene is reviewed. With no accessible video the assistant should ask for it. To apply one finding later, name it and the destination revision.

## Start an episode from a brief

```text
/ys-anime full Two sisters compete to repair a lighthouse before dusk. One gives up her last battery to save the other's lamp. Plan 30 seconds in two 15-second clips. Explain in Malay. I will generate the clips myself.
```

```text
$ys-anime full Two sisters compete to repair a lighthouse before dusk. One gives up her last battery to save the other's lamp. Plan 30 seconds in two 15-second clips. Explain in Malay. I will generate the clips myself.
```

Expect cast notes, a timed storyboard, two draft prompts, reference and continuity instructions, a sound plan and a clear next input. After the first clip is supplied, confirm the battery hand and actual last pose before using prompt two.

## Resume from footage

```text
/ys-anime full Use my attached takes A and B. Keep the handoff continuous, reduce music under the last line, add English captions and save a new revision. Run QC. Hold export.
```

```text
$ys-anime full Use my attached takes A and B. Keep the handoff continuous, reduce music under the last line, add English captions and save a new revision. Run QC. Hold export.
```

With editor access, expect a checked working revision. Otherwise expect an edit list with source ranges, destination tracks and unapplied work. Once the cut is approved, use `export` for a master or `release` for local handoff materials.

## Choose one pass

| Situation | Words to type after the skill name |
| --- | --- |
| A cut feels rushed | `selection Compare take A and B for the complete turn. Give source frames and handles.` |
| A character switches hands | `continuity Trace the battery across the last two shots. Review only.` |
| A line gets buried | `dialogue Check the whisper at 00:12 in mono and propose local gain changes.` |
| You need a preview | `presets Make an entrance preview of landing.mp4 at 4 seconds. Save as landing-test.mp4.` |
| You need a technical check | `qc Check master.mp4 against 720 frames at 24 fps and dialogue.srt.` |
| You want a vertical cut | `vertical Keep both hands visible and review caption placement before delivery.` |
| You need handoff materials | `upload Prepare the local files and copy for my channel. I will publish manually.` |
