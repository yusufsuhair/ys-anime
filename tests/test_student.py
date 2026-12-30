import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, ok=True):
    result = subprocess.run([str(x) for x in args], capture_output=True, text=True)
    if (result.returncode == 0) != ok:
        raise AssertionError(result.stderr + result.stdout)
    return result.stdout


def tool(name, *args, **kwargs):
    return run(sys.executable, ROOT / "scripts" / (name + ".py"), *args, **kwargs)


class Student(unittest.TestCase):
    def test_commands(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf8")
        names = re.findall(r'^\| `([a-z]+)` \|', skill, re.M)
        self.assertEqual(len(names), 46)
        self.assertEqual(len(set(names)), 46)
        self.assertTrue({"full", "audit", "qc", "help", "upload"} <= set(names))
        for p in ROOT.rglob("*.md"):
            text = p.read_text(encoding="utf8")
            for link in re.findall(r'\]\(([^)]+)\)', text):
                if "://" in link:
                    continue
                file, _, anchor = link.partition("#")
                target = p.parent / file
                self.assertTrue(target.is_file(), link)
                if anchor:
                    self.assertIn("## " + anchor + "\n", target.read_text(encoding="utf8"), link)

    def test_library(self):
        with (ROOT / "assets/manifest.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 48)
        self.assertIn("whoosh.wav", tool("library", "library", "whoosh", "--verify"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = ROOT / "assets/sfx/comedy/pop.wav"
            tool("library", "collect", root, original, original)
            self.assertEqual(len(list(root.iterdir())), 1)
            (root / "another.wav").write_bytes(original.read_bytes())
            self.assertEqual(len(json.loads(tool("library", "cleanup", root))[0]), 2)
            self.assertEqual(len(list(root.iterdir())), 2)

    def test_media(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            clip = root / "test scene.mp4"
            run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=320x180:r=24:d=1",
                "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "1", "-c:v", "libx264",
                "-c:a", "aac", clip)
            before = hashlib.sha256(clip.read_bytes()).digest()
            events = json.loads(tool("inspect_cut", clip))["candidates"]
            self.assertTrue({"black_start", "freeze_start", "silence_start"} <= {e["event"] for e in events}, events)
            self.assertEqual(list(root.iterdir()), [clip])
            self.assertEqual(before, hashlib.sha256(clip.read_bytes()).digest())
            silent = root / "mute.mp4"
            run("ffmpeg", "-v", "error", "-i", clip, "-an", "-c:v", "copy", silent)
            self.assertIn("no audio", json.loads(tool("inspect_cut", silent))["scope"])
            tool("deliver", "export", silent, root / "missing.mp4", ok=False)
            mix = root / "mix.mp4"
            run("ffmpeg", "-v", "error", "-i", clip, "-i", ROOT / "assets/sfx/combat/punch.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", mix)
            plan = root / "cut.json"
            spec = {"fps": "24", "shots": [{"file": mix.name, "in": 0, "out": 18},
                                          {"file": silent.name, "in": 6, "out": 24}]}
            plan.write_text(json.dumps(spec))
            rough = root / "rough.mp4"
            self.assertIn("Verified 36 frames", tool("assemble", plan, rough))
            self.assertIn("Full video and audio decode passed", tool("check_export", rough, "--full-decode"))
            tool("assemble", plan, rough, ok=False)
            spec["shots"][0]["out"] = 25
            plan.write_text(json.dumps(spec))
            tool("assemble", plan, root / "bad.mp4", ok=False)
            self.assertFalse((root / "bad.mp4").exists())
            for name, flags in (("export", []), ("vertical", ["--focus", "0.3"]),
                                ("upscale", ["--size", "640x360"])):
                dest = root / (name + ".mp4")
                self.assertIn("Checked output", tool("deliver", name, mix, dest, *flags))
                tool("deliver", name, mix, dest, *flags, ok=False)


if __name__ == "__main__":
    unittest.main()
