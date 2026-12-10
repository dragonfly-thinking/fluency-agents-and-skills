---
name: find-notes
description: "Find relevant notes, drafts, meeting records and saved documents in the user's permitted files. Use to locate a known document or discover prior work on a topic. Direct search by default; a broad search can use the vault-librarian worker."
---

# Find notes and files

1. Resolve the search scope from the user's request and workspace instructions. Search only permitted locations. Use connected file search when the material lives there; do not assume every document is on local disk.
2. For a known title or path, start with filename matching. For topics, people and projects, use content search, synonyms, metadata and likely folders. Narrow by date when recency is part of the request.
3. Inspect promising matches before returning them. Distinguish relevant content from a passing mention; prefer the latest authoritative version while retaining older versions if the question is historical.
4. Return a ranked list of paths/links, a one-line description and why each matches. Group a long list sensibly. Identify ambiguity, inaccessible files and where you searched if nothing was found. An empty or blocked search is not proof that the material does not exist.
5. Let the main agent read the relevant originals before drafting or drawing conclusions from them. Do not pretend a filename or one-line description is the document's full evidence.

Use direct search for a known file or small lookup. Delegate to vault-librarian only when broad exploration across many candidate files would crowd the main context or a bounded search can usefully run alongside other work. Supply the query, permitted locations and expected return format. If already the librarian, search directly and do not redelegate.

Search and report; do not move, rename, delete or edit source files. Do not write project logs as a side effect of this read-only lookup. Respect source access limits and report coverage honestly.
