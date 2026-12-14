# Fluency Agents and Skills

Everything you take home from the Dragonfly Thinking **AI Fluency** course: the agents and skills we built and used, setup guides for the external connections we covered, and the teaching itself, written up as a reference library you can read in any order. Open it in [Claude Code](https://claude.ai/download) or [OpenAI Codex](https://learn.chatgpt.com/docs/codex/cli) and you have a main agent equipped with reusable skills and optional separate workers — to use as-is, and to make your own.

A **skill supplies a method**: instructions, examples and resources loaded when needed. A **subagent supplies a separate worker** with its own context. Use skills for routine editing, planning and research; delegate when a fresh review, broad exploration or parallel work adds value. A subagent can use the same skills.

**Fresh from the course?** After installing, your agent starts you a **checklist**, `fluency-checklist.md`, in your folder — the things in here that actually pay off, and which you've done. Ask it to work through the next one with you. Then browse [`course-notes/`](course-notes/) — the reference library, including [`agents-md-snippets.md`](course-notes/agents-md-snippets.md): standing instructions you paste into your orientation file once so you stop asking for the same things by hand.

Try the [Briefing Adviser exercise](course-notes/subagents.md#try-it-the-briefing-adviser). Use a short proposal and its evidence to see the difference between running one skill yourself and handing the whole question to a separate worker that carries three.

## Install (let your agent do it)

No GitHub account needed — this page is public. First, open the folder you want to work in, in Claude Code or Codex. Any folder of your own will do, such as `AI-Workspace` in your Documents. Then copy this page's link, paste it in, and say:

> **"Read the AGENTS.md at this link and install the kit in this folder."**

Your agent does the rest: it downloads the kit, follows [`AGENTS.md`](AGENTS.md), and installs 21 skills and 4 optional workers (20 skills on Codex — Codex ships its own first-party skill-creator, so the kit doesn’t duplicate it) in the folder you have open. They're yours to read and edit: see [Where your skills and agents are](#where-your-skills-and-agents-are). When it's done, it'll tell you what to try first.

Already downloaded the kit (the green **Code → Download ZIP** button)? Same idea — tell your agent: *"I've downloaded the fluency kit to my Downloads folder — install it in this folder."* (Took the course earlier and still have last time's copy? Just paste the link above instead — your agent grabs the current version, since the kit keeps improving.)

### Where your skills and agents are

Everything goes in the folder you had open:

| | Claude Code | Codex |
|---|---|---|
| Skills | `.claude/skills/` | `.agents/skills/` |
| Agents (workers) | `.claude/agents/` | `.codex/agents/` |
| Your checklist | `fluency-checklist.md` | `fluency-checklist.md` |

- **To see them:** on a Mac, folders that start with a dot are hidden. Press **Cmd+Shift+.** (full stop) in Finder to show them. Windows File Explorer normally shows them. Or ask your agent: *"open the proofread skill for me."*
- **To change one:** edit its `SKILL.md`, or tell your agent what to change.
- **Working in another folder?** The kit works in the folder where you installed it. Open the other folder and install it there too. Each folder has its own copies, so a change in one doesn't affect the others.
- **Installed the kit before?** Earlier versions went into a hidden folder in your home folder, and Claude Code uses those copies of the skills first. Your agent will find them and ask before moving anything.

### Taking the AI Fluency · Agents course?

The lessons use the kit and a set of fictional practice files. Install the kit in your course folder first. Then, with that folder open in Claude Code, say:

> **"Read the AGENTS.md at this link and add the Agents course practice files to this folder."**

Your agent copies them from [`practice/agents-course/`](practice/agents-course/) into the folder you have open and leaves anything already there unchanged. [`READ-ME.md`](practice/agents-course/READ-ME.md) says which lesson uses which file.

### Installing again? Nothing of yours gets overwritten

If you've installed before, this is safe to run again — and that's deliberate, because the kit keeps improving and re-installing is how you get the improvements.

**Your agent is instructed never to replace any of these:**

- **Your `CLAUDE.md` / `AGENTS.md`** — the orientation file you built. Snippets from [`course-notes/agents-md-snippets.md`](course-notes/agents-md-snippets.md) are *offered* one at a time and added only if you say yes. Never pasted in wholesale, never rewritten.
- **Your checklist** (`fluency-checklist.md`) — your ticks and notes stay; only genuinely new items get added.
- **Any skill you've tailored** — it checks contents before copying and asks you about anything you've actually changed, offering to back yours up first.
- **Your Codex `config.toml`** — backed up, then merged. Never overwritten.
- **Everything else in your workspace** — your `context/`, your projects, your files. Untouched.

If you'd rather be certain, ask your agent to show you what it's about to change before it does anything.

<details>
<summary>Prefer to use the terminal?</summary>

From the downloaded repository, use Python 3.9 or later (3.11 or later if your folder already has a `.codex/config.toml`). Put in the full path to your own folder. Preview first, then apply:

```bash
python3 scripts/install-kit.py --runtime claude --folder "/full/path/to/your/folder"
python3 scripts/install-kit.py --runtime claude --folder "/full/path/to/your/folder" --apply
# For Codex, use --runtime codex instead.
```

The installer updates recognised stock copies, backs up replacements, and preserves customised or unknown versions. Review every `PRESERVED` item; a skipped customised skill may still contain the old delegation instructions. It archives recognised retired agent files and updates recognised Codex registry entries. It does not alter orientation files, checklists, network permissions or unrelated settings. See [AGENTS.md](AGENTS.md) for the manual fallback and runtime verification.

</details>

## The four optional workers

| Worker | Use when | Method supplied by |
|---|---|---|
| **critical-reviewer** | A substantial argument needs a fresh reasoning review | `critical-review` skill |
| **fact-checker** | A substantial or explicitly independent factual audit needs a separate context | `fact-check` skill |
| **vault-librarian** | Broad discovery across many files would crowd the main conversation | `find-notes` skill |
| **briefing-adviser** | You ask for the Briefing Adviser: one recommendation on a proposal and its evidence | `fact-check`, `critical-review` and `proofread` skills |

A separate worker can use a different model if configured. A fresh context can reduce carry-over from drafting, but does not guarantee unbiased or accurate findings. For an independent review, pass the draft, brief and evidence without the drafting conversation.

## The skills

| Skill | What it does | Execution |
|---|---|---|
| **setup-workspace** | Builds or fills gaps in the orientation file, context and projects | Main conversation; can use `new-project` |
| **new-project** | Shapes a project and creates its overview, plan and progress files | Main conversation; can use `project-plan` |
| **project-plan** | Milestones, tasks, dependencies, uncertainty and next action | Main conversation |
| **proofread** | Grammar, clarity, structure, tone and voice-preserving editing | Main conversation |
| **critical-review** | Challenges reasoning and checks relevant factual premises | Direct for routine discussion; fresh reviewers for substantial/independent review |
| **fact-check** | Checks specific claims against evidence | Direct for ordinary checks; optional audit worker |
| **find-notes** | Finds relevant files and earlier work | Direct lookup; optional broad-search worker |
| **web-research** | Retrieves web, academic and statistical evidence | Direct research; optional parallel strands |
| **research-brief** | Synthesises evidence into a cited briefing | Uses `web-research`; main agent owns synthesis |
| **handover** | Writes or picks up a short note so someone else, or a fresh conversation, can continue unfinished work | Main conversation |
| **premortem** | Examines how a plan could fail | Main conversation |
| **daily-brief** | Calendar, important inbox items and one research item | Uses `find-notes` and `web-research` as needed |
| **verify-work** | Checks delivery against the original requirements | Fresh reviewers; states when independent checking is unavailable |
| **visual-explainer** | Creates an HTML one-page explanation | Main conversation |
| **slides** | Builds an HTML slide deck | Main conversation |
| **canvas-design** | Creates poster-style visual layouts | Main conversation |
| **pdf-create** | Produces a PDF | Main conversation |
| **here-now** | Publishes a file or folder to a live URL | Main conversation |
| **convert-docs** | Converts documents into Markdown | Main conversation |
| **browser-agent** | Operates a browser through available browser tooling | A skill despite its name; no separate worker required |
| **skill-creator** | Packages a reusable workflow as a skill | Claude only; Codex supplies its own |

### Updating an earlier kit

Critical Friend is now called **Critical Reviewer** (`critical-reviewer`; `critical_reviewer` in Codex). Its method remains the `critical-review` skill. `verify-work` uses general reviewers; there is no separately bundled worker called “Verifier”.

Writing Editor's method now lives in `proofread`; Project Planner becomes `project-plan`; Web Searcher becomes `web-research`. Existing `critical-review`, `research-brief`, `new-project` and `verify-work` names still work. The installer preserves customisations and archives recognised stock versions of the three retired workers and the former Critical Friend name outside the discovery folders. If an older or customised worker is preserved, review it before disabling it; do not silently delete it.

This follows the distinction in Anthropic's [guidance on folding subagents into the main loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop) and [skills documentation](https://code.claude.com/docs/en/skills). Choose separate execution for a concrete benefit, then check its results.

## External connections (`mcp/`)

Agent-followable setup guides — point your agent at one and say *"follow this and set it up for me"*:

| Guide | What it unlocks | Key? |
|-------|-----------------|------|
| [`mcp/paper-search.md`](mcp/paper-search.md) | Academic literature — arXiv, PubMed, Semantic Scholar and ~20 more | None to start |
| [`mcp/data-commons.md`](mcp/data-commons.md) | Public statistics — World Bank, UN, US Census, ABS · 180+ datasets from 85+ sources | Free key |
| [`mcp/openrouter.md`](mcp/openrouter.md) | Live cited search, X/social search, image generation, PDF→Markdown conversion | One paid key (~$10 credit) |

Together these fill out the `web-research` skill's source routes — it routes queries to whichever source fits, and falls back to built-in web search when a lane isn't set up.

> **Before you install Paper Search**, read the warning at the top of its guide. The server
> it connects includes tools that download from Sci-Hub, reached **automatically** as a
> fallback rather than only when you ask. Whether that's fine or a problem depends entirely
> on whose machine you're on — the guide explains it and shows how to block those two tools
> if you'd rather they couldn't run. Your call, made with the facts.

## Plain-English guides (`guides/`)

Short how-tos for the questions that came up most in the course — written so you can read them *or* point your agent at them and say *"set this up for me"*:

| Guide | What it covers |
|-------|----------------|
| [`guides/file-conversion.md`](guides/file-conversion.md) | Converting PDFs, Word, PowerPoint, Excel and more to Markdown (and back) — free and local via anydoc, OCR for scans. The **`convert-docs`** skill does it all for you |
| [`guides/github-basics.md`](guides/github-basics.md) | What GitHub is, backup/sharing/version-history, agent-followable setup, second computers |
| [`guides/interface-and-settings.md`](guides/interface-and-settings.md) | Where the context meter is (Claude *and* Codex), permission modes, a sane always-allow list |
| [`guides/folder-guardrails.md`](guides/folder-guardrails.md) | Folder restrictions and their limits — includes **`guard-folders/`**, a supplemental path-checking hook |
| [`guides/on-the-go.md`](guides/on-the-go.md) | Talking to your agent from your phone (Claude Remote Control and Dispatch; Codex inside the ChatGPT app) |
| [`guides/vscode-setup.md`](guides/vscode-setup.md) | Setting up VS Code as your shared workspace, with the recommended extensions |
| [`guides/browser-agent.md`](guides/browser-agent.md) | Your agent driving a real browser — install, the separate-profile safety rule, form-filling |

## What's inside

| Location | Contents |
|---|---|
| `.claude/skills/` | 21 Claude skills and their supporting resources |
| `.claude/agents/` | 4 optional Claude workers |
| `.agents/skills/` | 20 Codex skills; no duplicate skill creator |
| `.codex/agents/` | 4 optional Codex workers |
| `.codex/config.toml` | Optional compatibility registry; no permission changes |
| `scripts/` | Safe installer and previous stock manifests |
| `tests/` | Installer and catalogue consistency tests (`python3 -m unittest discover -s tests`) |
| `fluency-checklist.md` | Progress template; installed live copies are preserved |
| `course-notes/` | 14 topic modules plus standing-instruction snippets |
| `practice/agents-course/` | Fictional practice files for the AI Fluency · Agents course |
| `guides/` and `mcp/` | Practical guides and external-connection setup |

## Claude Code vs. Codex

Both runtimes have skills and subagents, configured differently:

| | Claude Code | Codex |
|---|---|---|
| Skills | `.claude/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` (same format) |
| Subagents | `.claude/agents/<name>.md` (markdown) | `.codex/agents/<name>.toml`; compatibility registry if needed |
| Subagent routing | Description-based or explicit; optional workers have narrow triggers | Request explicitly or through applicable skill instructions; check client support |

See [`.codex/AGENTS.md`](.codex/AGENTS.md) for the full Codex mapping and setup notes.

## How to kick things off

Once the kit is installed (see [Install](#install-let-your-agent-do-it) above), here's how to use it:

- **First time?** Run **`setup-workspace`**. It'll interview you for ~5 minutes and create your personalised `CLAUDE.md` / `AGENTS.md` + `context/` + `projects/` *for you* — nothing to copy or save by hand. **Coming back after the course?** Run it again — it'll check what you've already got, fill in anything missing, and leave the rest alone. (If your workspace is already complete, it offers to add a project, refresh context, or add a guardrail instead.)
- **Starting something new — or not sure what to start?** Run **`new-project`**. It opens by asking what you'd like to work on, helps you find the project if you want ideas, then scaffolds it as a tracked project (`overview.md` / `plan.md` / `progress.md`) so a future session can pick up exactly where you left off.
- **Working on something concrete?** Invoke any skill on the real work — *"proofread this draft"*, *"build me slides on X"*, *"research-brief on Y"*, *"run a premortem on this plan"*, *"publish this with here-now"*.
- **Anything on your computer agents should never touch?** Client files, HR records, personal folders — say *"read `guides/guard-folders/README.md` in the fluency kit and set up the folder guard for me"* to set up and test access restrictions. The included hook catches plainly written paths; it is not a security boundary. Use enforced runtime controls or OS separation for sensitive material.
- **Not sure what to do with any of this?** Paste this into your agent:

> *Read the course notes in `~/fluency-agents-and-skills/course-notes/`, then look at what's actually set up on my computer. What am I not using yet? Suggest three things worth putting into action this week — and walk me through the first one.*

## Make it yours

This is a starter, not a product. The whole point of the course was that you can shape these tools — so shape them:

- **Improve a skill** after it stumbles: *"that wasn't quite right — update the proofread skill so it keeps my heading style next time."*
- **Add a skill** when you notice a repeated task: *"I keep doing X by hand — turn it into a skill."* (Better still, add a line to your `CLAUDE.md` / `AGENTS.md` asking your agent to *suggest* these moments — see [`course-notes/self-improvement-and-memory.md`](course-notes/self-improvement-and-memory.md).)
- **Trim and tailor**: delete skills you never use, adjust defaults, add examples of your own documents to a skill's folder so outputs come out in your style.

Your agent can do all of this for you — just ask.

---

Part of the **AI Fluency** course by [Dragonfly Thinking](https://github.com/dragonfly-thinking). A starter scaffold, meant to be taken apart and made yours.
