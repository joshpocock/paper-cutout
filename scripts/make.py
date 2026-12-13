#!/usr/bin/env python3
"""One command: a photo, a script and a voice in, a paper cut-out video out.

  python scripts/make.py JOB --photo me.jpg [--open me_open.jpg] [--take my_voice.m4a]
                             [--desks my_desks/] [--cutouts my_cutouts/] [--no-person]
                             [--size 1080x1920] [--accent "#BA9926"] [--music bed.mp3] [--no-render]

--desks and --cutouts take folders of your own pictures, for example ChatGPT images made with the prompts in
references/chatgpt-prompts.md. Without them the desks are drawn in code and there are no extra cutouts.

JOB is a folder that holds script.txt (your words, plain text). Steps it runs, in order:
person, desks, voice, words, plan, score, build, render. It stops if the scorecard fails.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(script, *args):
    t0 = time.time()
    r = subprocess.run([sys.executable, str(HERE / script)] + [str(x) for x in args])
    if r.returncode != 0:
        print("stopped at %s" % script)
        sys.exit(r.returncode)
    return time.time() - t0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job")
    ap.add_argument("--photo", help="your head-and-shoulders photo (not needed with --no-person)")
    ap.add_argument("--desks", help="a folder of your own desk photos")
    ap.add_argument("--cutouts", help="a folder of pictures to cut out and drop on the desks")
    ap.add_argument("--no-person", action="store_true", help="no paper person: words and cutouts only")
    ap.add_argument("--open", dest="open_")
    ap.add_argument("--take", help="your own voice recording; without it a free local voice reads the script")
    ap.add_argument("--voice", default="am_michael")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--accent", default="#BA9926")
    ap.add_argument("--music")
    ap.add_argument("--no-render", action="store_true", help="stop after the page is built")
    a = ap.parse_args()
    job = Path(a.job)
    if not (job / "script.txt").exists():
        print("ERROR: put your script in %s first" % (job / "script.txt"))
        sys.exit(1)
    if not a.photo and not a.no_person:
        print("ERROR: give --photo, or --no-person for words and cutouts only")
        sys.exit(1)
    t0 = time.time()
    if not a.no_person:
        person = ["--photo", a.photo, "--accent", a.accent] + (["--open", a.open_] if a.open_ else [])
        run("person.py", job, *person)
    run("desks.py", job, *(["--from", a.desks] if a.desks else []))
    if a.cutouts:
        run("cutouts.py", job, "--from", a.cutouts)
    elif (job / "assets" / "cutouts.json").exists():
        (job / "assets" / "cutouts.json").unlink()
    run("voice.py", job, *(["--file", a.take] if a.take else ["--voice", a.voice]))
    run("words.py", job)
    run("plan.py", job, "--size", a.size, "--accent", a.accent, *(["--no-person"] if a.no_person else []))
    run("score.py", job)
    run("build.py", job)
    if not a.no_render:
        run("render.py", job, *(["--music", a.music] if a.music else []))
    print("all steps finished in %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
