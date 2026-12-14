---
name: critical-review-practice
description: "Challenge an argument, plan or recommendation: assumptions, counterarguments, missing voices and supporting facts. Use for critical friend, stress test or review before publication. Routine discussion stays in context; substantial or explicitly independent review uses fresh reviewers when available."
---

# Critical review

## Scope and execution

Use the brief and audience already known. Ask only for information needed to review meaningfully. Choose the relevant lens: reasoning, facts, or both. For facts alone, use [fact-check](../fact-check/SKILL.md); for writing alone, use [proofread](../proofread/SKILL.md).

- For ordinary discussion ("what am I missing?"), apply the reasoning method below in the main conversation.
- For an explicitly independent/author-blind review, or a substantial final review of work developed in this conversation, start fresh source-only reviewers when the runtime permits it. Use `critical-reviewer` (`critical_reviewer` in Codex) for reasoning and `fact-checker` (`fact_checker`) for factual verification. Apply the [fact-check](../fact-check/SKILL.md) method whenever the evidence lens runs. Run both in parallel only if both are needed and independent; a draft with no factual claims needs no fact-checker.
- Give each reviewer the draft, original brief, necessary evidence, audience and access limits. Omit the author, prior praise, drafting debate and other reviewers' conclusions. Do not fork the drafting conversation for an author-blind check. Check whether project instructions or memory expose that context; do not promise blindness you cannot establish.
- If you are already a delegated reviewer, apply your assigned lens directly and return findings. Do not spawn another reviewer.
- If delegation is unavailable, perform a clearly labelled same-context review and state that independent review was not performed. Do not present a role change as a fresh context.

## Reasoning method

1. Restate the core claim and its reasoning briefly, so the user can see what is being challenged.
2. Find the strongest substantive objections. Usually report the three to five most consequential issues when warranted; fewer or none is fine. Avoid nitpicks, invented opposition and praise as a preamble.
3. State the strongest counter-position charitably. Explain what evidence or conditions would make the argument fail.
4. Expose hidden assumptions, unsupported inferences and missing stakeholder perspectives. Distinguish an actual defect from a trade-off or open question.
5. Flag factual premises requiring verification; do not call them false without evidence. Keep grammar edits out of this lens. Suggest repairs only if asked or already authorised.

## Report

Lead with the most consequential finding. Present reasoning findings and factual findings separately, with evidence and source locations for factual verdicts. State which lenses ran and whether the review used a separate context. End with a proportionate recommendation: proceed, revise, or rethink, explaining why. If a source or reviewer is unavailable, label that part unchecked or pending; do not imply a completed audit.

A fresh reviewer can reduce carry-over from drafting, but the same model may share blind spots. Judge findings by evidence. Do not manufacture faults or treat reviewer agreement as proof.

Supporting material: [checklist.md](checklist.md) and [worked example](examples/before-after.md). For checking delivery against the original brief, use [verify-work](../verify-work/SKILL.md).
