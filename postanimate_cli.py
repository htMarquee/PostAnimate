#!/usr/bin/env python3
"""Entry point for PostAnimate.

Usage:
    python postanimate_cli.py animate poster.jpg -p "subtle floating particles"
    python postanimate_cli.py loop raw_video.mp4 --loop-mode crossfade
    python postanimate_cli.py prep poster.jpg --fit cover
"""

from postanimate.cli import main

if __name__ == "__main__":
    main()
