#!/usr/bin/env python3
"""
Draw pixel-art text on a GitHub contribution graph using backdated commits.
"""

import argparse
import datetime
import os
import subprocess
import sys

# 3x5 pixel font (placed on Tue-Sat rows so there is a 2-row top margin).
FONT = {
    "A": ["###", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": ["###", "#..", "#..", "#..", "###"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "###", "#..", "###"],
    "F": ["###", "#..", "###", "#..", "#.."],
    "G": ["###", "#..", "#.#", "#.#", "###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "J": ["###", "..#", "..#", "#.#", "###"],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#.#", "###", "#.#", "#.#", "#.#"],
    "N": ["###", "#.#", "#.#", "#.#", "#.#"],
    "O": ["###", "#.#", "#.#", "#.#", "###"],
    "P": ["###", "#.#", "###", "#..", "#.."],
    "Q": ["###", "#.#", "#.#", "###", "..#"],
    "R": ["###", "#.#", "##.", "#.#", "#.#"],
    "S": ["###", "#..", "###", "..#", "###"],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "W": ["#.#", "#.#", "#.#", "###", "#.#"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "Z": ["###", "..#", ".#.", "#..", "###"],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", "###", "..#", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", "..#", ".#.", ".#."],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
    "!": [".#.", ".#.", ".#.", "...", ".#."],
    ":": ["...", ".#.", "...", ".#.", "..."],
    "-": ["...", "...", "###", "...", "..."],
    ".": ["...", "...", "...", "...", ".#."],
    "&": [".#.", "#.#", ".#.", "#.#", ".##"],
    "(": [".#.", "#..", "#..", "#..", ".#."],
    ")": [".#.", "..#", "..#", "..#", ".#."],
    " ": ["...", "...", "...", "...", "..."],
}

SUPPORTED_CHARS = "".join(sorted(FONT.keys()))
ROW_OFFSET = 2  # Start on Tuesday (row 2) so Sun & Mon stay blank


def get_usable_week_sundays(year: int) -> list[datetime.date]:
    """Return Sundays of weeks in `year` where Tue-Sat all fall inside `year`."""
    jan1 = datetime.date(year, 1, 1)
    dec31 = datetime.date(year, 12, 31)
    # Python weekday(): Mon=0..Sun=6 -> days since Sunday:
    days_since_sun = (jan1.weekday() + 1) % 7
    cur_sun = jan1 - datetime.timedelta(days=days_since_sun)

    sundays = []
    while cur_sun <= dec31:
        tue = cur_sun + datetime.timedelta(days=2)
        sat = cur_sun + datetime.timedelta(days=6)
        if tue >= jan1 and sat <= dec31:
            sundays.append(cur_sun)
        cur_sun += datetime.timedelta(days=7)
    return sundays


def _render_rows(cleaned: str, word_gap: int) -> list[str]:
    rows = [""] * 5
    for idx, ch in enumerate(cleaned):
        if ch == " ":
            for r in range(5):
                rows[r] += "." * word_gap
        else:
            if idx > 0 and cleaned[idx - 1] != " ":
                for r in range(5):
                    rows[r] += "."
            glyph = FONT[ch]
            for r in range(5):
                rows[r] += glyph[r]
    return rows


def build_grid(text: str, max_cols: int) -> list[str]:
    """Convert text into 5 pixel rows, or raise ValueError if invalid/too wide."""
    cleaned = " ".join(text.upper().strip().split())
    if not cleaned:
        raise ValueError("Text cannot be empty.")

    bad = sorted({ch for ch in cleaned if ch not in FONT})
    if bad:
        raise ValueError(
            f"Unsupported character(s): {' '.join(bad)}. "
            "Allowed: A-Z, 0-9, space, and ! : - . & ( )"
        )

    rows = _render_rows(cleaned, word_gap=2)
    if len(rows[0]) > max_cols:
        rows = _render_rows(cleaned, word_gap=1)

    width = len(rows[0])
    if width > max_cols:
        raise ValueError(
            f"Text '{cleaned}' needs {width} columns, but {year_label(max_cols)} "
            f"only has {max_cols} usable columns (~13-15 chars max)."
        )
    return rows


def year_label(max_cols: int) -> str:
    return f"this year ({max_cols} cols)"


def render_preview(rows: list[str], total_cols: int, left_pad: int) -> str:
    days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    lines = []
    for r in range(7):
        prefix = f"{days[r]} "
        if r < ROW_OFFSET:
            lines.append(prefix + "." * total_cols)
        else:
            body = ("." * left_pad) + rows[r - ROW_OFFSET]
            body = body.ljust(total_cols, ".")
            lines.append(prefix + body.replace("#", "#").replace(".", "."))
    return "\n".join(lines)


def _create_empty_commit(commit_date: datetime.date, index: int, tag: str) -> None:
    dt_str = f"{commit_date.isoformat()}T12:{index % 60:02d}:{index // 60:02d}"
    env = os.environ.copy()
    env["GIT_AUTHOR_DATE"] = dt_str
    env["GIT_COMMITTER_DATE"] = dt_str
    subprocess.run(
        [
            "git",
            "commit",
            "--allow-empty",
            "-m",
            f"art({tag}): {commit_date.isoformat()} #{index + 1}",
        ],
        env=env,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def make_commits(
    year: int,
    text: str,
    commits_per_day: int,
    shade: str = "dark",
    dry_run: bool = False,
) -> int:
    sundays = get_usable_week_sundays(year)
    max_cols = len(sundays)
    rows = build_grid(text, max_cols)
    width = len(rows[0])
    left_pad = (max_cols - width) // 2

    print(
        f"\nYear {year} | Text: '{' '.join(text.upper().split())}' "
        f"| Width: {width}/{max_cols} cols | Shade: {shade}"
    )
    print(render_preview(rows, max_cols, left_pad))

    if dry_run:
        return 0

    total_commits = 0
    for col_offset in range(width):
        sun = sundays[left_pad + col_offset]
        for row_idx in range(5):
            if rows[row_idx][col_offset] == "#":
                commit_date = sun + datetime.timedelta(days=ROW_OFFSET + row_idx)
                for n in range(commits_per_day):
                    _create_empty_commit(commit_date, n, str(year))
                    total_commits += 1

    # GitHub scales green intensity relative to the year's busiest day.
    # Adding a higher-count anchor on Dec 31 shifts the text pixels to lighter green.
    anchor_mult = {"dark": 0, "medium": 2, "light": 3}[shade]
    if anchor_mult:
        dec31 = datetime.date(year, 12, 31)
        anchor_count = commits_per_day * anchor_mult
        for n in range(anchor_count):
            _create_empty_commit(dec31, n, f"{year}-anchor")
            total_commits += 1

    return total_commits


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Draw pixel text on your GitHub contribution graph."
    )
    parser.add_argument("--year", type=int, help="Target year (e.g. 2024)")
    parser.add_argument("--text", type=str, help="Text to draw (max ~13-15 chars)")
    parser.add_argument(
        "--commits",
        type=int,
        default=6,
        help="Commits per pixel square (default: 6)",
    )
    parser.add_argument(
        "--shade",
        choices=["dark", "medium", "light"],
        default="medium",
        help="Green shade for text pixels: dark, medium (default), or light",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Preview the grid without creating any git commits",
    )
    args = parser.parse_args()

    if not os.path.isdir(".git") and not args.preview:
        print("Error: run this script inside an initialized git repository.")
        return 1

    year = args.year
    text = args.text

    if year is None:
        raw_year = input("Enter year (e.g. 2024): ").strip()
        try:
            year = int(raw_year)
        except ValueError:
            print("Invalid year.")
            return 1

    if text is None:
        text = input("Enter text (max ~13-15 chars, e.g. PLEASE HIRE ME): ").strip()

    if args.commits < 1 or args.commits > 50:
        print("Commits per pixel must be between 1 and 50.")
        return 1

    try:
        count = make_commits(year, text, args.commits, shade=args.shade, dry_run=args.preview)
    except ValueError as exc:
        print(f"Error: {exc}")
        return 1

    if args.preview:
        print("\n(Preview only — no commits were created.)")
    else:
        print(f"\nCreated {count} commits for {year}. Run 'git push' to update GitHub.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
