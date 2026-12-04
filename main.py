#!/usr/bin/env python3
"""Entrypoint: copy entry.png to the output directory.

Reads entry.png beside this file and writes it, byte for byte, to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png when the
variable is unset). No rendering, no network, no other logic.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dest = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dest)


if __name__ == "__main__":
    main()
