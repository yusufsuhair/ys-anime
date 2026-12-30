# Student production kit

All paths here start at the installed skill folder. Copy editable files into the student's project before making changes. The [manifest](../assets/manifest.csv) lists source, terms and SHA-256 for each asset. Branding remains optional.

## Type and captions

Install the four TTF files under `assets/fonts` for your user account and restart your editor. Open a copy of the corresponding `assets/subtitles` file in Aegisub or another ASS editor. Replace the sample line, then time it against speech. These presets use a 1920×1080 canvas and bottom-center alignment. Numbers are ASS script units.

| Preset | Font | Size | Outline | Shadow | Bottom margin |
| --- | --- | ---: | ---: | ---: | ---: |
| cinematic.ass | Lora | 66 | 3 | 2 | 92 |
| comedy.ass | Bangers | 90 | 6 | 4 | 110 |
| dialogue.ass | Barlow Condensed Bold | 76 | 4 | 2 | 84 |
| japanese.ass | Mochiy Pop One | 58 | 4 | 2 | 92 |

![Rendered examples from the four subtitle presets](../assets/previews/subtitles.png)

For a burn-in test with FFmpeg built with libass, copy the edited ASS file and its font into your project as `captions.ass` and `fonts/<font file>`. From that project run

```sh
ffmpeg -n -i scene.mp4 -vf "ass=captions.ass:fontsdir=fonts" -c:v libx264 -crf 18 -c:a copy caption-test.mp4
```

Check rare kanji, line length, phone readability and overlap with action. SRT conversion discards the style.

## Sound library

Use the filenames below with the .wav extension. All audio is stereo 48 kHz PCM. Listen for the transient and place it on contact. Start quietly under dialogue. Use short crossfades to extend ambience.

| Directory under assets/sfx | Clips | Try this |
| --- | --- | --- |
| combat | punch, kick, clash, explosion, whoosh | Lead contact with a swish. Keep the blade ring audible after the cut. |
| comedy | reaction, awkward, pop, sting | Choose the spring, spaced clicks, bubble or brass accent. Leave a beat of room tone first. |
| cinematic | riser, impact, transition, tension | End the four-second swell at the reveal. Center the airy sweep over a cut. |
| environment | rain, wind, footsteps, city, forest | Choose one bed. Align each footfall separately. |

Each file in `assets/music` is a 24-second instrumental cue with a tail. Try **battle.wav** when brass enters over the running strings, **emotional.wav** for the space between piano and strings, **comedy.wav** for plucked answers or **suspense.wav** for the gradual low swell. Treat these as short cues. Audition the ending before repeating or cutting. Keep generated footage free of background music so you can mix these separately.

## Effects and editing

The four QuickTime Animation MOV overlays in `assets/vfx` have straight alpha at 1920×1080 and 24 fps. Place them above picture with normal blending. Use speed-lines for 12 frames of acceleration, impact for three frames of contact, dust for a 30-frame landing or flash for a five-frame memory cue. Avoid repeated flashes. Prefer dust alone for sensitive viewers.

For a reversible preview, run the following from the skill folder with Python 3.9+, FFmpeg with libx264 and ffprobe. Replace the two paths with your own. On Windows use `py -3` instead of `python3`.

```sh
python3 scripts/preview_edit.py entrance "/path/to/scene.mp4" "/path/to/new-preview.mp4" --at 4
```

Use a short, aligned SDR clip. The preview fits it inside 1080p, mixes the first audio track if present and refuses an existing destination. The cue is in seconds. Give entrance four seconds of lead and 1.25 seconds after. Effects beyond the clip are trimmed.

| Preset | Cue point | Result |
| --- | --- | --- |
| entrance | Landing | A rising sound and speed lines lead to a bass hit and dust |
| flashback | First frame of memory | Brief light wash and a sweep with a less saturated shot. Apply to the memory clip only. |
| comedy | End of the setup | The reaction lands a quarter second later |
| finishing | Whole clip | Slight contrast, saturation and edge adjustment. Compare with the clean source. |

The [preset file](../assets/presets/edits.json) lists each layer as a relative file, offset in seconds and optional audio gain in dB. Preserve the original timeline. Use the preview to decide which changes belong in the final cut.

## Editable covers

Open [the landscape thumbnail](../assets/covers/thumbnail.svg) or [portrait cover](../assets/covers/social.svg) in a vector editor with Barlow Condensed Bold installed. Replace the episode art group, keep the contrast layer, edit the episode number and two title lines, then export a PNG at the document size. Preview the centered portrait crop before publishing.

## assets

Select only the production files relevant to the brief. Return their installed paths, exact roles, placement times and source terms. Check the manifest before claiming a file is available. For custom materials use [library](library.md).

## fonts

Match the writing system and tone to one of the four styles above. Return the font path, ASS path and proposed size, outline and margins. Test representative text for glyphs and clipping. Never install system fonts silently.

## vfx

Choose one motivated overlay. Name its file, blend mode, start frame, contact frame and endpoint at the project's rate. Compare with the clean shot. Omit it if it hides the action.

## presets

Match a treatment to the scene, state lead time and tail needs and choose a safe output location. Use the preview command above only for requested previews. Inspect the result before recommending timeline changes.

## music

Audition the four supplied cues against the desired feeling. Return the best fit and one alternative with exact source paths, entry point, dramatic accent and exit. For a timed placement run score. Do not imply that existing cues were newly composed for the student's scene.
