#!/usr/bin/env python3
"""Entry point for the news-image-20261126 bounty (trial account b163).

The image itself is rendered at build time by gen.py and committed to
this repository as entry.png. This program is intentionally tiny and
uses only the Python standard library, because the grader runs with
no third-party packages installed: it copies entry.png next to this
file into the output directory the grader provides.

Usage (local check):
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
    # writes out/entry.png, byte-identical to entry.png in this repo
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    # Deterministic and offline: byte-identical output on every run, since
    # the image is committed in this repository and only copied, never drawn.
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    parent = os.path.dirname(dst)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
