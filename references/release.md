# Prepare the handoff

Keep a clean landscape master. For a portrait cover, compose a separate 1080×1920 image. Anchor the expression or action near the center. A centered 3:4 preview retains y=240 through 1679. Check the title and face in both crops and preview platform controls before posting.

Choose a short title that raises the story question. For a caption write a specific opening line, a one-sentence setup and a question about the choice. Avoid spoiling the final image. Use the student's own handle. If asked to credit the course, follow [the attribution guide](../assets/branding/README.md).

Before handoff verify the file version, audio, caption language, credit spelling, cover crop and permission for each supplied asset. Report files prepared and checks still outstanding. Leave account selection and publishing to the student.

## export

Identify the approved saved revision, expected frames, rational rate, intended mix and caption treatment. Export the active timeline through the student's editor when available. For a flat square-pixel SDR video with one mix, use the local helper below. It requires Python 3.9+, current FFmpeg with libx264, and ffprobe. Use new versioned filenames outside the installed package.

```sh
python3 scripts/deliver.py export "/project/locked.mp4" "/project/episode-v02.mp4"
python3 scripts/deliver.py vertical "/project/locked.mp4" "/project/portrait-v02.mp4" --focus 0.5
python3 scripts/deliver.py upscale "/project/locked.mp4" "/project/large-v02.mp4" --size 3840x2160
```

Run only the requested mode. The helper checks decoding, dimensions, stream timing, frame count and rate. For a standard master it also checks format and mix levels. Compare with the independent timeline record, reopen and listen through the encode. Report actual paths, size, duration, rate, mix and outstanding checks. Failed outputs are unapproved. Never replace an existing master.

## vertical

Inspect each shot's eyes, hands, text and contact before reframing. Default to 1080×1920. Preserve the full image with padding when cropping would hide action. For a stable shot use a checked horizontal crop, with focus 0 at the left edge and 1 at the right. Omit focus for fit. For moving subjects keyframe the crop per shot in the editor and retime no action. Reposition captions and inspect joins, platform controls and final frame.

## upscale

Confirm the requested dimensions, choose the cleanest pre-encode and inspect linework, gradients and subtitles. The helper uses Lanczos scaling with padding as needed. Compare matched frames at 100 percent for halos, stair steps and aliasing. State method and limitations. Keep native rate and the source master.

## cover

Use the approved frame and [editable templates](assets.md). Place the chosen title, part number if needed and only requested attribution. Replace the example art. Provide the editable copy plus a verified PNG if rendering is available. Inspect the full image, face, title and centered grid crop. Keep cover and master separate.

## caption

Draft copy in the requested language for each named destination. Preserve exact episode numbering. Offer a concise hook, setup and question, with a short title for video listings. Use only supplied handles, credits and links. If the request means timed speech text, route to subtitles.

## release

Inventory requested versions and select the approved master. Prepare requested variants, covers and copy. Pair each platform with the exact video, cover, caption, audio language and rights notes. Recheck duration, aspect and safe areas. List missing items and mark local files ready only after review. No network actions.

## upload

Prepare a manual upload packet for each named destination. Include destination account supplied by the student, exact files, caption, visibility, proposed date and time zone if relevant. Flag duplicate-post risk if publication history is unknown. Walk the student through selecting the matching cover, checking playback, captions and crop and reviewing visibility before they submit. Status stays “prepared locally” until the student provides publication evidence. Never access credentials or post for the student.
