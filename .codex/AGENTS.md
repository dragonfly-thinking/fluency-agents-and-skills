# Fluency Agents and Skills — Codex kit

The Codex-side agent definitions live here; portable skills now live in the sibling `.agents/skills/`. Current clients discover named TOML agents under `.codex/agents/` or `~/.codex/agents/`. The configuration reference also retains `[agents.*].config_file` registration for compatibility. Check the installed client before migrating an existing setup.

## The mapping

| Claude Code | Codex equivalent here | Note |
|-------------|----------------------|------|
| `.claude/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` | Identical format: `name` + `description` frontmatter, markdown body. Codex reads only the frontmatter to decide when to trigger. |
| `.claude/agents/<name>.md` (subagent personas) | `[agents.<name>]` in **`.codex/config.toml`** → `config_file` → **`.codex/agents/<name>.toml`** | Codex agent roles are TOML, not markdown. `config.toml` registers each role (`description` + `config_file`); the role file holds `name`, `description`, `developer_instructions` and optional model/effort settings. Parent-session permissions apply; `sandbox_mode` in this file is not a separate enforced boundary. Role keys are snake_case (Dragonfly house convention); file names stay hyphenated. |
| `CLAUDE.md` | `AGENTS.md` (this file) | Codex reads `AGENTS.md` for project instructions. |

## Agent roles (`.codex/config.toml` + `.codex/agents/`)

| Role (`agent_role`) | Persona file | What it does |
|---------------------|--------------|--------------|
| `critical_friend` | `agents/critical-friend.toml` | Pressure-tests an argument/plan |
| `fact_checker` | `agents/fact-checker.toml` | Verifies claims via web search |
| `writing_editor` | `agents/writing-editor.toml` | Clarity / structure / voice edit pass |
| `project_planner` | `agents/project-planner.toml` | Goal → milestones, tasks, risks |
| `vault_librarian` | `agents/vault-librarian.toml` | Finds relevant local notes/files |
| `web_searcher` | `agents/web-searcher.toml` | Multi-query web research with citations |

Ask for subagents explicitly, or let applicable project/skill instructions request delegation — *"use the web_searcher agent to find sources on X"*. Skills that delegate name the role; Codex loads the persona from the role's TOML.

## Skills in the sibling .agents folder

Same skills as the Claude side minus `skill-creator` (Codex ships its own first-party one — installing a second would shadow it), so 15. Skills that delegate to a role:

| Skill | Delegates to |
|-------|--------------|
| `proofread` | `writing_editor` |
| `critical-review` | `critical_friend` + `fact_checker` (in parallel) |
| `research-brief` | `web_searcher` |
| `new-project` | `project_planner` |
| `premortem` | `project_planner` |
| `daily-brief` | `vault_librarian` + `web_searcher` |

`setup-workspace` hands project creation to the `new-project` skill. `verify-work` spawns
`critical_friend` + `fact_checker`. Standalone (no subagent): `visual-explainer`, `slides`,
`canvas-design`, `pdf-create`, `here-now`, `browser-agent`, `convert-docs`.

```
.codex/
├── AGENTS.md
├── config.toml          ← [features] multi_agent + 6 [agents.*] registrations
├── agents/              ← 6 agent-role personas (.toml; the source of truth)

.agents/
└── skills/              ← 15 skills (SKILL.md per folder)
```

## Discovery — read this before installing

- **Skills:** current local clients discover repository `.agents/skills/` and personal `~/.agents/skills/`. Copy full directories, preserving supporting files and tailored versions. Hosted Work uses its own skill/plugin install route; a local copy is not proof of hosted discovery.
- **Agent roles:** current clients discover named TOMLs in `.codex/agents/` or `~/.codex/agents/`. The config reference retains role registrations for compatibility. Verify by asking the runtime to start the named web_searcher on a bounded task and inspect its result; do not rely on a hard-coded tool parameter from another client version.

## Note on the fact-checker

The `fact_checker` role verifies claims via **web search** against authoritative primary sources (official statistical agencies, World Bank/OECD/WHO, primary documents). Make sure web search is enabled in the Codex session; if it isn't, the role marks claims "Unverifiable" rather than inventing a verification.

## Verify current discovery

Start a fresh session, list one supplied skill and one named agent, then run a bounded task with each. A copied file is not a successful runtime test. A fresh agent is not automatically blind: use a source-only brief and check inherited instructions or memory.
