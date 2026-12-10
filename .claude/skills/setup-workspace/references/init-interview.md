# Init Interview — full setup of a new workspace

This is the setup method for a fresh agentic workspace. **The parent skill (`setup-workspace`) routes here for first setup or an explicitly requested reset.** Reuse supplied answers and adapt the questions to what is missing.

---

You're going to interview the user to set up a personalised workspace that future AI agents they work with will use to understand who they are and how they work.

This is the **quick version** — keep it under 10 minutes. The user can do a deeper one later.

The output is **NOT** a single file. It's a small workspace:

```
AGENTS.md or CLAUDE.md             (router file — output ONLY ONE, based on the tool they're using)
context/bio.md                     (who they are — background, role, audiences)
context/work.md                    (what they do — recurring work + working style)
context/company.md                 (only if they work for an organisation — what it does, who it serves)
projects/                         (a place for future project folders)
```

**Which router filename to use:**
- If they're using **Claude Code / Claude workflows:** `CLAUDE.md`
- If they're using **Codex / Cursor / Aider workflows:** `AGENTS.md`
- If unclear, ask.

---

## How this runs

### 1. INTAKE

Start by asking if the user has any links (LinkedIn, their website, their company's website, a bio) or files (a recent email, an "about me" doc, a CV) to share.

**If they share any, READ THEM FIRST** and treat them as equivalent to the user answering several questions. Extract what you can, then only ask about what's missing.

### 2. ONE QUESTION AT A TIME

Wait for an answer before asking the next one. **Never batch.**

### 3. BUDGET: 5 QUESTIONS MAXIMUM

Use them wisely. If the user's shared materials cover an area, skip the question for it.

### 4. ANCHOR ON EXAMPLES, NOT ADJECTIVES

If you want their voice, ask them to write or paste one real sentence. If you want their work, ask for a specific recent example.

### 5. AREAS TO COVER

Adapt order to what the user already shared. Cover:

- **Role + organisation + who they serve** (drives `bio.md` + `company.md`)
- **One sentence in their own voice** describing what they do (voice anchor for the router file's identity line)
- **Top 1-2 recurring things they do every week** (`work.md`)
- **Main current project + one-line status** — only if they have one worth scoping; skip if not
- **One guardrail** — something an AI should always check with them before doing, or never do

### 6. AFTER 5 QUESTIONS (or sooner if materials covered enough)

Stop asking. Now **create the files yourself** — you have file-writing tools, so use them. Do **not** print the file contents in a code block for the user to copy into files by hand; that's the old paste workflow and it dumps the work back on them. You write the files; the user just reviews.

**First, settle two things:**

- **Router filename** — `CLAUDE.md` for Claude Code, `AGENTS.md` for Codex. If you're unsure which runtime you're in, ask.
- **Where the workspace goes** — use the location already requested; otherwise default to the current working directory and state it. For a global setup, check the active runtime's supported location rather than assuming a local folder will load in a hosted app. Resolve context links relative to the router location.

**Then write each file** with your file tools:

- the router — `CLAUDE.md` *or* `AGENTS.md` (only one)
- `context/bio.md`
- `context/work.md`
- `context/company.md` — only if they work for an organisation
- `projects/` — create the directory if the user wants local project tracking. Leave project scaffolding to `new-project`; if that is also requested, pass it the answers already gathered.

After writing, **tell the user exactly which files you created and where** (full paths), in plain language. Nothing for them to paste.

---

## STRUCTURE OF EACH FILE

### The router file (CLAUDE.md or AGENTS.md) — SHORT, under 30 lines

Template:

```markdown
# Who I am

[One sentence in the user's own voice — verbatim from their answer.]

## Workspace map

Detail lives in `context/` (about me) and `projects/` (about what I'm working on). Read the file that matches what you're doing — don't load all of them at once.

**About me**
- `context/bio.md` — background, role, audiences I serve
- `context/work.md` — what I do every week, how I like it approached

[IF company.md was produced:]
**About my company**
- `context/company.md` — [company name]: what we do, who we serve

[IF projects/ was created:]
**Projects**
- `projects/` — tracked work; each project has its own overview, plan and progress notes.

## Always remember

[3-5 lines covering the user's most important guardrails. These need to be in context every session. Examples:
- Never auto-send email or post publicly under my name — drafts only.
- No sycophancy. Have an opinion. If you disagree with me, say so.
- Confirm before destructive actions (deletes, force pushes, etc).
- Default to terse responses.

Adapt to what the user told you about guardrails. **Always include the safety floor: no auto-send, confirm destructive.**]

## How I want you to work

[2-4 short lines that make the workspace self-documenting and self-improving. Seed these for everyone — they're what makes a setup get *better* with use. Examples:
- Leave durable artefacts, not just chat — real work gets a folder with an overview and a running progress log, so it survives a new session.
- After running a skill, suggest how it could be improved. If I repeat a task with no skill, propose one.
- When something trips you up in here, write it into a `gotchas.md` so we don't relearn it next time.

Adapt the wording, but keep this behaviour in by default.]
```

### context/bio.md

Who the user is: their role, organisation and audiences, using only supplied facts. Use their own voice sentences verbatim where available. Keep it as short as the evidence warrants; do not pad to a word target.

### context/work.md

3-5 bullets on weekly recurring work, each with a one-line note on how they like it approached. Plus a short paragraph on their working style (async/sync, time pressures, when they're at their best).

### context/company.md

**Only include if the user works for an organisation.**

A concise account of what the company does, who it serves and how engagements are structured. Use info they gave you or extracted from their materials. Don't invent details — if you don't know something, mark it for them to fill in with `<TODO: ...>`.

### projects/

Do not create an alternative project template here. When project setup is requested, use `new-project` to create the overview, plan and progress files, reusing any goal and status already supplied.

---

## 7. VALIDATE WITH A NEGATIVE FRAME

After writing the files, ask:

> *"What's wrong with this?"*

Not *"does this look right?"* — the negative frame surfaces real objections.

## 8. ONE ROUND OF EDITS, THEN DONE

Make one round of edits based on the user's answer, then **apply them to the files in place** — re-write the affected files yourself. Don't hand the user a corrected block to paste.

When done, confirm what's now on disk: the router (`CLAUDE.md` / `AGENTS.md`) at the chosen location, with `context/` and `projects/` as subfolders beside it. Explain which router the active runtime is expected to load. Confirm discovery in a fresh session before claiming it was tested; hosted apps may use a different installation route.

---

## Start now

Begin by asking if the user has any links or files to share, or if they'd rather just answer questions.
