# GitHub Contribution Graph Text

Write custom pixel-art text on your GitHub contribution graph using backdated git commits.

## What This Does

GitHub's contribution calendar has **7 rows (Sunday to Saturday)** and **52 to 53 week columns** per year. This script maps characters to a 3x5 pixel font (drawn across Tuesday–Saturday so the top two rows stay clean) and creates empty commits on the matching dates.

## Limits to Keep in Mind

- **Width limit:** A single year has **51–52 usable full week columns**.
  - Each letter is **3 columns** wide with **1 column** between letters and **2 columns** between words.
  - Depending on spaces, you can fit roughly **12 to 15 characters** per year.
  - If your text is too wide, `draw.py` will stop and tell you the exact column count before making any commits.
- **Supported characters:** `A-Z`, `0-9`, space, and `! : - . & ( )` (lowercase is automatically converted to uppercase).
- **Visibility:** Commits only show up on your public profile if:
  1. The repository is **public** (or you enabled *Include private contributions on my profile* in GitHub settings).
  2. The commits are pushed to the repository's **default branch** (`main`).
  3. Your local `git config user.email` matches an email verified on your GitHub account (your `@users.noreply.github.com` address works too).

## Quick Start

1. **Fork or clone this repo** (or create a fresh empty public repo on your GitHub account and copy `draw.py` into it):
   ```bash
   git clone https://github.com/nomaan5541/contribution-art.git
   cd contribution-art
   ```

2. **Make sure your Git email matches your GitHub account:**
   ```bash
   git config user.name "your-github-username"
   git config user.email "your-email@example.com"
   ```

3. **Preview your text first (no commits created):**
   ```bash
   python draw.py --year 2024 --text "PLEASE HIRE ME" --preview
   ```

4. **Generate the commits and push:**
   ```bash
   python draw.py --year 2024 --text "PLEASE HIRE ME"
   git push origin main
   ```

   On Windows, you can also double-click `run.bat` for an interactive prompt.

## Options

- `--year` — Target calendar year (e.g. `2024`)
- `--text` — Text to draw (12–15 chars max depending on spaces)
- `--commits` — Commits per pixel square (default: `6`)
- `--shade` — Green intensity: `dark`, `medium` (default, balanced for light and dark mode), or `light`
- `--preview` — Print the ASCII grid in your terminal without creating any commits

## How to Undo

Because all commits are created in this dedicated repository, you can delete the repository on GitHub (or reset the branch and force-push) anytime to remove the text from your contribution graph.
