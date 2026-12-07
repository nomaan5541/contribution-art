# GitHub Contribution Graph Text

Turn an empty GitHub contribution graph into custom pixel-art text using backdated commits.

## Before & After

**Before** (empty year):

![Empty GitHub contribution graph](assets/before.png)

**After** (running `draw.py --year 2024 --text "PLEASE HIRE ME"`):

![Contribution graph spelling PLEASE HIRE ME](assets/after.png)

---

## How It Works

GitHub's yearly contribution calendar is a grid of **7 rows (Sunday–Saturday)** and **52–53 week columns**.  
`draw.py` maps your text onto a **3×5 pixel font** placed on **Tuesday through Saturday** (leaving Sunday and Monday blank as a top margin), then generates empty git commits (`git commit --allow-empty`) with `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE` set to each matching date.

## Limits & Rules

Before running the script, keep these limits in mind:

- **Column / character limit:** Each calendar year only has **51 to 52 usable full week columns** (weeks where Tuesday–Saturday all fall inside that year).
  - Each character is **3 columns** wide, with **1 column** between letters and **2 columns** between words (automatically tightened to 1 column if needed).
  - That gives you roughly **12 to 15 characters max** per year, depending on spaces.
  - If your text doesn't fit, `draw.py` stops and prints the exact column count before creating any commits.
- **Supported characters:** `A-Z`, `0-9`, space, and `! : - . & ( )` (lowercase input is automatically converted to uppercase).
- **Why commits might not show up:**
  1. The repository must be **public** (or enable *Include private contributions on my profile* in GitHub's Contribution settings).
  2. Commits must be on the repository's **default branch** (`main`).
  3. Your local `git config user.email` must match a verified email on your GitHub account (your `@users.noreply.github.com` address works too).

---

## Setup & Usage

1. **Create a new empty public repository** on GitHub (or fork/clone this one):
   ```bash
   git clone https://github.com/nomaan5541/contribution-art.git
   cd contribution-art
   ```

2. **Set your Git author to match your GitHub account:**
   ```bash
   git config user.name "your-github-username"
   git config user.email "your-verified-email@example.com"
   ```

3. **Preview your text first (no commits created):**
   ```bash
   python draw.py --year 2024 --text "PLEASE HIRE ME" --preview
   ```

4. **Generate the commits and push to GitHub:**
   ```bash
   python draw.py --year 2024 --text "PLEASE HIRE ME"
   git push origin main
   ```

   On Windows, you can also double-click `run.bat` for an interactive prompt that previews the grid before committing.

---

## Script Options

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--year` | *(prompt)* | Target calendar year (e.g. `2024`) |
| `--text` | *(prompt)* | Text to render (max ~12–15 chars) |
| `--commits` | `6` | Commits per pixel square (`1`–`50`) |
| `--shade` | `medium` | Intensity level (`dark`, `medium`, `light`) |
| `--preview` | `false` | Print the ASCII grid without creating commits |

---

## Undoing / Removing It

Because all commits are isolated in this single repository, you can delete the repository on GitHub (or reset `main` back to the initial commit and force-push) anytime to remove the text from your profile.
