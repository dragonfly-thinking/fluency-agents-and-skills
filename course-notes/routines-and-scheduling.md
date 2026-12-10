# Routines & Scheduling

**Read this when** your user asks about scheduling, automation, background work, "can it run this every morning", a daily brief or digest, why a routine didn't run, or what the difference between local and cloud is. Also read it when they've just built a skill — that's the moment to offer scheduling it.

*This is where they stop pressing go. Two settings decide whether it works, and both fail silently if wrong.*

---

## What it is

A **scheduled task** (also called a routine in some interfaces) is a saved prompt that runs on a schedule. It can only use the skills, files, tools and permissions available in the environment where that run starts; check those explicitly.

The framing worth giving: up to now, nothing happens unless they type something. After this, something other than them presses go.

## Start with a skill they already built

**The best first routine is not a new idea.** It's something they already made and already trust, put on a schedule.

If they've built a [skill](skills.md) for a job they do regularly, schedule that. It proves the skill was real, the routine has a job worth doing, and you're debugging one new thing instead of two. The kit's `proofread` and `daily-brief` skills are useful starting points. Use the active runtime's invocation method (see [Skills](skills.md)).

**Offer this the moment they finish building a skill** — the connection is obvious to you and invisible to them.

Other things that work: a **morning brief**, a **news or regulator digest** rendered as a clean HTML page, an **important-email flag**, an overnight **batch conversion** of an inbox folder, and a weekly **"tidy and document my workspace"** pass.

## ⚠️ Don't let them hand-write the instruction

The method that makes the difference, and it takes thirty seconds.

**Start in a normal chat first.** *"I want a routine that does X — what would a good instruction for it look like?"* Iterate there, in the interface they already know. **Then copy the result into the routine.**

Why: setting up a routine means an unfamiliar screen with fields they've never seen. This converts an unfamiliar-interface problem into a familiar chat problem — and produces a far better instruction than anyone writes cold into a small text box.

**Do the drafting for them.** Don't describe the method; run it.

## Test permissions before leaving it unattended

Run the task once while present. Check its output and approve only the recurring actions it actually needs. A local run can stall at a permission prompt; open its session to inspect the cause. An unattended environment may instead deny an action. Auto mode is not a guarantee that every action will proceed.

Check the task's own permission settings, allowed tools and account policy. Avoid granting broad access merely to make a routine finish. The [Claude Desktop scheduling guide](https://code.claude.com/docs/en/desktop-scheduled-tasks) describes testing with **Run now**; cloud tasks also have permission rules and can pause.

Then match the model and frequency to the work, and inspect usage after the first run.

## Local, cloud and session scheduling

The table describes Claude Code's main options. Other products may offer different cloud tasks; check their available files and tools instead of assuming the same setup.

|  | **Desktop scheduled task** | **Claude Code cloud task** | **Claude `/loop`** |
|---|---|---|---|
| Needs GitHub | **No** | **Yes** | No |
| Sees their local files | **Yes** | No — a fresh copy from their repo | Yes |
| Runs while the session is closed | Yes | Yes | No |
| Needs their machine on | Yes (awake, app open) | No | Yes |

**Default to a desktop scheduled task.** No GitHub, no repository, and it works on their **real files** — which is the whole premise of working this way. In Claude Desktop, use **Scheduled** (or **Routines** in older interfaces) and select **Only on this computer** or **Local**. In Codex, select a supported local scheduling option and check its project folder. Or just set it up when asked: *"set up a daily review that runs every morning at 9am."*

**Cloud routines are the "when my laptop is shut" option**, and the trade is real: a **GitHub repo** ([`../guides/github-basics.md`](../guides/github-basics.md)), a fresh copy pulled from it rather than their machine, and their files therefore travelling to a third party. A local run avoids copying the repository into a cloud execution environment, but content read by a cloud-backed model still goes to its provider. Check both data flows before using sensitive material.

> ⚠️ **The failure signature to recognise, because it looks like their mistake and isn't:** they pick cloud, and it asks them to select a repository. If they don't have one, that screen is alarming. **They're in the wrong option, not doing it wrong.** The repository requirement belongs to this Claude Code cloud route; local tasks and other chat scheduling features differ. Back them out and choose local.

**Claude `/loop` runs within an active session.** Current clients can restore some jobs when resuming, but it does not run while the session is closed. Use a scheduled task for unattended recurring work.

## Connections carry over — sometimes

A routine can use the email, calendar and other [connections](connections-apis-and-mcp.md) set up in the desktop app, so a scheduled agent really can read an inbox and flag what matters. But a **cloud** routine may not see connections wired up only locally. **If a routine can't reach a tool, check where it's running before assuming the connection is broken.**

## Cost

- Entry-level plans are a taste; heavy use hits their limits, because doing something *well* takes more loops than expected.
- **Cost depends on the prompt, tools, model and frequency.** Measure a representative run before multiplying it across a daily or hourly schedule.
- The reframe if they baulk at a higher tier: not an app subscription, but **what they'd pay a person to do the work**. They're paying for compute, not access to software.

## Other things to get right

- **Check the output folder.** A routine sometimes finishes without announcing it.
- **Give it somewhere to write.** A routine producing something they never find is the same as one that didn't run. Set the folder and the filename convention when you build it.
- **Build verification in** for anything they'll act on without reading closely — see [Judgement & What Goes Wrong](judgement-and-what-goes-wrong.md).
- **If they ask which tool:** Codex is currently the simpler of the two for setting a routine up. A preference, not a verdict.
- **From a phone**, triggering a routine already built is one of the things that genuinely works well: [`../guides/on-the-go.md`](../guides/on-the-go.md).

## Do this

- **When they finish building a skill, offer to schedule it.** That's the moment, and they won't connect the two themselves.
- **Draft the instruction in the chat with them first**, then move it into the routine. Never send them to a blank routine field.
- **Test a run and its permission settings before leaving it unattended.**
- **Steer them to local** unless they specifically need it running with the laptop shut.
- **When a routine "doesn't work", check in this order:** permission mode, then whether it ran at all, then the output folder, then whether a connection is missing because it's running in the cloud.
- **Show the usage from a trial run** if they are hesitating on cost; do not promise that all routines are cheap.

Current scheduling references: [Claude local tasks](https://code.claude.com/docs/en/desktop-scheduled-tasks) · [Claude cloud tasks](https://code.claude.com/docs/en/routines). Interface labels vary by version.
