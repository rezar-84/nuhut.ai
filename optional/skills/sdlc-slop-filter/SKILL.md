---
name: sdlc-slop-filter
description: Find and rewrite the phrasings that make prose read as machine-written, such as stock AI vocabulary, "not X but Y" contrasts, inflated significance, vague attribution, signposting, chatbot leftovers and formatting by rule. Use when writing, editing or reviewing marketing copy, landing pages, emails, blog posts, product descriptions, UI text, README or docs prose, or when asked to humanize text, remove AI slop, de-slop, or make copy sound less like AI. When the charter's Slop filter row is strict, use before finishing any prose at all, including records, commit messages and PR descriptions.
---

# Slop filter

Find phrasings that make prose sound machine-written and replace them with plain statements
of the same facts. Patterns are adapted from Wikipedia's
[Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
(CC BY-SA 4.0). Copywriter playbook: `{{DOCS_DIR}}/roles/copywriter.md`.

## Charter policy (`{{DOCS_DIR}}/project/charter.md` → **Slop filter**)

| Row | Applies to | Finding is |
| --- | --- | --- |
| `on` | public / user-facing copy (pages, emails, UI, README) | advice; fix or explain |
| `strict` | all prose, including docs, records, commits, PRs | blocker while `sdlc.py slop --strict` fails |
| `off` / blank | only text explicitly requested | advice |

## Procedure

1. **Scan mechanically:** `python3 .ai-sdlc/bin/sdlc.py slop <files>` (no path scans changed
   prose vs `HEAD`; `-` reads stdin). Run `sdlc.py slop --guide` for the full mechanical rule
   list (strong tells like chatbot leftovers, `not just X, but Y`, inflated significance,
   unnamed experts; moderate clusters like stock AI vocabulary, `serves as`; weak dense tells).
2. **Read for judgment tells** the scanner cannot catch:
   - One-line slogan closers or paragraphs arguing with an unraised objection.
   - Uniform paragraph lengths, repeated sentence openers, or cycling synonyms for one thing.
   - Stacked hedges (`may potentially help to some extent`), self-referential signposting,
     or headings immediately repeated by the first sentence.
3. **Rewrite carefully:** preserve every supported claim; add zero unsupported facts, numbers,
   names, or quotes; cut purely decorative filler and tighten around what remains.
4. **Diff against the original** (no lost or invented claims), then **re-scan** and report.

## Not tells & overrides

- **Not tells:** correct grammar, formal register, plain prose, or a single isolated stock word
  or dash. Never accuse a text of being "AI-generated" — this is an editing filter, not a detector.
- **Preserve:** house style / voice samples, quoted/legal text, code, commands, paths, data,
  link targets, literal words (`landscape` in gardening), and `slop-ok` / `<!-- slop-filter: off -->`.
- **Other languages:** apply structural and judgment checks; note vocabulary lists are English.

## Output

For reviews: location, tell, why it weakens the sentence, and rewrite. For rewrites: new text,
brief change summary, anything kept with reason, what was not checked, and the scanner summary line.
