#!/usr/bin/env python3
"""Entry point for animated poster generation.

Usage:
    python animate_poster.py animate poster.jpg -p "subtle floating particles"
    python animate_poster.py loop raw_video.mp4 --loop-mode crossfade
    python animate_poster.py prep poster.jpg --fit cover
"""

from poster_animator.cli import main

if __name__ == "__main__":
    main()
