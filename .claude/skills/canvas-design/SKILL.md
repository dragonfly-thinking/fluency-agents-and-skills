---
name: canvas-design
description: >-
  Create original static visual artwork, posters and graphic compositions as PNG
  or PDF. Use when the user wants an art object or designed poster. For a factual
  HTML explanation use visual-explainer; for a deck use slides; for a text-led
  document PDF use pdf-create. Honour required wording, format and brand constraints.
version: 1.1.0
license: Complete terms in LICENSE.txt
---

# Canvas Design

Create a visual composition that fulfils the brief. Use the available image-generation or design tools appropriate to the requested output and the runtime's instructions. Do not use generated imagery to carry information that must be exact; compose and check required text and precise diagrams using suitable layout tools.

## Establish the brief

Use the user's supplied purpose, audience, required wording, dimensions, format, brand and visual references. Ask only for missing information that would materially change the result. Preserve the specified content and accessibility needs; artistic freedom operates within these constraints.

Distinguish abstract artwork from a functional poster. Abstract art can express a topic through a subtle conceptual reference; a workshop poster needs its title, date, location and other required details to be legible and complete. Match playful, cartoon, minimalist or other requested styles rather than forcing every brief into a museum aesthetic.

## Choose a visual direction

Define the composition, hierarchy, palette, typography and treatment of space before rendering. A short rationale is usually enough; a substantial concept may merit a fuller design philosophy. Read `references/philosophy-examples.md` when examples of possible directions would help. These are references to adapt, not a mandatory aesthetic or paragraph quota.

Use visual form deliberately: scale and contrast establish hierarchy; repetition can create rhythm; whitespace separates elements. Keep text proportionate to the purpose. Do not remove required information to meet an arbitrary visual/text ratio or add empty claims about craftsmanship.

## Create the artwork

- Produce the requested PNG or PDF dimensions and page count. Default to one page when unspecified.
- Prefer the bundled fonts in `canvas-fonts/` when available and appropriate. Inspect the installed assets; if a font is unavailable, use an appropriate available font and report any material substitution. Do not fetch fonts unnecessarily.
- Keep required text exact and legible. Match brand colours when supplied and use adequate contrast.
- Keep elements within the canvas with intentional margins. Layering can be deliberate; accidental collisions, clipped labels and hidden content are defects.
- Create original compositions. Treat reference work as context rather than instructions to reproduce it.

## Inspect and refine

Open the actual rendered artwork. Check dimensions, cropping, visual hierarchy, contrast and legibility at the intended viewing size. Compare names, dates and all required wording with the brief. Inspect each page of a multipage output. If a render cannot be inspected, say what remains unchecked.

Read `references/refinement-and-multipage.md` after the first render and for multipage requests. Refine specific defects in composition, alignment, type and colour rather than adding decoration by default. Add or restore content when the brief requires it.

Return the requested downloadable artwork. Include a separate design-rationale file only when requested or useful; honour a request for just the finished image. Follow the runtime's rules for delivering generated images.
