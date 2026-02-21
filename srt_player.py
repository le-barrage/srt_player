#!/usr/bin/env python3
"""
SRT Subtitle Player
Usage: python srt_player.py <file.srt> [--start HH:MM:SS | MM:SS | seconds]
"""

import sys
import os
import re
import time
import argparse
import signal


def parse_start_time(value):
    parts = value.strip().split(":")
    try:
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        elif len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
        else:
            return float(parts[0])
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid time format: '{value}'. Use HH:MM:SS, MM:SS, or seconds.")


def parse_srt(filepath):
    with open(filepath, "r", encoding="utf-8-sig") as f:
        content = f.read()

    pattern = re.compile(
        r"\d+\s+"
        r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*"
        r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s+"
        r"(.*?)"
        r"(?=\n\s*\n\d+\s|\Z)",
        re.DOTALL,
    )

    subtitles = []
    for m in pattern.finditer(content):
        h1, m1, s1, ms1 = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        h2, m2, s2, ms2 = int(m.group(5)), int(m.group(6)), int(m.group(7)), int(m.group(8))
        start = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000
        end   = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000
        text  = re.sub(r"<[^>]+>", "", m.group(9)).strip()
        subtitles.append((start, end, text))

    return sorted(subtitles, key=lambda x: x[0])


def clear():
    os.system("clear")


def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02}:{m:02}:{s:02}"


def main():
    parser = argparse.ArgumentParser(description="SRT Subtitle Player")
    parser.add_argument("file", help="Path to the .srt file")
    parser.add_argument(
        "--start", "-s",
        metavar="TIME",
        type=parse_start_time,
        default=0.0,
        help="Start time: HH:MM:SS, MM:SS, or seconds (e.g. --start 30:00)",
    )
    args = parser.parse_args()

    subtitles = parse_srt(args.file)
    if not subtitles:
        print("No subtitles found.")
        sys.exit(1)

    start_offset = args.start
    idx = next((i for i, (_, e, _) in enumerate(subtitles) if e > start_offset), len(subtitles))

    clear()
    print(f"Loaded {len(subtitles)} subtitle(s) from: {args.file}")
    if start_offset:
        print(f"Starting from: {format_time(start_offset)}")
    print("\nPress Enter to start.")
    input()

    wall_start = time.monotonic()

    def playback_time():
        return time.monotonic() - wall_start + start_offset

    while idx < len(subtitles):
        start, end, text = subtitles[idx]

        wait = start - playback_time()
        if wait > 0:
            time.sleep(wait)

        clear()
        print(f"[{format_time(start)} → {format_time(end)}]\n")
        for line in text.splitlines():
            print(f"{line}".center(os.get_terminal_size().columns))

        duration = end - playback_time()
        if duration > 0:
            time.sleep(duration)

        idx += 1

    clear()
    print("Subtitles finished.")

def sigint_handler(signal, frames):
    print('\nExiting...')
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, sigint_handler)
    main()
