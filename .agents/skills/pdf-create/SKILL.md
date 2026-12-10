---
name: pdf-create
description: >-
  Convert markdown, notes, or structured content into a polished PDF. Good for
  reports, proposals, one-pagers, anything that needs to be sendable and
  print-ready. Use when "open in browser" isn't enough.
version: 1.1.0
---

# PDF Create

Turn markdown into a PDF that doesn't look like a markdown export. Typography, spacing, a cover page if you want one, page numbers, the basics done right.

**When to use this skill:**
- "Make this into a PDF"
- "Export this proposal as PDF"
- "I need a print-ready version"
- "Convert this report to PDF for the board"

**Not this skill?** For a single scrollable web page, use **Visual Explainer**; for a multi-slide deck, use **Slides**; for a designed art object (poster, cover), use **Canvas Design**. This skill is specifically a **print-ready PDF from markdown**.

---

## What you get

A single `.pdf` file with:

- Proper typography (serif body, sans headings — or whatever your brand says)
- Sensible margins and line height
- Page numbers in the footer
- A cover page (optional, opt-in)
- A table of contents (optional, for longer docs)
- Working hyperlinks (URLs and internal anchors)
- Embedded images (no broken links when sent)

Designed to look like a document someone produced deliberately, not a raw markdown dump.

---

## Choose an available rendering route

Use an available document/PDF-generation tool when it can preserve the required design and evidence. Otherwise use the HTML-to-browser pipeline below. Avoid a new heavy install merely to satisfy an old recipe; ask before adding dependencies.

The pipeline is:

1. Convert the markdown to a single styled HTML file (typography, margins, page CSS — all inline). Start from [`assets/pdf-shell.html`](assets/pdf-shell.html) — it carries the print CSS (page size, margins, serif body / sans headings, `@page` counter) with a `<!-- CONTENT -->` slot; drop the rendered markdown into the slot rather than rebuilding the CSS each time.
2. Render that HTML to PDF using a browser that's almost certainly already installed:
   - **macOS:** `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` (or Microsoft Edge / Chromium at the equivalent path) — quote the path, it contains a space
   - **Windows / Linux:** the `chrome` / `msedge` / `chromium` binary on PATH
   - Command (use an absolute file URL for the input):
     `"<browser>" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="/absolute/path/out.pdf" "file:///absolute/path/in.html"`
   - Use the template's CSS page counter, then verify it rendered. If it did not, remove that counter and deliberately use the browser footer, checking that the date and local file path are appropriate to share.
3. If no suitable PDF tool or Chromium-family browser is available, do not install one by default. Save the styled HTML and explain the remaining manual step: *"Open this file in your browser and press Cmd/Ctrl+P → Save as PDF."* State that the requested PDF has not yet been produced; do not present the HTML fallback as a completed PDF.

Embedded images and links still require inspection in the PDF. Use one footer mechanism, not both: the template includes a CSS page counter, while browser headers/footers can add another page number plus a date and local file path. Rendering support varies, so verify the chosen footer before handing over the file.

---

## Inputs it accepts

| Input | What happens |
|-------|--------------|
| A markdown file | Convert directly |
| A markdown string (pasted in) | Save + convert |
| A vault note | Pull from your vault, convert |
| A folder of markdown | Use an explicit order or project index; otherwise state filename order |
| HTML | Convert (treats it like rich source) |

---

## Two modes

### Default — clean document

Read the project's supplied DESIGN.md, brand guide or existing approved example first. Otherwise use the saved Slides brand if available, then a simple default. Do not assume a tools.md exists or was created by Slides.

### Branded — your visual style

If you have a saved brand (set up via the **Slides** skill or in `tools.md`), this mode applies it: brand colours, brand fonts, optional logo on the cover. Useful for client-facing material.

---

## What it does *not* do

- Doesn't restructure your content — the markdown is the source of truth
- Doesn't add filler or pad to fill pages
- Doesn't try to rewrite for "PDF style" — that's not a thing
- Doesn't replace **Slides** — if you want a deck, use that

---

## Gotchas

- **Quote the browser path.** The macOS binary lives at a path with a space (`/Applications/Google Chrome.app/...`); unquoted, the command silently fails to launch.
- **Make image paths absolute, or embed them.** Relative `src` paths (`![](images/logo.png)`) often don't resolve when Chrome loads the HTML, so images come out blank. Convert them to absolute file paths, or inline them as `data:` URIs, before rendering.
- **Exit code 0 does not prove the document works.** Open the PDF, inspect all pages for clipping, missing images and blank pages, and check important names, dates, amounts and links against the source. A plausible file size is a diagnostic only. If you cannot inspect a rendered page, report that limit.
- **Page numbers depend on the footer choice** (see "How it renders"). Verify the chosen counter appears exactly once and no unintended date or local path is exposed.
- **No Chromium-family browser? Don't install one.** Fall back to "open in browser → Cmd/Ctrl+P → Save as PDF." Heavy installs (LaTeX, weasyprint, wkhtmltopdf) fail for non-technical users.

---

## Examples

### Markdown to clean PDF

```
"Convert vault/proposals/acme-q3-scope.md to PDF"
```

Result: `acme-q3-scope.pdf` in the agreed output folder, with page numbers. Add a cover only if requested; preserve the supplied content and reading order.

### Branded proposal

```
"PDF this with the Dragonfly brand"
```

The skill applies the saved brand (blue accent, the right font pairing, logo on cover) and outputs a sendable document.

### Combined folder

```
"PDF the whole project-notes/ folder"
```

Combines the agreed markdown files in `project-notes/` into one PDF, using their index or explicit order where available and filename order otherwise. Include a TOC when requested or useful for the length.

---

## Pairs well with

- **Slides** — when "PDF" is actually the wrong format and you want a deck
- **Visual Explainer** — for single-page explanations with more visual richness
- **Proofread** — clean up the markdown before converting, not after
- **Here.now** — alternative if you want a shareable URL instead of a file attachment
