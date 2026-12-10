---
name: setup-workspace
description: >-
  Sets up the user's agentic workspace — a router file (CLAUDE.md or AGENTS.md)
  plus context/ and projects/ subfolders. Smart-detects current state: if nothing
  is set up anywhere, runs the full init interview to create the workspace from
  scratch. If a workspace already exists, helps scope a new project, refresh the
  context files, or update guardrails. Use when the user says any of "set me up",
  "init my workspace", "create my agents.md", "set up claude for me", "add a new
  project to my setup", "refresh my context files", or similar.
version: 1.1.0
---

# Setup Workspace

Detect whether the user has an agentic workspace, then route to the right mode.

Use the user's request and answers already supplied. Write the authorised files with available file tools; if the destination is inaccessible, report the limit and offer an accessible destination. Choose the smallest mode that completes the request. Do not add unrelated setup work; a clear request covering several modes authorises that scope without requiring separate invocations.

## Step 1 — Detect the user's current state

Before doing anything else, look for an existing workspace. Check **both** scopes:

**Global scope:**
- `~/.claude/CLAUDE.md` (Claude Code / Desktop user)
- `~/.codex/AGENTS.md` (Codex user)
- `~/.claude/context/` or `~/.codex/context/` folder
- `~/.claude/projects/` or `~/.codex/projects/` folder

**Project scope (current working directory):**
- `./CLAUDE.md` or `./AGENTS.md`
- `./.claude/CLAUDE.md` or `./.codex/AGENTS.md`
- `./context/` folder
- `./projects/` folder

Use available file tools to check — never assume from memory. Keep each candidate root separate: a global router and an unrelated project's context files do not form one workspace. An application-managed `~/.claude/projects/` directory alone is not a user workspace. Prefer the root named by the user, then the relevant project root; ask only if multiple plausible roots would change where files are written.

**Note which of these expected pieces exist and which are missing** — this is what separates INIT from GAP-FILL:

- the router file (`CLAUDE.md` / `AGENTS.md`)
- `context/bio.md`
- `context/work.md`
- `context/company.md` (only relevant if the user works for an organisation)

A router with all of these = a *complete* workspace. A router with some missing = a *partial* one.

## Step 2 — Decide which mode to run

Based on what you found:

| Found | Default mode |
|---|---|
| Nothing anywhere | **INIT** (no question — just run it) |
| Router or user context exists but pieces are missing | **GAP-FILL** (Mode E) — create just what's missing |
| Complete workspace, no explicit user direction | **ASK** the user which mode they want |
| Workspace exists, user named a mode (e.g. "add a project for X") | Run that mode |

Explicit user direction takes precedence over the default routing rows. Reuse answers already present; do not repeat an interview just because a mode includes example questions.

When the next action is unclear, offer these choices:

> *"I can see you already have a workspace set up. What would you like to do?*
> *1. **Add a new project** — scope a current piece of work into `projects/<name>/`*
> *2. **Refresh your context files** — update `bio.md` / `work.md` based on what's changed*
> *3. **Add a guardrail** — append a new "always remember" rule to the router file*
> *4. **Re-run init from scratch** — start over (I'll back up the current files first)*
> *Or describe what you actually want."*

## Mode A — INIT (no workspace anywhere)

The user has nothing set up. Run the **full setup interview** to produce their first workspace.

Read [`references/init-interview.md`](references/init-interview.md) for the setup method.

Reuse known information, ask at most five missing questions one at a time, and write the files yourself. If the user explicitly asks to start over, first back up the existing files to a dated location outside the active workspace and report that location. Preserve material outside the agreed reset scope.

## Mode B — ADD PROJECT (workspace exists)

The user wants to scope a new piece of work into their existing setup. **Hand this off to
the `new-project` skill** — that's the dedicated tool for it.

`new-project` runs a light interview (goal, constraints, what's out of scope), proposes the
structure, and scaffolds `projects/<slug>/` with `overview.md`, `plan.md`, and `progress.md`,
then adds a one-line entry to the router file.

Don't scaffold the project inline here — `new-project` produces the richer, self-tracking
structure rather than a single `index.md`, and keeps project setup in one place.

## Mode C — REFRESH CONTEXT (workspace exists)

The user wants to update `bio.md` and/or `work.md`.

1. **Read the current files** first so you know what's there.
2. Use the changes the user supplied. If they have not supplied them, ask: *"What's changed since you last wrote these?"*
3. **Show a diff before saving:** quote what would change. Use negative framing — *"What's wrong with this?"* — not *"Look right?"*.
4. Save the concrete updates within the user's authorised scope; ask for a decision only if a proposed change goes beyond it.

## Mode D — ADD A GUARDRAIL (workspace exists)

User wants to add an "always remember" rule to the router file.

1. Capture the supplied rule verbatim; ask *"What's the rule?"* only if it is missing.
2. Append it to the router file's "Always remember" section. Don't reorder existing rules.
3. Show the updated section back to the user.

## Mode E — GAP-FILL (workspace exists but incomplete)

A router or user context exists, but expected pieces are missing. Fill **only the holes** — preserve existing content. An empty router may be populated; do not replace a nonempty one in this mode.

1. **Tell the user what you found and what's missing**, plainly. A request to fill those gaps already authorises that work; otherwise ask before expanding the scope.
2. Run a **short interview scoped only to missing information** — same rules as init (one question at a time, anchor on examples, one or two questions per missing file max):
   - Missing `work.md` → ask about their recurring weekly work.
   - Missing `bio.md` → ask role + who they serve + one sentence in their own voice.
   - Missing `company.md` → only if they work for an organisation; otherwise skip — don't create it.
   - Missing or empty router → rebuild it from the context files that *do* exist, plus the safety-floor guardrails (no auto-send, confirm destructive).
3. **Write the missing files yourself** with your file tools. Never output a code block for the user to paste.
4. **Leave existing files alone.** If an existing file looks weak too, say so and offer REFRESH separately — don't silently overwrite it here.
5. Confirm what you created (full paths) and what you left untouched.

## Composition notes

- **To scaffold a project**, hand off to `new-project` — it writes the overview/plan/progress structure and updates the router.
- **For project planning** after a project is scoped, suggest the user run `project-plan` (skill) on the new `overview.md` / `plan.md`.
- Keep work within the requested scope. Combine modes only when the user's request calls for them.

## Gotchas

- **Don't assume the workspace doesn't exist.** Always check first. Overwriting a real workspace is destructive.
- **Don't batch questions.** One at a time, always — same rule as the init interview.
- **Don't invent answers.** If you don't have info, ask or leave it blank with a `<TODO: ...>` marker.
- **Don't move files between scopes silently.** If a file already exists at global scope and the user wants project scope, ask before duplicating or moving.
- **Don't auto-detect "the user is on Claude vs Codex" by guessing.** If unclear, ask: *"Are you using Claude Code, Claude Desktop / Cowork, or Codex?"*
- **Do not expand setup by default.** Finding another possible improvement does not authorise changing it.
