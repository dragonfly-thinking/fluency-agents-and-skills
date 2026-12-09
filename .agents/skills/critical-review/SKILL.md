---
name: critical-review
description: >-
  Stress-tests a draft argument or position by spawning two subagents in parallel
  — one that challenges the thinking (the critical-friend brief) and one that
  verifies statistical and factual claims via web search against authoritative
  sources (the fact-checker brief). Use when the user is about to commit to an
  argument, publish a policy memo, send a briefing note, or otherwise wants their
  reasoning and evidence pressure-tested before it goes out. Returns a synthesised
  review — pushbacks, counter-position, what would have to be true to be wrong, and
  per-claim fact-check verdicts.
version: 1.1.0
metadata:
  short-description: Pressure-test an argument and fact-check its claims
---

# Critical Review

A heavy review pass. Use this at milestones — before sending the briefing, before publishing the argument, before committing to a position.

This skill **spawns two subagents in parallel** because the two jobs are independent:

- **critical-friend** challenges the argument (reasoning, assumptions, missing voices)
- **fact-checker** verifies the claims (statistics, facts, named figures)

Parallel execution can reduce waiting when both jobs are independent. Each reviewer also uses tokens and tools; for a small draft, request only the lens that adds value.

## How to invoke

For an author-blind review, use fresh source-only reviewers, not conversation forks. Pass the draft, source files, criteria and relevant access limits; omit the author and earlier praise. Project instructions or memory can still load, so check what the reviewer received.

```
Step 1 — Confirm scope with the user (one question if needed):
  "What's the audience and stakes for this draft? An internal note, something you're publishing, or a high-stakes email?"

Step 2 — Use the runtime's delegation tool to start both named agents in parallel:

  Subagent A — named agent: "critical_friend"
    Input prompt: the full draft + audience/stakes
    Returns: pushbacks, steel-manned counter-position, hidden assumptions, missing voices

  Subagent B — named agent: "fact_checker"
    Input prompt: the full draft
    Returns: per-claim verdicts (verified / incorrect / unverifiable)

Step 3 — Synthesise the two outputs (see Output section below).
```

Both roles are registered in `.codex/config.toml` (`[agents.critical_friend]` and `[agents.fact_checker]`), with their personas in `.codex/agents/critical-friend.toml` and `.codex/agents/fact-checker.toml`. Use their names, and supply the task-specific source-only brief above.

Run independent lenses in parallel when available. Pass each subagent only the draft (plus audience/stakes for the critical-friend) — don't leak one lens's conclusions into the other.

If delegation is unavailable, offer a clearly labelled same-context review using the persona files in `.codex/agents/`. Keep the lenses separate, and do not describe this fallback as independent or author-blind.

## Output

Present the two subagent outputs side-by-side under clear headings. Do **not** collapse them — the user needs to see which findings came from which lens.

```
# Critical Review

## What the Critical Friend found
[critical-friend's full output]

## What the Fact-checker found
[fact-checker's full output]

## Summary
- Strongest pushback: [one line]
- Most significant factual issue: [one line]
- Recommendation: [proceed / revise / rethink]
```

The summary at the bottom is short — two lines and a recommendation. Don't bury the headline.

## Gotchas

- **Zero factual claims → fact-checker returns nothing.** That's fine — note it in the summary and don't treat the empty section as a failure or block on it.
- **fact-checker does live web search; it can be slow or rate-limited.** If it stalls, deliver critical-friend's findings and mark the fact-check as pending rather than holding the whole review.
- **Keep the two lenses separate.** Pass each subagent only the draft (plus audience/stakes for critical-friend) — don't leak one lens's conclusions into the other, or you lose the independent read.

## What this skill is for

- Pre-send check on policy memos, briefing notes, formal arguments
- Stress-testing recommendations before they're committed
- Catching wrong statistics and weak reasoning in the same pass
- Any "before this goes out" moment

## What this skill is NOT for

- **Light grammar/clarity pass** → use the `proofread` skill instead (much faster)
- **Doing the rewrite for the user** → this skill identifies issues; the user (or a follow-up `proofread` call) handles the fix
- **Pure fact-checking with no argument review** → use only the fact-checker brief

## Sequencing with proofread

The natural workflow is:

1. Draft something
2. Run `proofread` (light, fast)
3. Apply the cleaned version
4. Run `critical-review` (heavy, slower)
5. Decide what to do with the pushbacks and fact-check findings

Running `critical-review` before `proofread` works too — but the writing should be coherent enough that the critical-friend isn't tripping on grammar.

## The two agent roles

Registered in **`.codex/config.toml`**, with personas in **`.codex/agents/`** — that's what Codex loads:

- `[agents.critical_friend]` → `agents/critical-friend.toml` — challenges the argument
- `[agents.fact_checker]` → `agents/fact-checker.toml` — verifies claims via web search

The `references/*.md` files are human-readable copies for browsing; the `.codex/agents/*.toml` files are the source of truth.

## Reference

- [references/critical-friend.md](references/critical-friend.md) — readable copy of the critical-friend persona
- [references/fact-checker.md](references/fact-checker.md) — readable copy of the fact-checker persona
- [checklist.md](checklist.md) — the lenses the two subagents apply
- [examples/before-after.md](examples/before-after.md) — a worked example
