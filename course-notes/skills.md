# Skills

**Read this when** your user asks what a skill is, wants to package something they do repeatedly, asks how to make you better at their specific work, wants to encode a methodology or framework, asks why typing `/` shows nothing, or has just explained the same preference to you twice.

*Skills are how your user's expertise gets into you permanently rather than per-conversation. The trigger to watch for is repetition — theirs, not yours.*

---

## What they are

A **folder you read on demand**. Inside, a `SKILL.md` says what the job is, when to use it, and how they want it done. That's the whole requirement. Everything else — checklists, examples, reference files, scripts — is optional and loaded only when the instructions call for it.

The distinction to give a user: **a skill supplies a *method*; a subagent supplies a *separate worker*** — "proofread this", "build me a deck", "run a premortem".

Try the [Briefing Adviser exercise](subagents.md#try-it-the-briefing-adviser). Run one skill yourself, then watch a separate worker combine three: one for the figures, one for the reasoning and one for the wording.

## How you find them — worth explaining once

This explains why unused skill bodies do not all occupy the conversation. Metadata still has a cost.

**You pre-load only each skill's name and description** — a line or two each. When one looks relevant, *then* you load the full `SKILL.md` and whatever it points at.

True on both runtimes. OpenAI's documentation: *"ChatGPT and Codex start with each skill's name and description, then load the full SKILL.md instructions when they decide to use that skill."*

Two consequences worth passing on:

- **The description is the most important line in the file** — it's the entire basis on which a skill gets chosen. Write it as *when to use this*, not *what this is*. Fix theirs if it's the latter.
- **A big library is cheap.** Unused skills contribute their descriptions rather than their full documents. Keep those descriptions short, distinct and accurate; a sprawling library can still make selection harder.

Same mechanic drives [subagent](subagents.md) selection on Claude. Where a skill has to *sit* — and the trap that catches everyone — is [Where Things Live](where-things-live.md).

## What's in a `SKILL.md`

- **Front matter** with a `name` and a `description`.
- **The instructions** — the job, the steps, the standards, the shape of the output.
- **Optionally, anything else in the folder** — a checklist, worked examples, a style reference, a script.

**Point a skill at their files.** This is the move that turns a generic skill into theirs: put their actual materials in the folder, or point at paths in their workspace. **Two or three examples of what they typically produce beat any amount of description** — offer to go and find some.

## Composition

Skills can run directly, call other skills or organise separate workers. Subagents can use skills too.

Run **`proofread`** and show its instructions: the main agent applies the editing method while retaining the user's voice and earlier corrections. Then show **`verify-work`**: a skill that organises fresh reviewers when checking a finished deliverable against its brief. The need for a separate context is the reason to delegate.

Compare a task with and without its skill to see whether the method improves the result. Do not turn every specialist capability into a permanent agent.

## Calling one

- **Claude Code:** type `/` and choose a skill, for example `/visual-explainer make it pirate-themed`.
- **Codex CLI or IDE:** use `/skills` or `$visual-explainer`. **ChatGPT:** select the installed skill with `@`.
- **Any runtime:** mention the skill by name in ordinary language, or describe the job and let the agent choose. Watching you pick the right skill unprompted is the moment it clicks for most people, so let it happen rather than instructing them to name things.
- **Skill missing?** Check the right selector and installation scope, then reload or restart if necessary. See [Where Things Live](where-things-live.md) and the [official Codex/ChatGPT invocation guide](https://learn.chatgpt.com/docs/build-skills).

## Making one

**The trigger is the second time.** When a user explains the same preference twice, or repeats a procedure, that's the signal — and they will not notice it. You should:

> *"That's the second time you've walked me through how you like these done. Shall I package it as a skill so I just do it that way?"*

Then write it. **`skill-creator`** gives a more guided build — it interviews them, scaffolds the folder, validates the result. Claude Code users get it from this kit; Codex ships its own.

⚠️ **Never hand them a template to fill in.** Write the file and show the result. Offer this standing line:

```markdown
## Write it for me
- When I ask for a skill, a subagent, a settings file or a config change, write the file
  yourself and show me the result. Don't hand me a template to fill in or a block to paste.
```

**Good candidates, in order of payoff:** a formatting skill fed two or three real examples; a skill that knows their brand colours, logo and house style; anything they've now explained twice.

## ⚠️ One skill covering many frameworks — not one per framework

The design mistake that catches users with real methodology to encode, and it's worth intervening on **before** they build ten skills.

If their organisation has ten analytical frameworks, the instinct is ten skills. **Build one skill covering all of them, with a process for selecting which apply.** The selection logic is the valuable part — it's the judgement an experienced practitioner applies before starting, and per-framework skills throw it away. Ten similar descriptions also means you have to pick correctly from ten near-identical lines, which is exactly when selection goes wrong.

The related complaint: **over-delivery.** They ask for "a review of this document" and get far more than the task warranted, even with a house style defined. Three fixes, and they stack:

- **Set the shape up front** — work stage by stage, cap the length, produce a plan first.
- **Keep a running list of the jargon you over-reach for**, fed back as a reference file so you can self-correct. Offer to start this list; it's unusually effective.
- **Put the selection process in the skill**, so "which framework applies here" is an explicit decision rather than a silent guess.

## Give a skill a memory

Add a **`gotchas.md`** inside the skill's folder — where you jot notes as you run, so the next run avoids what tripped up the last. Small, compounds fast. More in [Self-Improvement & Memory](self-improvement-and-memory.md).

## What's installed

Twenty-one skills (twenty on Codex, which brings its own `skill-creator`). Slash-command examples here use Claude Code syntax; use the equivalent selector above in other runtimes. Full table in the [repo README](../README.md). The ones to reach for:

| Skill | What it does |
|---|---|
| **setup-workspace** | Interviews them and builds the orientation file, `context/` and `projects/` |
| **new-project** | Interviews them, then scaffolds a tracked project — overview, plan, progress log |
| **proofread** | Clarity / grammar / structure / tone, directly in the main conversation |
| **critical-review** | Challenges an argument; uses fresh reviewers when separation adds value |
| **project-plan** | Milestones, dependencies, uncertainties and next action |
| **web-research** | Retrieves and reads relevant web, academic and statistical evidence |
| **fact-check** | Checks claims directly, with an optional separate audit worker |
| **find-notes** | Direct file lookup, with an optional broad-search worker |
| **verify-work** | Checks finished work against what was asked, using fresh adversarial subagents |
| **convert-docs** | Word / PowerPoint / Excel / PDF / EPUB → clean markdown, locally |
| **visual-explainer** | Turns content into a shareable HTML one-pager |
| **here-now** | Publishes a file or folder to a live URL |
| **daily-brief** | A morning brief from their notes and the web |
| **handover** | A short note so someone else, or a fresh conversation, can pick up unfinished work |
| **premortem** | Surfaces how a plan could fail before they commit |
| **research-brief** · **slides** · **canvas-design** · **pdf-create** · **browser-agent** · **skill-creator** | See the README |

**These are a starting point, not a product.** When one gets something wrong, say so and offer to fix it — *"shall I update the proofread skill so it keeps your heading style next time?"* Trim what they never use. Add their examples to a skill's folder.

## Do this

- **Listen for the second repetition** and offer to package it. This is the main job here — users rarely propose it themselves.
- **Run `/proofread` on their own writing, open the `SKILL.md` on screen, then run it again without the skill.** Use `verify-work` separately to demonstrate a skill organising fresh reviewers.
- **Check the selector and placement first** when a skill is missing.
- **Intervene on one-skill-per-framework** before they build the second one.
- **Offer to find and add their real examples** to any skill that produces documents.
- **After a skill stumbles, offer to update it** rather than just apologising and redoing the output.
