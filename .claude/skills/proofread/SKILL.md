---
name: proofread
description: "Edit or proofread emails, briefs, abstracts and drafts for grammar, clarity, structure and tone while preserving the writer's voice. Use for polish, tidy up or edit requests; work in the main conversation by default."
---

# Proofread and edit

Use the draft, audience, document type and preferences already supplied. Ask only if a missing detail would materially change the edit. Apply the method here in the main conversation; no writing-editor subagent is required.

## Editing method

1. Match the requested depth. For proofreading, fix mechanics and obvious clarity problems; do not rearrange the argument. For a substantive edit, also improve paragraph order, transitions, concision and tone. Rewrite from scratch only if requested.
2. Preserve the writer's voice, meaning, distinctive phrases and stated constraints. Retain British or American English as supplied; default to British English if unspecified. Keep natural contractions. Remove empty jargon and AI stock phrases rather than adding them.
3. Check grammar, punctuation, agreement and tense; then unclear subjects, vague references, repetition and buried points. Use [checklist.md](checklist.md) for the full pass.
4. Flag a doubtful factual claim for [fact-check](../fact-check/SKILL.md); do not silently change facts or claim they were verified. Use [critical-review](../critical-review/SKILL.md) if asked to challenge the reasoning.
5. Return the cleaned draft and a short account of material changes. For a detailed review, include quote → proposed change → reason. Follow a request for only the corrected text. Make structural moves visible; do not invent edits to fill categories.

## Optional delegation

Use a separate worker only for an explicitly requested fresh editorial review or a large batch of independent documents. Give it this skill, the draft, audience and relevant voice examples. Keep interactive revision in the main conversation. Check delegated edits against the user's constraints before presenting them; avoid a second gratuitous rewrite.
