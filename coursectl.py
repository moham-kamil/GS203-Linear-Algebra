"""Build GS203 lectures with the bundled course framework."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
COURSE = ROOT / "course"
LECTURES = json.loads((ROOT / "lectures.json").read_text())


@contextmanager
def workspace():
    with tempfile.TemporaryDirectory(prefix="gs203-build-") as tmp:
        work = Path(tmp) / "course"
        shutil.copytree(COURSE, work, ignore=shutil.ignore_patterns(
            "media", "slides", "slides_review", "__pycache__"))
        yield work


def course_environment(work):
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(filter(None, (str(work), env.get("PYTHONPATH"))))
    return env


def build(args):
    ids = list(LECTURES) if args.lecture == "all" else [args.lecture]
    if args.section and any(not name.replace("_", "").isalnum() for name in args.section.split(",")):
        raise ValueError("Section names must be comma-delimited identifiers")
    if args.section and (len(ids) != 1 or not LECTURES[ids[0]]["sections"]):
        raise ValueError("Choose one lecture with section support")
    for ident in ids:
        item = LECTURES[ident]
        target = ROOT / "build" / ident / (args.section or "full") / args.mode / args.profile
        if target.exists():
            raise FileExistsError(f"Move the previous build out of {target} before rebuilding")
        target.mkdir(parents=True)
        quality, fps = {"preview": ("-ql", "30"), "720p": ("-qm", "30"), "final": ("-qh", "60")}[args.profile]
        with workspace() as work:
            env = course_environment(work)
            for key in ("LECTURE_SECTION", "LECTURE_QA_DIR", "LECTURE_SLIDES"):
                env.pop(key, None)
            if args.section:
                env["LECTURE_SECTION"] = args.section
            env.update(LECTURE_SLIDES=str(int(args.mode == "slides")), LECTURE_QA_DIR=str(target / "qa"))
            subprocess.run([sys.executable, "-m", "manim", quality, "--fps", fps,
                            "--media_dir", str(target / "media"),
                            item["file"], item["scene"]], cwd=work, env=env, check=True)
            # Manim Slides stores the deck relative to the working directory;
            # its clip paths must remain valid after the staged source is removed.
            for folder in ("slides", "slides_review"):
                deck = work / folder / (item["scene"] + ".json")
                if args.mode == "slides" and deck.is_file():
                    shutil.copytree(work / folder, target / folder)
                    config_path = target / folder / deck.name
                    config = json.loads(config_path.read_text())
                    for entry in config["slides"]:
                        for key in ("file", "rev_file"):
                            if not entry.get(key):
                                continue
                            old = Path(entry[key])
                            original = old if old.is_absolute() else work / old
                            if original.is_relative_to(work / folder):
                                original = target / folder / original.relative_to(work / folder)
                            if not original.is_file():
                                raise FileNotFoundError(original)
                            entry[key] = str(original)
                    config_path.write_text(json.dumps(config, indent=2))
                    break
            else:
                if args.mode == "slides":
                    raise FileNotFoundError(f"No deck generated for {item['scene']}")
        print(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    command = sub.add_parser("build")
    command.add_argument("lecture", choices=["all", *LECTURES])
    command.add_argument("--profile", choices=("preview", "720p", "final"), default="preview")
    command.add_argument("--mode", choices=("video", "slides"), default="video")
    command.add_argument("--section")
    args = parser.parse_args()
    build(args)


if __name__ == "__main__":
    main()
