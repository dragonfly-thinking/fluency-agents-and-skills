# Course exercises

## Briefing Adviser

Should you take a proposal to Friday’s meeting? The Briefing Adviser is a separate worker that carries three skills: [fact-check](../../.claude/skills/fact-check/SKILL.md), [critical-review](../../.claude/skills/critical-review/SKILL.md) and [proofread](../../.claude/skills/proofread/SKILL.md). Its [worker file](briefing-adviser/briefing-adviser.md) belongs in a project’s `.claude/agents/` folder. The course practice pack already carries it there.

1. Read the [meeting-free Wednesday proposal](briefing-adviser/meeting-free-proposal.txt) and the [six trial responses](briefing-adviser/meeting-free-responses.txt). Write down what you would recommend.
2. Run one skill yourself. Use fact-check on the two records in your own conversation and watch the method being applied.
3. Ask your agent to hand the whole question to the Briefing Adviser with only the two records: “Is the proposal ready to take to Friday’s meeting, and how would you word the recommendation?” Ask to see the brief it received and which skills it used.
4. Compare its recommendation with your own check and your first view. Decide what to take to the meeting.

If your app cannot start a separate worker, open a fresh chat yourself. Paste the [Briefing Adviser instructions](briefing-adviser/briefing-adviser.txt), give it the two records and ask the same question.

For another decision, use the [workshop proposal and venue quote](briefing-adviser/workshop-budget.txt). Ask whether the team can book the workshop on the terms proposed.

## Two skills to practise with

- **Handover.** Give your conversation the [handover instructions](handover/SKILL.md) when you need someone else to pick up unfinished work. Read the resulting note as the next person and check that you can identify the next action.
- **Critical review.** Make a copy of the [practice skill](critical-review-practice/), including its checklist and worked example. Test it on a recommendation, change one instruction in your copy and repeat the same request. Compare the two reviews.
