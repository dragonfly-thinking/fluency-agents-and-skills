# Where Things Live

**Read this when** your user can't find something, asks where their files or config actually are, types `/` and sees an empty list, asks about global versus project, says "I can't see what's going on", is deciding how to lay out folders, or is about to change laptop. Also read it whenever a skill or subagent you expect to exist isn't showing up — the answer is usually here.

*This is the module that resolves the most mysterious failures. Most of them are placement, not breakage.*

---

## The confusion to clear first

Everything is a folder. Their workspace is a folder, a project is a folder, your own configuration is a folder. They look identical and do completely different jobs, and that is why this feels impenetrable to new users.

- **Workspace, project and folder mean the same thing here.** When the interface says "working directory", *directory* means folder. Say so; the vocabulary alone blocks people.
- **The apps are windows onto the same files.** Claude, Codex, their file explorer, a markdown editor — all looking at one folder on disk. **Their setup is not locked to one AI**; switching tools doesn't mean rebuilding. Users find this genuinely reassuring and rarely think to ask.
- **Work stays on the machine it was made on** until they deliberately put it somewhere else. ⚠️ **Raise this before they change laptop, not after** — and note that the `.claude`, `.codex` and `.agents/skills` folders in their home folder are *not* included when they back up a project folder. That's the thing people lose. [`../guides/github-basics.md`](../guides/github-basics.md).

## The hidden dot-folders

- Configuration lives in **`.claude`** and **`.codex`**; current local Codex skills live in **`.agents/skills`**. The leading dot makes them hidden on a Mac: **Cmd+Shift+.** (full stop) shows them in Finder. Windows File Explorer normally shows them.
- Hidden doesn't mean temporary. Permanent, theirs, editable like anything else.
- **The kit's skills and agents are in these folders, inside the folder where they installed it.** They are there to be read and edited.
- **Don't send them hunting.** Just open it for them when they need it. Some editors, Obsidian included, don't show these folders either, which is why users think their subagent files don't exist.

## Global and project — they stack

| | Global | Project |
|---|---|---|
| Orientation file | `~/.claude/CLAUDE.md` · `~/.codex/AGENTS.md` | `CLAUDE.md` / `AGENTS.md` in the folder |
| Subagents | `~/.claude/agents/` · `~/.codex/agents/` | `.claude/agents/` · `.codex/agents/` |
| Skills | `~/.claude/skills/` · `~/.agents/skills/` | `.claude/skills/` · `.agents/skills/` |
| Available | Everywhere | Only inside that folder |

**The point users get backwards: the files add together.** Global instructions combine with applicable project instructions. The search boundary depends on the runtime: Codex reads project instructions from the repository root down to the working directory; Claude has its own parent-directory and nested-file loading rules. Check the files actually loaded rather than assuming every ancestor up to home is included.

- **"How I work" goes global** — who they are, British English, conventions. Written once, never repeated.
- **"What this project is" goes local** — this client, this deadline, these files.
- If two files *directly* contradict, the closest one **usually** wins — but that isn't guaranteed, and a contradiction can be resolved either way. **So don't design around it: stacking, not overriding, is the everyday case, and two lines that fight is a bug to fix rather than a mechanism to use.** Correct them if they're building as though local replaces global; they'll duplicate things they never needed to.

The analogy that lands: global is federal law, project is state law — except they mostly add up rather than compete.

### When the same name is in both places

Orientation files add together. Skills and subagents don't: if one name exists in both places, the agent picks.

- **Claude Code skills:** the global copy is used, and the one in the folder is ignored.
- **Claude Code subagents:** the copy in the folder is used.
- **Codex skills:** both can appear in the list.

So if a user edits a skill in their folder and nothing changes, look for a skill of the same name in `~/.claude/skills/`. Earlier versions of this kit installed there. [`AGENTS.md`](../AGENTS.md) explains how to move those copies safely.

## When a skill does not appear

Check the active runtime, the skill's location and its `SKILL.md` metadata before moving files.

- **Claude Code** and **Codex** discover project skills in parent directories up to the repository root. Starting in a repository subfolder can still load a root-level skill.
- A skill in a folder **below** the starting directory is different. Claude can discover nested skills while working there; do not assume every runtime scans every child folder.
- The kit works in the folder where it was installed. In another folder, install it there too. Hosted sessions need their own supported installation route.
- Current local clients detect skill changes during a session. Claude also provides `/reload-skills`; restart when a change still does not appear. Worker configuration can have different reload rules, so verify workers separately.

Sources: [Claude skill discovery, reloads and name clashes](https://code.claude.com/docs/en/skills) · [Claude subagent locations](https://code.claude.com/docs/en/sub-agents) · [Codex skill locations](https://learn.chatgpt.com/docs/build-skills).

## Two ways to lay out their work

Neither is right. Help them pick the one matching how they think, then write it into the orientation file so you don't have to work it out each time.

- **One parent folder, projects as subfolders.** They always open the parent. Upside: **cross-project work** — you can look at two projects at once and spot the overlap.
- **A separate parent folder per project.** They open the one they're in. Upside: **organisation and a clearer scope**. A separate folder alone does not block access to another client's files; configure and test the permissions described in [Permissions & Guardrails](permissions-and-guardrails.md).

**A ceiling worth enforcing: three or four levels of subfolder, maximum.** Deeper and you have more places to look and less signal about which matters. If they're going deeper, **offer to promote a subfolder up a level** rather than adding another layer.

If they arrive with an existing pile of files, offer to look at it and propose a structure — most users don't know they can ask for that, and it's a strong first win.

## Pointing at things

Three ways, in order of use:

1. **`@`-tag it** — type `@` and pick the file. Fastest, works for folders. Teach this early.
2. **Relative path** — the address *from the folder they've opened*: `projects/q3-launch/plan.md`. Enough for anything inside the workspace, and the right default in a chat.
3. **Absolute path** — the address on the whole computer. For pointing outside the current folder, or opening a file in a browser.

> The analogy: telling someone in another country where you live means naming the country, the city and the street. Telling a friend across town, you just give the street.

⚠️ **An absolute path is theirs alone.** `/Users/theirname/...` means nothing on a colleague's machine. **Tell them to share relative paths when collaborating** — this bites people who assume a path is a path.

**Finding one:** Finder → **View → Show Path Bar** so they can always see where they are, then right-click → *Copy as Pathname*. Windows: the address bar in File Explorer. In the chat, the three-dot file panel copies either form. Or just find it for them.

## When they say "I can't see what's going on"

The commonest complaint in a first week, and it's a real problem rather than a confidence one. Two fixes, and offer both:

- **Turn on the file panel** in their agent interface (usually a three-dot menu → Files) so they watch files appear as they're created. This alone resolves most of it.
- **Open the same folder in a markdown editor.** [Obsidian](https://obsidian.md/) is the usual choice, free, and it imports nothing: their notes *are* the markdown files already on disk, and Obsidian is a second window onto them. It also shows [front matter as editable fields](https://obsidian.md/help/properties) rather than raw text, which is the fastest way to check that properties took. **Point it at one project folder to start with**, not everything they own.

## Do this

- **When a skill is missing, check placement and the runtime's selector** — Claude uses `/`; Codex CLI/IDE uses `/skills` or `$`; ChatGPT uses `@`. Then reload or restart if needed.
- **When a user says you're ignoring instructions**, check which orientation files actually stack for the folder they're in, and tell them the order.
- **Draw them the map** when they're lost: where the global config is, which orientation files exist and how they'd stack here, where skills and subagents are installed. Then say plainly whether anything is somewhere you wouldn't find it.
- **Turn on the file panel for them** the first time they say they can't see anything. Don't wait to be asked.
- **Raise the backup gap** before a laptop change, not after: the home folder's configuration is separate from a project backup, and a project backup has to include its hidden folders.
- **Offer to restructure** if their folders are more than four deep or genuinely disorganised — and do the move yourself rather than describing it.
