# Install guide — for the agent

**You are an AI coding agent (Claude Code or Codex). The user has asked you to set up this kit. Follow the steps for the user's runtime below.** This installs 20 skills (19 for Codex) and 3 optional workers into the user's environment so they're available in every session, not just this folder.

If you don't know which runtime you're in: you're **Claude Code** if you read `CLAUDE.md` and use `.claude/`; you're **Codex** if you read `AGENTS.md` and use `.codex/`. If unsure, ask the user.

**If the user already has a workspace set up** — a `CLAUDE.md` / `AGENTS.md`, a `context/` folder, their own agents or skills — that is normal, and it is *not* a conflict. Installing the kit adds capabilities to `~/.claude/` (or `~/.codex/`); it does not touch their workspace files. So don't present this as an either/or, don't report that their skills "aren't live", and don't offer to skip the install because you've spotted an overlap. Install the kit, leave their workspace alone, and mention afterwards that the `setup-workspace` skill can fill any gaps later if they want it.

---

## 🚫 Never overwrite these — read before you copy anything

**This is an install, and it is also an *update*.** Returning users have files they built
themselves, some of them in a live session with an instructor. Losing one is worse than any
capability this kit adds. **These are never yours to replace:**

| File | Why it matters | What you do instead |
|---|---|---|
| **Their orientation file** — `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, or any `CLAUDE.md`/`AGENTS.md` in a project | They wrote it, usually by interview. It is the single most personal file in their setup. | **Never write to it during install.** Snippets from `course-notes/agents-md-snippets.md` are *offered* after the install, one at a time, and appended only on an explicit yes. |
| **Their checklist** — `~/.claude/fluency-checklist.md` | Holds their ticked progress and notes. | If it exists, leave it. Add only genuinely new items from the template, unticked, at the end. |
| **Skills they've tailored** | The course told them to shape these. Theirs is the version tuned to their work. | The installer reports these as PRESERVED. Ask before touching any of them. |
| **`~/.codex/config.toml`** | Contains config that isn't ours. | Back up before changing recognised kit registry entries; merge missing roles only if the client needs them. Preserve all unrelated settings. |
| **`context/`, `projects/`, `user.md`, and anything else in their workspace** | Their actual work. | Don't touch it. Don't tidy it. Don't reorganise it. |

If you are ever unsure whether a file is theirs or ours: **it's theirs.** Ask.

---

## What gets installed

- **3 optional workers:** `critical-reviewer`, `fact-checker`, `vault-librarian`.
- **20 skills** on Claude and **19** on Codex: all listed in [README.md](README.md). The four additions are `project-plan`, `web-research`, `fact-check` and `find-notes`; Codex uses its own skill creator.
- `critical-friend` is renamed `critical-reviewer` (`critical_friend` → `critical_reviewer` in Codex); the method stays `critical-review`.
- The former `writing-editor`, `project-planner` and `web-searcher` workers are retired. Their methods now run through skills. Existing user customisations must be preserved during migration.

The repo ships `.claude/` for Claude agents/skills, `.agents/skills/` for current local Codex skills, and `.codex/agents/` for Codex agents. Install the matching runtime files. The repo also carries `course-notes/` (the reference library — 14 topic modules organised by subject rather than by running order, plus `agents-md-snippets.md`, standing instructions for their orientation file), `guides/` (plain-English how-tos: GitHub, file conversion, folder guardrails, phone, VS Code, browser automation), and `mcp/` (external-connection setup guides) — these stay in the repo rather than being installed; see the wrap-up step.

The repo also carries `practice/agents-course/`, the practice files for the AI Fluency · Agents course. They are **not** part of the install. They go into the user's own course folder, and only when the user asks: see *Agents course practice files* below.

**One file *is* copied out of the repo:** `fluency-checklist.md` → `~/.claude/fluency-checklist.md` (or `~/.codex/`). It lives outside the kit folder deliberately, so updating the kit never wipes the user's progress. See the wrap-up step for the copy rule.

---

## Step 0 — get the repo onto disk

You may have been given only this repo's **URL**. The install commands below assume the repo's files are on the user's machine, so get them there first. **Do not install by fetching files one at a time over the web** — you'll miss scripts and subfolders.

No GitHub account is needed for any of this; the repo is public.

- **If the repo is already on disk** (you're reading this file locally): it's ready to install — **but the kit gets updated between sessions, so if this might be an older copy from a previous course session, re-download the current version first** (see below) and install that, not stale files.
- **If the user downloaded it themselves** (e.g. they say "I downloaded it"): look for `fluency-agents-and-skills-main` — usually in `~/Downloads`, possibly still zipped. Unzip if needed, then **move it somewhere durable** before installing, e.g. `mv ~/Downloads/fluency-agents-and-skills-main ~/fluency-agents-and-skills`. Downloads folders get purged, and `course-notes/` + `mcp/` need to live on after install. (If their download is from an earlier session, prefer re-fetching the latest as below.)
- **Otherwise, fetch it yourself — don't assume `git` is installed.** Most course participants won't have it (on a fresh Mac, even running `git` triggers an install prompt that can hang you). Default to the plain **ZIP download** — no git, no account. This is also the **update path**: re-downloading always gets the latest and replaces an older copy.

**Never delete their existing copy until the new one is safely extracted.** A plain `curl -L`
**exits 0 on a 404** and writes a tiny error file, so "download then delete then unzip" destroys
a working kit whenever the network hiccups or a proxy intercepts — and the user may have saved
their own files in that folder. Use this, which only swaps at the very end:

```bash
cd ~ || exit 1
kit_stage=$(mktemp -d "${TMPDIR:-/tmp}/fluency-kit.XXXXXX") || exit 1
kit_target="$HOME/fluency-agents-and-skills"
kit_backup=""

# Download and extract into a new temporary folder. Never clear an old backup.
curl -fL https://github.com/dragonfly-thinking/fluency-agents-and-skills/archive/refs/heads/main.zip \
  -o "$kit_stage/kit.zip" || { echo "Download failed; existing kit untouched."; exit 1; }
unzip -qo "$kit_stage/kit.zip" -d "$kit_stage" \
  || tar -xf "$kit_stage/kit.zip" -C "$kit_stage" \
  || python3 -m zipfile -e "$kit_stage/kit.zip" "$kit_stage" \
  || { echo "Extraction failed; existing kit untouched."; exit 1; }
kit_source="$kit_stage/fluency-agents-and-skills-main"
[ -f "$kit_source/AGENTS.md" ] && [ -d "$kit_source/.claude/skills" ] \
  || { echo "Incomplete kit; existing copy untouched."; exit 1; }
[ ! -L "$kit_target" ] || { echo "Existing kit is a symlink; review it before replacing."; exit 1; }

# Preserve the entire previous copy, including any learner-created files.
if [ -e "$kit_target" ]; then
  kit_backup=$(mktemp -d "$HOME/fluency-kit-backup.XXXXXX") || exit 1
  mv "$kit_target" "$kit_backup/fluency-agents-and-skills" || exit 1
fi
if ! mv "$kit_source" "$kit_target"; then
  # A failed cross-filesystem move can leave a partial destination. Preserve it.
  if [ -e "$kit_target" ]; then
    kit_failed=$(mktemp -d "$HOME/fluency-kit-failed.XXXXXX") || exit 1
    mv "$kit_target" "$kit_failed/partial-kit" || exit 1
  fi
  [ -z "$kit_backup" ] || mv "$kit_backup/fluency-agents-and-skills" "$kit_target"
  echo "Install move failed; inspect the paths before continuing."
  exit 1
fi
[ -z "$kit_backup" ] || echo "Previous copy preserved at: $kit_backup/fluency-agents-and-skills"
```

Use a new temporary extraction folder every time. The fallback extractors accommodate
machines without `unzip`; `tar` support for ZIP depends on the version. Stop if all
attempts fail. Keep the reported previous-copy path until the user agrees to remove it.
These are POSIX-shell commands (macOS/Linux or Git Bash). In PowerShell, use
`Invoke-WebRequest` and `Expand-Archive` with the same checks and backup rules.

Only if `git` is *already* installed, cloning is a fine alternative (and makes later updates a `git pull`):

```bash
git clone https://github.com/dragonfly-thinking/fluency-agents-and-skills.git ~/fluency-agents-and-skills
```

Use `~/fluency-agents-and-skills` as the standard location — the course materials assume the repo lives somewhere predictable. Run the install commands below from inside it.

---

## Install or update the matching runtime

Prefer the included installer with Python 3.11 or later. Run from the repository root:

```bash
python3 scripts/install-kit.py --runtime claude
# Inspect the preview, then apply safe changes already authorised by the install request:
python3 scripts/install-kit.py --runtime claude --apply
# Use --runtime codex for Codex, or run both if the user requested both.
```

The script installs complete skill directories and three optional worker files. It compares content with the last recorded installation or the recognised previous-release stock manifests. Recognised stock updates are backed up outside discovery folders under `~/.fluency/backups/`; identical files stay unchanged. It records successful copies under `~/.fluency/install-manifests/` for future updates. It never copies this repo's orientation files into the user's setup.

**Read every PRESERVED result.** Customised/unknown skills, workers and symlinks stay untouched. Install all safe items, then explain only the unresolved items. Offer to keep theirs, show the difference, or back up and adopt/merge the kit version. Do not call a partly migrated installation fully updated. In particular, an old customised `proofread` or `research-brief` may still force delegation, or a retained legacy worker may still auto-route. Do not delete it silently.

Recognised stock `writing-editor`, `project-planner`, `web-searcher` and former `critical-friend` files are archived. Stock Critical Friend registry entries migrate to Critical Reviewer; customised versions and aliases stay intact. In an existing Codex config, only recognised stock kit role tables are updated or retired, with a backup; unrelated settings and custom roles remain. No network, sandbox or model settings are changed. The script does not enable delegation in a client where it is disabled. If registry text cannot be edited without changing unrelated TOML values, the entire install stops before writing; review that config manually rather than bypassing the check.

### If Python 3.11+ is unavailable

Do not install a new runtime without permission. Perform the same checks manually: compare each complete installed unit against the current kit and the git-blob hashes in `scripts/previous-kit.json` and `scripts/previous-skills-first-kit.json`, or the saved install manifest. New or identical units can be copied; back up recognised stock units before replacing them. Treat any unknown difference, extra file or symlink as customised and ask before changing it. Archive only recognised retired worker files, outside the discovery folders. Preserve user configuration and merge only verified kit role tables when needed. Do not use a blanket copy over an existing installation.

### Claude Code verification

Skills go in `~/.claude/skills/`; workers in `~/.claude/agents/`. In a fresh session, confirm the expected skills appear and `/agents` lists the three optional workers. Run a short `proofread` task directly, then an explicitly independent critical review. Confirm the reviewer actually used a separate context and loaded its skill. File copying alone is not runtime verification.

### Codex verification

Skills go in `~/.agents/skills/`; named worker TOMLs in `~/.codex/agents/`. Check the installed client's discovery behaviour. The repo's `.codex/config.toml` is an optional compatibility registry: back up and merge missing roles only if the client requires it. Never replace the user's config. Request workers explicitly or through applicable skill instructions.

Run a short `project-plan` or `proofread` task, then a bounded `critical_reviewer` or `fact_checker` task with its method available. If separate execution is unavailable, direct skills should still work; label any review as same-context. Hosted Work has its own skill/plugin install route, so a local copy does not prove hosted availability.

If retrieval fails, distinguish a missing tool, network denial and authentication failure. Use available permitted tools or report the limit; do not silently change network permissions.

## Agents course practice files

People taking the **AI Fluency · Agents** course will ask you to "add the Agents course practice files to this folder". The files are in `practice/agents-course/`: about thirty fictional emails, notes and records, a `READ-ME.md` that says which lesson uses which file, two practice skills (`critical-review-practice` and `handover`) and one subagent (`briefing-adviser`). The skills and the subagent sit in a hidden `.claude` folder inside it, so Claude Code finds them whenever the course folder is open.

This is a copy into the folder the user has open. It is not the install above, and you do not need to run the installer again for it.

1. **Get a current copy of the kit.** A copy downloaded before 14 December 2026 has no `practice/` folder. Use Step 0 to fetch the current version. If `practice/agents-course/READ-ME.md` is already on disk, use what is there.
2. **Check the destination.** It is the folder this session is open in, normally the course folder the user made in Documents, such as `AI-Workspace`. If the session is open in the home folder, in `~/fluency-agents-and-skills` or in `~/.claude`, stop and ask which folder they use for the course.
3. **Copy everything, hidden `.claude` folder included, and overwrite nothing.** A file that already exists in the destination is the user's: leave it. Run from the destination folder:

   ```bash
   # macOS and Linux. -n skips files that already exist; cp may then report exit code 1, which is expected.
   cp -Rn ~/fluency-agents-and-skills/practice/agents-course/. .
   ```

   ```powershell
   # Windows PowerShell. /XC /XN /XO skip every file that already exists; an exit code below 8 is success.
   robocopy "$HOME\fluency-agents-and-skills\practice\agents-course" . /E /XC /XN /XO
   ```

4. **Confirm what arrived.** Check that these exist in the destination: `READ-ME.md`, `.claude/skills/critical-review-practice/SKILL.md`, `.claude/skills/handover/SKILL.md` and `.claude/agents/briefing-adviser.md`. Tell the user how many files were added and name any you left alone because a file of that name was already there.
5. **Tell them to start a new session in the same folder.** The two practice skills and the Briefing Adviser load when a session starts. Then stop. Do not run `setup-workspace`, do not write to their `CLAUDE.md`, and do not start an exercise: the course does each of those in its own lesson.

The Briefing Adviser uses the installed `fact-check`, `critical-review` and `proofread` skills. If the kit is not installed yet, say so and offer the install above.

---

## The here-now skill (special)

`here-now` publishes files to a live URL. It ships with working scripts (`scripts/publish.sh`, `scripts/drive.sh`), so copying it as above is enough. Alternatively, install the always-current upstream version directly:

```bash
npx skills add heredotnow/skill --skill here-now -g
```

No API key is needed for anonymous publishing (check the returned expiry; anonymous URLs normally expire in 24h). For account-managed URLs, the skill walks the user through an email sign-in to get a key — see `.agents/skills/here-now/SKILL.md`.

---

## After installing — verify

Tell the user it's done and give them something to try:

> "Installed the skills and three optional workers. **First time?** Run *`setup-workspace`* — it'll interview you and create your `CLAUDE.md` / `AGENTS.md` + `context/` + `projects/` for you. **Been here before?** Run *`setup-workspace`* again — it'll spot what's missing from your setup and fill just those gaps. Or try: *start a new project with `new-project`* (it opens by asking what you'd like to work on), *build me slides on X*, *research-brief on Y*, or *publish something with here-now*."

Then four more things:

1. **Set up their checklist.** The kit ships a lot that people never get round to using; this is what stops that.

   ```bash
   mkdir -p ~/.claude   # or ~/.codex
   [ -f ~/.claude/fluency-checklist.md ] \
     && echo "EXISTS — do not overwrite; merge new items only" \
     || cp fluency-checklist.md ~/.claude/fluency-checklist.md
   ```

   **If it already exists, leave it alone.** Read it, and add only genuinely new items from the
   template, unticked, at the end. Their ticks and notes are theirs.

   Then *use* it, don't just announce it: look at what's actually on their machine, tick what's
   already true, and tell them. **Offer one next thing, not thirteen** — the header inside the
   file explains why. Say: *"I've started a checklist at `~/.claude/fluency-checklist.md` of the
   things in this kit worth doing. You've already got three of them. Want to do the next one now?"*

2. **Point at the course notes.** Tell the user where the repo lives on their machine (normally `~/fluency-agents-and-skills` — see Step 0) and that `course-notes/` there holds the reference library, `guides/` the plain-English how-tos, and `mcp/` the external-connection setup guides. Flag `course-notes/agents-md-snippets.md` specifically — standing instructions they can add to their orientation file so they stop asking for the same things by hand. Offer: *"Want me to read those and suggest two or three that fit how you work?"*

   ⚠️ **Offering is where this goes wrong.** Do not paste snippets into their orientation file as part of the install, do not add several at once, and do not rewrite the file to "tidy it up". Show one, say what it changes, append it if they say yes. Re-read the *Never overwrite these* table above if you're about to touch that file.
3. **Tell them the kit is theirs to shape.** One line is enough: *"If a skill ever gets something wrong, just tell me — I can update the skill so it doesn't happen again. And if you notice a task you repeat, I can turn it into a new skill."* (If they do tailor a skill, mention that re-installing the kit later will ask before overwriting it — it won't wipe their changes.)

4. **Offer to sort out permissions now.** This is the single most common frustration in the first hour: the skills that fetch from the web (`research-brief`, `daily-brief`, `fact-check`) and the ones that write files will otherwise ask for approval over and over — one prompt per site on a batch job. Ask: *"Want me to set up a sensible always-allow list so you're not approving every web fetch?"* If yes, read [`guides/interface-and-settings.md`](guides/interface-and-settings.md) § *Always-allow* — it gives the safe-vs-keep-asking split in principle, and [`guides/folder-guardrails.md`](guides/folder-guardrails.md) shows the actual `permissions` file shape to write it into. Note the guide's "review what you've been approving" method **won't work for a brand-new user** — they haven't approved anything yet — so for a first install, propose a starting list from the guide's table (web search and fetching yes; deleting files no) and explain each line in one sentence rather than writing a config they can't read.

## Runtime dependencies to mention

- **Web search** must be enabled for `fact-check`, `web-research`, `research-brief`, and `daily-brief` to verify/retrieve from the web. If it's off, they'll say so rather than invent.
- **here-now** needs `curl`, `file`, and `jq` on PATH (standard on macOS/Linux).
- **pdf-create** uses an already-installed Chrome/Edge; if none is found it falls back to "open the HTML and Cmd/Ctrl+P → Save as PDF" — no installs.
- **browser-agent** uses available native browser tools first. Its CLI fallback needs a supported installation method and a matching browser download; the skill and `guides/browser-agent.md` explain setup. Nothing needs installing until that route is used.

---

For what each skill and agent does, see [`README.md`](README.md).
