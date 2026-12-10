---
name: convert-docs
description: >-
  Converts documents — Word, PowerPoint, Excel, OpenDocument, RTF, EPUB, CSV,
  PDF — into clean Markdown so they're searchable, quotable and cheap to work
  with. Use when the user asks to "convert this to markdown", "turn these PDFs
  into text", "make this readable for you", "extract the text from", or drops a
  folder of documents and wants to work with the contents. For repeated text search across a batch, consider a checked Markdown
  copy; for a small or layout-critical document, use the available native
  document tools and inspect the original. Choose by the task and verify extraction. Handles single files and large
  batches. Also covers going the other way (Markdown out to PDF, Word, slides)
  by pointing at the right skill.
version: 2.0.0
---

# Convert Documents to Markdown

Agents work best on plain text. A content-heavy PDF or Word file becomes far more useful — searchable, quotable, editable, cheap in tokens — once it's Markdown. Renaming a file to `.md` does **not** convert it.

**One reusable route is [anydoc](https://github.com/firecrawl/anydoc).** Its ordinary text extraction runs locally. Current versions also offer opt-in hosted OCR, which sends the whole document to an external service; check the current documentation and the user's permission before enabling it. Prefer existing native document tools when they already provide a suitable result.

There are two ways to run it and one backstop for what it can't do. Pick the route and get on with the conversion — **don't turn this into a setup project**.

## Where the output goes — decide this before you convert

A conversion creates a **plain-text copy** of the original. That matters more than it sounds: these
documents are often confidential — client files, HR records, draft advice — and a Markdown copy is
searchable, un-permissioned, and easy to sync somewhere it shouldn't be.

- **Default to a `converted/` subfolder** next to the source, not loose beside the originals. Say
  where you've put things when you're done.
- **When the request wasn't actually about converting** — *"summarise these six memos"*, *"compare
  these reports"* — converting is your internal step, not their deliverable. Use a temp folder,
  and **ask** before leaving permanent copies in their folders. Don't silently double the number
  of copies of a privileged document.
- **Never write into a folder the user hasn't pointed you at**, and if the source sits in an
  obviously synced or shared location (Dropbox, OneDrive, a team drive), say so before writing.
- **Don't go hunting for files to convert.** If it isn't obvious which documents they mean, ask.
  Searching someone's Desktop or Documents can surface client files, HR records or draft advice
  they never intended you to open — and they may be screen-sharing while you print the contents.

## Pick the route

```bash
command -v anydoc          # already installed? use it directly
node --version             # supported Node release matching anydoc's current engines?
```

| Situation | Route |
|---|---|
| A supported, compatible Node release (or working `anydoc`) is present | **Route 1 — anydoc on the command line** |
| No Node, and they'd rather not install it | **Route 2 — anydoc in a browser tab** |
| Scanned or photographed pages | **Route 3 — inspect the page images**, or an approved OCR route; current anydoc can opt into hosted OCR |
| Huge scanned batch, *and* they already have OpenRouter | the paid OCR footnote |

> **Prefer the original file over an exported PDF.** If both `deck.pptx` and `deck.pdf` are present, convert the `.pptx`. A PDF has thrown away the document's structure, so anything laid out in columns — slides especially — can come back with the columns read *across* instead of down, producing scrambled sentences. The native file keeps the structure and converts cleanly. Same for `.docx` over a PDF print of it. If the user hands you only the PDF, check the output for interleaved text before trusting it.

---

## Route 1 — anydoc on the command line

**If `anydoc` is installed:**

```bash
anydoc report.pdf -o report.md
```

**If it is not installed and a supported Node release satisfies the package's current engine requirements, use `npx` to download and run a temporary cached copy:**

```bash
npx -y @firecrawl/anydoc report.pdf -o report.md
```

> **Always include `-y` and `-o`.** `-y` pre-answers `npx`'s install prompt — you won't normally
> see that prompt when running non-interactively, but a user running the same command by hand
> will, so it belongs in anything you show them. `-o <file>` is the load-bearing one: without it
> the entire document prints to your terminal, which floods your context on a long file and
> defeats the point of converting it. **One document per command** — anydoc doesn't take a folder,
> so loop over the files yourself.

The first `npx` run downloads dependencies. Runtime depends on the document and environment; do not promise a batch duration before measuring a representative file.

If the user is converting more than a handful of documents, offer once to make it permanent —
`npm install -g @firecrawl/anydoc` — to avoid repeated package resolution. Don't insist, and don't do it
mid-task without asking.

**If `npx` fails for any reason other than a missing Node** — proxy, blocked registry, offline, a
long silence then a wall of `npm error` — don't retry and don't debug it in front of the user.
Go to Route 2 or Route 3, finish the job, and mention it once at the end. A locked-down work
laptop hits this, and a stalled download reads as a freeze.

### If Node is missing or incompatible

**Most course participants won't have Node, so this is the normal case, not an edge case.** What
to do depends on the size of the job, because that's what decides whether setup is worth their time:

- **One or a few documents** → prefer an available native, browser-local or page-image route. Avoid setup unless the alternatives cannot produce a suitable result.
- **A folder, a batch, or anything they'll clearly repeat** → offer *before* you start, and give
  them the feasible options: a local converter setup, an available browser conversion route, or
  page-image transcription. Explain the trade-offs without inventing a setup or batch duration.

When they want it installed, follow **[`setup-node.md`](setup-node.md)** in this skill's own
folder — it has the per-platform steps, which Node version to use, what to do when a work laptop
blocks it, and the parts that need the user rather than you. Then come back and do the conversion
they actually asked for.

## Route 2 — anydoc in a browser tab

The browser converter is at **https://firecrawl.github.io/anydoc/**. Check the current page and selected conversion mode before uploading a file. Ordinary browser-local extraction may keep files on the device; hosted OCR or other external processing does not. Obtain permission for any external document transfer, then save the result to the agreed destination.

Use this when Node is missing and the browser route is suitable. If the available browser tools can perform the authorised local-file operation, use them. If they cannot access the file picker or file, hand that step to the user and continue after it. Do not promise that every browser surface can reach local files.

For one or two files this is often the fastest path for a non-technical user. For a folder of
fifty it isn't; steer them to Route 1 or do Route 3 yourself.

## Route 3 — read it yourself

You can read a document and write the Markdown out yourself. Slower and it costs tokens on a long
file, but needs no new install when this session already exposes page images. Check those images were actually available; text-only extraction is not OCR.

Use this backstop only when the session actually exposes legible page images. If it does not, report what cannot be read and offer an available approved OCR route or user-assisted export. Do not claim that every document can be converted without additional access.

Preserve the heading structure, keep tables as Markdown tables, and don't summarise — this is a
conversion, not a précis. Say explicitly if you've had to drop anything (complex figures,
multi-column layouts that don't linearise).

## Footnote: paid OCR — only if they already have OpenRouter

A scanned document is a *picture* of text. Without OCR, anydoc may return a NeedsOcr error or no useful text; its current hosted OCR is an opt-in external route. Route 3
can transcribe accessible page images without a separate OCR service charge. Only for a batch too large to read yourself,
*and* where the user already has the kit's OpenRouter key set up (`~/.fluency/openrouter.key` —
see `mcp/openrouter.md` in the kit repo, normally `~/fluency-agents-and-skills/`), use its
`file-parser` plugin. Full request shape is in `guides/file-conversion.md`.

> **Check the current provider documentation and name the engine explicitly.** Defaults, supported engines and prices can change. Estimate the cost for the requested batch, state that the document will be sent to the provider, and obtain any missing approval before paid or external processing. Include downstream model/API usage as well as parsing or OCR fees in the estimate: a parser advertised as free does not make the whole request free. Do not repeat an approval already covering the same provider, files and cost ceiling.

No OpenRouter key set up? Say what's blocking you and offer to set it up (`mcp/openrouter.md` is agent-followable) rather than silently returning nothing.

---

## Verify before claiming success

Converter versions and behaviour change. **Open the output and look at it** — real Markdown with actual
content, not empty, not a wall of mojibake, tables not collapsed to nothing. Tables and
multi-column layouts are where it slips. If it looks wrong, say so and fall back to Route 3
rather than handing over a broken file.

## Batches

For a folder of documents:

1. **List what you're about to do first** — how many files, which route, and the cost (say "free" when it's free; say the number when it isn't). Get a yes before starting anything paid.
2. **Keep a progress log** as you go (`conversion-log.md`, in the same `converted/` folder — not loose among their files): filename, route used, outcome. If the run is interrupted, you can resume without redoing work or re-billing.
3. **Resume safely.** Record the source path, file type and modification time or content hash in the log. Reuse a Markdown result only if it matches the current source and passed verification; an existing filename alone is not proof. Avoid collisions between same-stem files such as `report.pdf` and `report.docx`, and do not overwrite a user-edited conversion without resolving that choice.
4. **Don't stop the whole batch on one failure.** Note it, carry on, and report the failures together at the end.
5. **Check coverage and extraction quality.** Confirm every requested file has an outcome and nonempty output where expected. Inspect representative results, including complex or scanned files, against their originals. Report how many were visually checked; a sample does not prove every conversion is faithful.

This is a good candidate for a **routine** — *"each night, convert any new documents in `~/Inbox` to Markdown"*. Offer that if they're clearly doing it repeatedly.

**Make it automatic.** If they're converting documents regularly, the better fix is a standing
instruction in their orientation file so they never have to ask again. The line is in
`course-notes/agents-md-snippets.md` (§1) in the kit repo — offer it, don't paste it in without
asking.

## Going the other way — Markdown out

- **→ PDF:** the **`pdf-create`** skill.
- **→ slides:** the **`slides`** skill.
- **→ Word:** use an available document-generation tool first. Use an installed converter if needed; ask before a new install, then open the resulting Word file and check the source facts.
- **→ a shareable link:** the **`here-now`** skill.

## Don't

- **Don't rename a file and call it converted.** `.docx` → `.md` changes nothing about the contents.
- **Prefer available local routes.** Use a paid or external route only when appropriate and authorised; do not assume page images or a particular provider are available.
- **Don't run a paid conversion without explicit consent**, and never on a batch without stating the total.
- **Don't block unnecessarily on an install.** Use an available suitable route, or state the actual access/tool limit. Never promise a fallback that the session cannot perform.
- **Don't claim success without looking at the output.**
