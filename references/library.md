# Local asset management

Run from the installed skill folder with Python 3.9+ and explicitly identified project paths. Keep student media outside the install. The helper supports common video, audio, still and caption files. It prints local results. Keep student paths out of public examples.

## library

Search the bundled manifest with `python3 scripts/library.py library whoosh --verify`. This verifies all bundled hashes, then lists matching paths and terms. For the student's named folder use `python3 scripts/library.py library --folder "/project/library"`. Audition likely matches, report origin, precise path, duration and suggested cue. A verified hash says nothing about permission or creative fit.

## collect

Confirm the exact selections and permission to reuse them. For excerpts first export the approved span into the project, retaining handles and a record of the original time range. Then run `python3 scripts/library.py collect "/project/library" "/project/take.wav"` for selected files only. The helper copies whole files with SHA-256 names, verifies each copy, and skips identical content. Record role, original name, source span, rights and destination in the student's project. Never import credentials or change the installed kit.

## cleanup

Use `python3 scripts/library.py cleanup "/project/renders"` on a named project subfolder. It reports groups of byte-identical media without modifying them. Identify linked timeline assets, approved masters, original takes and irreplaceable work before recommending anything. Group caches separately. Report potential savings, keeper and dependencies. Stop at the report. No deletion, movement or overwrite.
