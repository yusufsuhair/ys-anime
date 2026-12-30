"""Search or verify the kit, collect local files, or list exact duplicates."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
MEDIA = set(".mp4 .mov .mkv .webm .wav .aiff .m4a .mp3 .flac .ogg .png .webp .jpg .jpeg .srt .ass".split())


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def kit(query, verify):
    with (ROOT / "assets/manifest.csv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        p = ROOT / row["path"]
        if verify and (not p.is_file() or digest(p) != row["sha256"]):
            raise ValueError(f"Missing or changed asset: {p}")
        if query.casefold() in row["path"].casefold():
            print(p, "|", row["terms"])
    if verify:
        print(f"Verified {len(rows)} assets")


def local(folder):
    for p in sorted(folder.rglob("*")):
        if p.suffix.lower() not in MEDIA or p.is_symlink() or not p.is_file():
            continue
        if any(part.startswith(".") for part in p.relative_to(folder).parts):
            continue
        if p.resolve().is_relative_to(folder):
            yield p


def collect(folder, files):
    if folder.is_relative_to(ROOT):
        raise ValueError("Choose a student library outside the skill")
    for p in files:
        if p.is_symlink() or not p.is_file() or p.suffix.lower() not in MEDIA:
            raise ValueError(f"Unsupported source: {p}")
    folder.mkdir(parents=True, exist_ok=True)
    known = {digest(p): p for p in local(folder)}
    for p in files:
        key = digest(p)
        if key in known:
            print("Already present", known[key])
            continue
        target = folder / (key + p.suffix.lower())
        with target.open("xb") as out, p.open("rb") as src:
            shutil.copyfileobj(src, out)
        if digest(target) != key:
            raise ValueError(f"Copy verification failed: {target}")
        known[key] = target
        print("Verified copy", p, "->", target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("library")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--verify", action="store_true")
    search.add_argument("--folder", type=Path)
    copy = commands.add_parser("collect")
    copy.add_argument("folder", type=Path)
    copy.add_argument("files", type=Path, nargs="+")
    commands.add_parser("cleanup").add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command == "library" and args.folder is None:
        return kit(args.query, args.verify)
    folder = args.folder.resolve()
    if args.command == "collect":
        return collect(folder, args.files)
    if not folder.is_dir() or folder in (Path.home(), Path(folder.anchor)):
        parser.error("Specify a project directory")
    if args.command == "library":
        if args.verify:
            parser.error("--verify checks the bundled manifest only")
        for p in local(folder):
            if args.query.casefold() in str(p.relative_to(folder)).casefold():
                print(p)
        return
    groups = {}
    for p in local(folder):
        groups.setdefault(digest(p), []).append(str(p))
    print(json.dumps([paths for paths in groups.values() if len(paths) > 1], indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc))
