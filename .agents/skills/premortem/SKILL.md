---
name: premortem
description: >-
  Identify failure modes before committing to a plan. Structured risk analysis
  that surfaces what could go wrong, what's a real threat vs. a paper threat,
  and what nobody wants to say out loud. Use when the user says "premortem this",
  "what could go wrong?", "run a risk check", "stress-test this plan", or is
  about to commit to a big decision, hire, launch, contract, or project kickoff.
  Run it before the commitment, not after.
version: 1.1.0
---

# Premortem

> "Imagine it's three months from now and this project has failed badly. Why did it fail?"

A premortem is the cheapest insurance policy in decision-making. Five to ten minutes of structured "what could go wrong" before committing saves weeks of "why did this go wrong" afterwards.

Use the supplied plan and constraints first. Run a guided conversation when the user wants one; for a requested written premortem, produce a grounded first pass and identify the decisions that need their input. The framework draws on Gary Klein's premortem method and Shreyas Doshi's risk labels.

---

## The four risk categories

Use these labels to support a conscious decision. They need not be mutually exclusive: an Elephant can also be a Tiger, and acceptance is a decision about a risk rather than its severity. Keep uncertain classifications provisional.

| Category | What it is | Why it matters |
|----------|-----------|----------------|
| **Tiger** | A clear threat that will bite if unaddressed | Needs a mitigation *now* |
| **Paper Tiger** | Looks threatening but is actually fine | Naming it reduces noise |
| **Elephant** | The thing nobody wants to talk about | Often the real risk |
| **Accepted Risk** | Real, but consciously chosen to carry | Name it so it doesn't surprise anyone later |

The point isn't paranoia. It's making the implicit explicit, so the user decides consciously.

---

## How to run a session

### Step 1 — Set the context

Read the supplied plan and establish the following from available context; ask only for consequential missing information:

- What's the goal?
- What's the timeline?
- What's already locked in vs. still negotiable?

### Step 2 — Imagine failure at the relevant horizon

Use a horizon that fits the plan rather than always three months. Imagine the project has failed, and ask why. For a written analysis, state plausible failure scenarios as hypotheses. Prompt across five risk areas:

- **Technical / capability** — what skills, tools, or resources might fall short?
- **People** — who needs to do what; what if they can't or won't?
- **Dependencies** — what's external; what if it slips or breaks?
- **Assumptions** — what's being taken for granted that might be wrong?
- **The thing nobody wants to say** — what's the elephant?

### Step 3 — Triage

Classify risks with evidence and uncertainty. Do not label a concern a Paper Tiger without grounds for dismissing it, infer unspoken beliefs as facts, or call a risk Accepted without the user's explicit choice. Ask what would change the assessment.

### Step 4 — Mitigations

For each Tiger and Elephant, work out:

- What would have to be true for this to actually bite?
- What's the cheapest mitigation that meaningfully reduces the risk?
- Who owns it?
- When does it need to be in place by?

Return mitigations beside the corresponding risks, marking unknown owners and dates as unassigned. Update the actual plan when file edits are authorised; otherwise propose the changes in the response.

---

## Example output

### Premortem on a hire

```
Context: Hiring a senior PM, start date 4 weeks out.

TIGERS:
  · Onboarding plan doesn't exist. (Mitigation: Jordan to draft by Fri.)
  · Existing PM is overloaded and can't onboard. (Mitigation: clear two
    days of his calendar in week 1.)

PAPER TIGERS:
  · "What if they're not technical enough?" — JD specified non-technical
    PM, this is by design.

ELEPHANTS:
  · Nobody's said it but the team is sceptical of more headcount.
    Address in the kickoff, don't pretend the doubt isn't there.

ACCEPTED:
  · 4 weeks is tight for ramp-up. Carrying that risk because
    the launch can't wait.
```

A product launch works the same way through technical, marketing, and support readiness, plus dependencies (vendors, contracts, integrations). Big personal calls — a job change, a move, a major commitment — use the identical framework; only the elephants differ.

---

## What this does *not* do

- Doesn't predict the future — it surfaces what *could* go wrong, not what will
- Doesn't make the decision for the user
- Doesn't generate exhaustive lists — quality of risks, not quantity
- Doesn't replace domain expertise — if assessing a risk properly needs knowledge nobody in the room has, say so

---

## Gotchas

- **No pattern-matched risks.** A generic "the timeline might slip" is noise. Every risk must point at *where* in the plan it lives, *what* mitigation is missing, and *what* would actually fail. If you can't ground it in the specific plan, drop it.
- **Treat possible elephants as questions.** Do not invent concealed motives or team disagreement. Distinguish evidence of a sensitive issue from a possibility worth checking.
- **Don't let "Accepted" become a dumping ground.** It's easy to mark a scary risk "accepted" to avoid dealing with it. Pressure-test each one: is this a conscious choice with a reason, or an evasion?
- **Five good risks beat twenty shallow ones.** Resist the urge to pad the list.

---

## Pairs well with

- **Research Brief** — when the premortem surfaces "we don't actually know X", brief it before deciding
- **Project Plan** (skill) — fold the mitigations into the real plan, don't keep them in a separate doc
- **Critical Review** (skill) — use it on the plan to pressure-test the assumptions the premortem exposed
