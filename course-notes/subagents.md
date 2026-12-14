# Subagents

**Read this when** the user asks about delegation, independent review, parallel work or keeping a large search out of the main conversation.

## Method and worker

A **skill supplies a method**: reusable instructions, examples and resources. A **subagent supplies a separate worker** with its own context and a bounded assignment. Either the main agent or a worker can use a skill. A specialised method does not require a specialised worker.

Start with skills in the main conversation. Editing and planning often need the user's preferences, earlier decisions and ongoing back-and-forth. Moving them out can lose useful context and add handoffs.

To see the difference, [try the Briefing Adviser](#try-it-the-briefing-adviser).

## When separation helps

- **Fresh review:** examine a substantial draft or deliverable without the drafting conversation. Pass the draft, brief and necessary evidence, not the author's identity, prior praise or another reviewer's conclusions. Check inherited project instructions and memory before claiming blindness.
- **Broad exploration:** search many candidate files or sources and return relevant paths, evidence and limits. Read originals supporting important conclusions before using them.
- **Parallel work:** assign substantial independent strands with clear outputs. Do not split tightly coupled work merely because it has several stages.
- **Different tool access or model:** use this only if the runtime supports and actually enforces the required configuration. A prompt saying 'read-only' is not a security boundary.

Workers may use the same or a different model. A separate context can reduce carry-over, but does not remove shared model biases or guarantee accuracy. Some runtimes support conversation forks; these are not source-only fresh reviews. Confirm which mode actually ran.

## The kit's optional workers

| Worker | Method | When to use |
|---|---|---|
| `critical-reviewer` (`critical_reviewer` in Codex) | `critical-review` reasoning lens | Fresh review of an argument or plan |
| `fact-checker` (`fact_checker`) | `fact-check` | Substantial or explicitly independent factual audit |
| `vault-librarian` (`vault_librarian`) | `find-notes` | Broad discovery across many candidate files |
| `briefing-adviser` (`briefing_adviser`) | `fact-check`, `critical-review` and `proofread` | One recommendation on a proposal and its evidence, when the user asks for the Briefing Adviser |

Writing Editor's method is in `proofread`; Project Planner's in `project-plan`; Web Searcher's in `web-research`. Simple edits, plans, known-file lookups and one-claim checks run directly. For substantial parallel web research, a general worker can use `web-research` with a bounded question; it does not need a permanent named persona.

## Brief a worker well

Give it the task, relevant source material, constraints, permitted locations, method and return format. Ask for evidence and limits. A well-organised project makes a source-only brief easier: see [Structuring a Workspace](structuring-a-workspace.md).

Use the runtime's available tool. Claude Code can select configured workers from their descriptions; request them explicitly when it matters. Codex delegation follows the session's rules: ask explicitly or use applicable skill instructions that request it. If delegation is unavailable, label any direct review as same-context rather than implying independence.

Keep findings in the main project record when useful. Read-only search/review workers should return their findings, not each create folders and logs. Long-running workers may write progress only when the task authorises it. Never let two workers edit the same file concurrently without an explicit coordination mechanism.

## Teach by comparing

Run `proofread` on a short draft and show that the skill supplies the editing method directly. Then use `verify-work` on a substantial finished deliverable: the skill organises fresh workers to check requirements. Explain why that second task benefits from separation.

For a critical-reviewer exercise, compare a same-context review with a source-only review. Compare the quality of the findings; do not assume more objections means a better review. Preserve the user's judgement.

## Try it: the Briefing Adviser

Should you take a proposal to Friday’s meeting? The Briefing Adviser is a separate worker that carries three skills: [fact-check](../.claude/skills/fact-check/SKILL.md), [critical-review](../.claude/skills/critical-review/SKILL.md) and [proofread](../.claude/skills/proofread/SKILL.md). Its [worker file](../.claude/agents/briefing-adviser.md) is installed with the kit. The records are in the [Agents course practice files](../practice/agents-course/READ-ME.md).

1. Read the [meeting-free Wednesday proposal](../practice/agents-course/meeting-free-proposal.txt) and the [six trial responses](../practice/agents-course/meeting-free-responses.txt). Write down what you would recommend.
2. Run one skill yourself. Use fact-check on the two records in your own conversation and watch the method being applied.
3. Ask your agent to hand the whole question to the Briefing Adviser with only the two records: “Is the proposal ready to take to Friday’s meeting, and how would you word the recommendation?” Ask to see the brief it received and which skills it used.
4. Compare its recommendation with your own check and your first view. Decide what to take to the meeting.

If your app cannot start a separate worker, open a fresh chat yourself. Give it the two records and ask the same question. Add: “Use only these records. Check the claims against the evidence, then the reasoning and the alternatives. Give me your recommendation, the strongest reason to disagree and one question for me.”

For another decision, use the [workshop proposal and venue quote](../practice/agents-course/workshop-budget.txt). Ask whether the team can book the workshop on the terms proposed.

## Sources and maintenance

See Anthropic's [guidance on folding subagents into the main loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop), [skills](https://code.claude.com/docs/en/skills) and [subagents](https://code.claude.com/docs/en/sub-agents) documentation. Recheck runtime-specific details when changing the kit. Test representative tasks, then keep separate execution only where it earns its cost.
