# Fluency kit for Codex

Use `.agents/skills/` for the 20 portable skills and `.codex/agents/` for four optional workers. The skill methods are aligned with Claude's 21-skill set; Codex provides its own skill creator.

## Methods and workers

| Work | Skill | Optional worker |
|---|---|---|
| Editing | `proofread` | General reviewer only for a requested fresh pass or independent batch |
| Planning | `project-plan` | General worker for a bounded alternative/dependency analysis |
| Web research | `web-research`, `research-brief` | General research workers for substantial independent strands |
| Argument review | `critical-review` | `critical_reviewer` for a fresh reasoning review |
| Claim verification | `fact-check` | `fact_checker` for a substantial or independent audit |
| File discovery | `find-notes` | `vault_librarian` for broad exploration |
| Handing over unfinished work | `handover` | None needed |
| Advice on a proposal | `fact-check`, `critical-review`, `proofread` | `briefing_adviser` when the user asks for it |
| Delivery verification | `verify-work` | General reviewers for completeness/fitness; fact_checker for factual correctness |

Workers load the skill method instead of duplicating it in their TOMLs. Pass source material and a bounded brief. For an independent review, do not fork the drafting conversation; account for inherited instructions or memory. A fresh context is not proof of unbiased judgement.

## Installation and migration

Follow the root [install playbook](../AGENTS.md). The kit goes into the folder the user works in: skills in its `.agents/skills/`, workers in its `.codex/agents/`. The installer copies complete directories, preserves customisations and archives recognised retired workers. Critical Friend is renamed `critical_reviewer` (file `critical-reviewer.toml`); the `critical-review` skill keeps its name. Writing Editor now lives in `proofread`, Project Planner in `project-plan`, and Web Searcher in `web-research`.

Current local clients discover `.agents/skills/` or `~/.agents/skills/` and named TOMLs under `.codex/agents/` or `~/.codex/agents/`. The kit uses the first of each pair; copies in the home folder come from an earlier or a global install. Verify the installed client. If it requires `[agents.*].config_file` registrations, merge missing entries from [config.toml](config.toml) after backing up the user's config. Do not copy it wholesale or change permissions. Parent-session permissions apply; an instruction to avoid edits is not a separate enforced sandbox.

Ask for subagents explicitly or through applicable project/skill instructions. Use the runtime's available delegation tool and role names rather than assuming a particular tool parameter. If workers are unavailable, routine skills still run directly; state that independent review was not performed.

Hosted Work uses a separate skill/plugin installation route. Copying local files is not proof of hosted discovery. In a fresh local session, list the skills and workers and run a bounded task with each relevant route before claiming runtime verification.
