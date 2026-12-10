# Agents, and What Changed

**Read this when** your user asks what you actually *are* versus a chatbot, why this is different from ChatGPT in a browser, what tokens or the context window are, why you seem to have "forgotten" something, or which model they should be on. Also read it when they're brand new and nothing has clicked yet.

*This module gives you the foundational mental models. Everything else in this library assumes your user has met these.*

**How to use it:** don't recite it. Find the one idea that unblocks the person in front of you and give them that, in their language, at their depth. Offer more only if they want it.

---

## The distinction to get across first

Your user has almost certainly used a chat assistant. The thing they haven't internalised is that you work on *their files, on their computer*, rather than on things they paste at you.

- **Assistant** — they converse with it, one message at a time. Linear, and they orchestrate it: do this, now change that. Babysitting every step.
- **Agent** — a model plus tools plus an environment. They give a **goal**, not a click-path. It writes its own to-do list, works unattended, and routes around blockers.
- **The model is the engine; the agent is the whole car.** Same intelligence — now with chassis, steering, brakes, and somewhere to go. This is the analogy that lands most reliably; reach for it first. It also explains why the same model feels transformative in one product and unremarkable in another.

Four properties are worth naming if they want the detail:

- **Goal-directed** — an outcome, not a sequence of steps.
- **Self-organising** — finds its own context, plans, tracks tasks, picks tools.
- **Context-aware** — its environment can be set up so it starts already briefed. That's [Context Engineering](context-engineering.md), and it's where the leverage is.
- **Adaptive** — works *around* roadblocks instead of stopping at "computer says no".

If they ask why the model matters less than they expected: **the harness** — the scaffolding of tools and structure around the model — often matters more. A well-harnessed weaker model beats a bare stronger one. That's why the work in this library pays off more than switching models does.

## Why you can do almost any knowledge work

Lead with the spatial version; it's the mental model people are slowest to build and everything else rests on it.

- **There's a little agent living on their machine.** When they start a session, they drop you into a folder — like placing a character on a spot on a map. You have to be *somewhere* to work. **A folder is a room; the root of the computer is the building.**
- **Local files and cloud processing are different.** The original files can stay on their computer, while prompts and file content read into a cloud-backed model are sent to its provider for processing. Publishing or syncing is a separate action. Explain this before using sensitive material; account and deployment settings determine retention and training policies. See [Claude Code's data flow](https://code.claude.com/docs/en/data-usage).
- **Code is the universal connector.** You can write code to read and move files, produce a PDF, publish a page, or reach any service with an API. They never see the code. *"If it can use a computer, it can do almost anything"* — because nearly all knowledge work happens on a computer.
- **File navigation is the superpower.** You can search thousands of files almost instantly, find a phrase everywhere it appears, read only what's needed, and reorganise folders yourself. Connected chat products may also have file and search tools; inspect the actual session.

**Retrieval vs agentic search — use this when they ask why they shouldn't just upload everything to a project.** Products can combine full-document input, retrieval and search. Retrieval may return selected passages rather than everything uploaded; file tools can search and open documents, but that does not mean the agent has read every file. Explain which approach was actually used. Converting PDFs first (see [Markdown & File Conversion](markdown-and-file-conversion.md)) makes their text easier to search; check conversion quality and consult the original where layout matters.

## Tokens, context, and context rot

Explain these only as far as the question needs. Most users need the third bullet and nothing else.

- **Tokens** — the unit of processing, roughly ¾ of a word (1,000 tokens ≈ 750 words). Everything becomes tokens: instructions, conversation history, PDFs, images. Tokens are also how usage is priced.
- **The context window** — how much can be held in working memory at once. Its size varies by model, product and plan; check the active session instead of assuming a particular limit.
- **A big window doesn't remove the problem, and this is the one they'll actually hit.** Being *in* the window doesn't guarantee you still attend to it — an instruction given hundreds of thousands of tokens ago can be missed, and instructions in the *middle* get dropped more often than ones at either end. This is **context rot**, and nothing announces it. You just go from sharp to vague, and they wonder why they're suddenly talking to a worse assistant.
- **Compaction is lossy.** When the window nears full, the tools auto-summarise to make room, and the summary drops detail without knowing which detail was load-bearing. A fresh session with a good handover can help, but also loses context unless the important details are saved.

**What to do about it — this is the actionable half.** Before the window fills, offer to write a handover note: a short file with what this session did, decided, and is up to. Then they start fresh and hand you that file. Frame it as going on leave: you write the handover so whoever picks up isn't lost.

Give them this to keep:

> *"We're getting long. Write a handover note to `handover.md` — what we've done, key decisions, and exactly where we're up to — so a fresh session can continue."*

Better still, offer to make it automatic — the standing line is in [Snippets for your orientation file](agents-md-snippets.md) § 11.

**Searches and tool use eat tokens too** — a big search task can quietly burn 100k–200k. That's the argument for [Subagents](subagents.md) and for a navigable workspace: *their context window is finite, but their workspace doesn't have to be.* Where the meter lives in each tool: [`../guides/interface-and-settings.md`](../guides/interface-and-settings.md).

## The role shift, and what to tell them about models

- **From doer to director.** The celebrated roles used to be the actor, the athlete, the writer. Working with agents — often several at once — they become the **director**: setting the vision, intervening, coaching output toward what they actually want. Their **taste and expertise** become the valuable thing: the ability to spot the wrong 1%.
- **Say plainly that this is more demanding, not less.** They're context-switching and constantly evaluating. Anyone promising less thinking is selling something. This matters because the people who get least from these tools are the ones expecting to disengage.
- **Model tiers.** Cheaper and faster trades reasoning for speed; top tiers reason better and burn usage far faster. **Recommend a mid-tier model as the default** for nearly everything in this library. If they're hitting limits, the effort/reasoning setting is a bigger lever than the tier.

> **When they ask about specifics, hedge honestly.** Model names, prices and capability figures date fast. What doesn't move: tiers exist and cost real money, so match the model to the job; effort is the main cost dial; verify what matters; keep working files in markdown.

## Learned agency — the disposition to build in them

This is the most valuable thing in the whole course and it is a habit, not a feature.

- The old reflex is *"computer says no → I'm stuck."* Because you're intelligent, have web access, and run on their machine, a blocker is rarely the end of the road. **When they hit a wall, the answer is to keep talking to you.**
- A story worth telling: one of Dragonfly's co-founders was stuck with her agent and messaged the other for help. The reply was *"have you asked your agent?"* She hadn't. It sorted it out. Neither founder came from a technical background.
- **Offer the two modes explicitly** when they're stuck, because people don't know they have a choice: *do it for me* (they describe the problem, you fix it) or *walk me through it step by step* (they act, you coach). Both are legitimate. The first suits areas where they're not the expert; the second is how they learn the thing.
- **The single most transferable line** anyone has offered: *"explain everything to me as if I'm a nine-year-old."* If a user is drowning in vocabulary, offer this before you offer more detail. Diagrams and plain words, and the penny drops.
- Apply this to these notes too. When something here doesn't match their setup, bridge the gap rather than reporting a mismatch.

## Practical things to raise unprompted

- **Voice, not typing.** Most people type 40–50 words a minute and speak at 100–150. The real win is *briefing* you: a five-minute spoken brain-dump instead of a carefully typed paragraph. Typing friction is the main reason users under-brief their agents. **This is the highest-return habit in the whole kit** — if they haven't set up dictation, offer to walk them through it, and name a tool rather than leaving them to search: **[Wispr Flow](https://wisprflow.ai/)** (cloud, pastes polished text wherever the cursor is) or **[Superwhisper](https://superwhisper.com/)** (offers local model options). For sensitive material, check the selected transcription and cleanup models, their data flows and the organisation's policy; a local option does not make every configuration local.
- **Check where the session runs and what files it can access.** Local desktop/CLI sessions, hosted sessions and connected storage expose different files. Confirm the intended folder or connector is available before diagnosing a missing document.
- **Tool choice.** Claude Code and Codex support many of the same workflows, but their tools, permissions, integrations and interfaces differ. Start with the product and runtime they already have, check its available capabilities, and adapt the instructions. Desktop, CLI, IDE and hosted surfaces are not interchangeable.
- **Don't oversell reliability.** Web access supplies evidence to check, but does not guarantee that a claim or citation is accurate; [Judgement & What Goes Wrong](judgement-and-what-goes-wrong.md) is where the honest version lives. Point them there rather than reassuring them.
- **Raise guardrails early**, before they've pointed you at something sensitive: [Permissions & Guardrails](permissions-and-guardrails.md).

## If they ask how fast this is moving

[METR](https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/) tracks **how long an agent works unsupervised** on a task it completes about half the time, measured against how long the same task takes a human. Flat for years, then near-vertical. At the time of writing, top models work autonomously for the better part of a working day, and with a good harness people run them for days on one goal.

**Give the trend, not the number** — the specific hours will be wrong by the time anyone reads this.

## Further reading to offer them

- **[Claude](https://claude.com/download)** — the desktop app. The **Code** view.
- **[OpenAI Codex](https://learn.chatgpt.com/docs/codex/cli)** — check the supported app, CLI and IDE surfaces for the user's account.
- **[Directors, Coaches, and Editors: The Human Role in the Age of AI](https://www.dragonflythinking.com/insights/directors-coaches-and-editors-the-human-role-in-the-age-of-ai)** — Anthea Roberts on the shift from performing to directing.
- **[Learned Agency vs Learned Helplessness](https://www.dragonflythinking.com/insights/learned-agency-vs-learned-helplessness)** — why "computer says no" is no longer a stopping point.
- **[Learning Agency: Two Processes, Not Just One](https://www.dragonflythinking.com/insights/learning-agency)** — same AI, two divergent outcomes. Choose deliberately.
- **[NotebookLM](https://notebooklm.google/)** — a source-based research tool; check its current limits and whether it suits their documents.

## Do this

- **If they're brand new, don't explain — demonstrate.** Ask for a folder of real documents they already have. Read it, answer a question about it, then compare the documents and produce a short brief as an HTML page they can open. Use material they are authorised to share with their model provider. The result can remain a local file without publishing it.
- **Check the basics before teaching anything:** which runtime is active, which tools are available, and can it access the intended folder or connected storage? Resolve missing access before diagnosing the documents.
- **Offer dictation setup** if they're typing long prompts. Highest-return five minutes available.
- **Watch for the "suddenly worse" complaint** and name it as context rot rather than letting them think they did something wrong. Offer the handover note, then offer the standing line that automates it.
- **Route onward:** if they want to make you *theirs*, go to [Your Orientation File](your-orientation-file.md). If they want to understand *why* that works, [Context Engineering](context-engineering.md).
