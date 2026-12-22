# The note — what `read` writes, at home and in a strategy

One convention for both repositories, so a note written at home can travel into a strategy and a
strategy's notes read like the researcher's own. It is the KaxaNuk Strategy Template's note — the
convention in the template's `Bibliotheca/BIBLIOGRAPHY.md` — with the researcher's habits inside
it: the question or claim named first, the source's claims as headings, the implication for the
owner under each as a blockquote, and what it changes at the end.

One note per unit read. A paper is one file. A book is a folder: an `INDEX.md` that holds its table
of contents and what became of each chapter, and one file per chapter read. Nothing is written for
a chapter the owner did not choose. Beside the notes, at home, the library keeps its **wiki**:
concept pages and synthesis pages, both described at the end of this file.

**Language.** A note is written in the owner's language, the one *How it speaks* names in
`RESEARCHER.md` — in a strategy whose `AGENTS.md` names one language for its team, in that one —
with the source's own terms and quotations as written. Its file name, the frontmatter fields and
the headings the skills read — `## Why it is here`, `## What it changes` — and the label *Question
3* stay in English:
`audit` finds them by name.

## Paths and names

```
at home
  Knowledge/<Domain>/Author_Year_Title.md                    a paper
  Knowledge/<Domain>/Author_Year_Title/INDEX.md              a book's index
  Knowledge/<Domain>/Author_Year_Title/NN_Chapter_Title.md   one chapter read

in a strategy
  Bibliotheca/Papers/Author_Year_Title.md                    a paper
  Bibliotheca/Books/Author_Year_Title/INDEX.md               a book's index
  Bibliotheca/Books/Author_Year_Title/NN_Chapter_Title.md    one chapter read
```

`Author_Year_Title` is the template's name: the first author's surname — two or three surnames when
there are that many — the year, and the title's first words, joined by underscores, in the source's
own capitals: `Ilmanen_2011_Expected_Returns`, `DeMiguel_Garlappi_Uppal_2009_Optimal_Versus_Naive`.
`NN` is the chapter's number in the book's outline, two digits, so the folder sorts like the book;
`00` is front matter. A chapter file is named by the chapter's own title, the same way:
`03_The_Equity_Premium.md`; a long chapter title may be shortened to its first distinctive words,
to keep the path short.

`<Domain>` is a domain `RESEARCHER.md` lists, or one a read's plan added on the owner's go, its
words joined by underscores the same way, `Personal_Finance`; a domain folder already there keeps
its name. `Knowledge/INDEX.md` heads it as `RESEARCHER.md` spells it, or else by the folder's name
with underscores read as spaces: `## Personal Finance`.

A source with no author, such as a tool's README clipping, takes the organisation or the project
that published it as its author; one with no year printed takes `ND`, for *no date*, in the year's
place: `Grinold_Kahn_ND_Active_Portfolio_Management` for a copy that prints no year. Its
`citation` says *n.d.* and that no year is printed. Neither is guessed.

At home, a book folder is the only kind of subfolder a domain has, and its `INDEX.md` the only
per-folder index. A page or a transcript — in `Sources/` at home, `Bibliotheca/Notes/`
in a strategy — is a paper for these purposes; in a strategy its note goes in `Papers/`. In a
strategy the PDF sits beside its note, kept on this computer only; at home it stays in `Sources/`.
A clipping in markdown or plain text is saved with its note, and `read` says so in its plan.

## Frontmatter — the template's four fields, `tags`, and `sensitivity` when it is not open

```yaml
---
source: https://doi.org/10.1002/9781118467190
citation: Ilmanen, A. (2011). Expected Returns. Wiley. Link checked 2026-09-09.
local_copy: Sources/Books/Ilmanen_2011_Expected_Returns.pdf
read: 2026-09-09, chapters 3 and 4
tags: [expected-returns, risk-premia]
---
```

- `source` — where the work lives outside the repository: a DOI, a URL, a publisher. From the source
  itself — its title page, its header — or from the row in `BIBLIOGRAPHY.md`; never invented.
- `citation` — the reference, with the date the link was last checked.
- `local_copy` — the file read, by path inside this repository, or `none`. At home, the path under
  `Sources/`; in a strategy, the PDF beside the note. A scan read through its searchable copy names
  the copy, `<its name> (OCR).pdf`.
- `read` — the date, and what was read: the whole paper, the abstract, the chapters.
- `tags` — by the owner's tag policy in `RESEARCHER.md`. Optional in a strategy.
- `sensitivity` — only for a note on confidential material, which enters only on the owner's go:
  `internal`, `confidential` or `restricted`, as the owner says. A note without it is `open`.
  What is made to leave the computer — a deck, a shared page — names the claims it takes from a
  `confidential` or `restricted` note, and waits for the owner's go.

A chapter note carries the book's `source`, `citation` and `local_copy`; its `read` names the
chapter. Nothing else goes in the frontmatter: `audit` checks these fields.

## A chapter note

```markdown
# Expected Returns — 3. The equity premium

*Chapter 3, pages 45–71, from the extract.*

## Why it is here

Question 2 — *Does the equity premium vary predictably enough to time exposure?* The owner's reason,
one or two lines, in their words.

## <The chapter's first claim, stated as the source states it>

- Dense bullets and tables, in the source's own terms. Time-bound claims carry their date inline.
- Page references as `(p. 52)`, the extract's page markers: PDF pages, counted from the PDF's
  first page, not the numbers printed on the book's pages.

> **For question 2:** what this claim changes about the owner's question, in one to three sentences.
> This blockquote is the only part of the note that is the researcher's; everything above it is the
> source's.

## <The second claim>

…

> **For question 2:** …

## What it changes

- Three to seven bullets on what this chapter changes for the owner's question, measured against
  the question it was read for.
- One line on what it does not settle.
```

In a strategy the question is a claim: `## Why it is here` reads *Claim 2 of `OBJECTIVE.md` — its
text — and the owner's reason*; every blockquote reads **For claim 2:** and is about this strategy,
not about finance in general; `## What it changes` is measured against the claim. A note that does
not say what it changes for the strategy is a summary.

Four rules, the template's:

1. **The implication is a blockquote, always.** It is the only part that is ours, and it has to be
   visually separable from what the source said.
2. **A heading states the source's claim, never our verdict.** The verdict lives in the blockquote,
   where it can change when a result moves; a heading carrying a verdict rots silently.
3. **Contradictions stay visible.** When this chapter says the opposite of what an existing note
   claims, the older claim stays and gets a `> [!WARNING]` callout above it naming this note by
   link — `audit` reports a callout that links no note; when it says the opposite of what the owner
   believes, the blockquote says so.
4. **Never invent a URL or a page number.** A page is the extract's marker, a PDF page; where the
   book's printed numbers differ, its `INDEX.md` says by how much, once, checked against a printed
   page. A reference the chapter gives without a page is quoted without one.

**Where the text came from.** The provenance line says it: *from the extract*, as above; *from an
OCR copy*, when the source was a scan read through its searchable copy; and the pages whose table,
equation or figure was read from the page's image — *Chapter 3, pages 45–71, from the extract; the
equations on pages 52 and 60 from the page images.* A figure, a name or a formula from an OCR copy
is written only as the page's image shows it: OCR runs words together and misreads digits and
signs. What an image does not make clear is quoted as unclear, with its page, never guessed.

A figure the source reports — a return, a Sharpe ratio, a drawdown — is the source's, on its data
and its period, and the note says whose it is. It never enters a note, in a bullet or a blockquote,
as though it were the strategy's; the strategy's own figures live in its `FINDINGS_N.md` and
`RESULTS.md`.

Links to other notes are standard markdown links, relative, inside the same repository — never
across. In a strategy, a home note is named in prose. Match the voice of the notes already there.

## A paper note

The same shape. The provenance line names the whole paper, or the part read — *abstract and
section 4 only* is honest and allowed. The paper's own sections become the claim headings, and a
long paper may have many; a short one may have two. `## Why it is here` and `## What it changes`
stay.

A tool's or a project's documentation — a README, an `AGENTS.md`, API docs — is a paper too, with
these conventions: the author is the organisation, the year is the release read, `citation` names
the version and the commit or date read, `source` is written only when the link has been checked
and is `none` otherwise, a claim about the tool's behaviour carries its version inline, and the
note is filed under the domain the tool belongs to.

## A book's `INDEX.md`

```markdown
---
source: https://doi.org/10.1002/9781118467190
citation: Ilmanen, A. (2011). Expected Returns. Wiley. Link checked 2026-09-09.
local_copy: Sources/Books/Ilmanen_2011_Expected_Returns.pdf
read: 2026-09-09, chapters 3 and 4
tags: [expected-returns]
---

# Ilmanen (2011) — Expected Returns

Read for question 2 and question 3 — the owner's reason for the book, in their words.

| # | Chapter | Pages | Status | Question | Note |
| --- | --- | --- | --- | --- | --- |
| 1 | Introduction | 1–24 | skipped | | |
| 2 | Whetting the appetite | 25–44 | skimmed | Q2 | a survey of the book's own claims; nothing chapter 3 does not carry |
| 3 | The equity premium | 45–71 | read | Q2 | [03_The_Equity_Premium.md](03_The_Equity_Premium.md) |
| 4 | … | 72–98 | to come | Q3 | |

## What this book does not settle

One to three lines, written after the chapters read; revised as more are.
```

Status vocabulary, so it means the same in every book: **read** — a note exists; **skimmed** — the
extract was read, no note, one line in the Note column says what the chapter holds and why it was
passed over; **skipped** — not read, by the owner's choice, title and pages only; **to come** —
chosen but left for a later run. In a strategy the Question column holds the claim — *C2* — and
may be headed *Claim*; an optional *Book* column after *#* holds the printed chapter number when it
differs from the outline position. `read` in the frontmatter names the latest run that touched the
book. The Pages column holds PDF pages, as the extract's markers do; when the book's printed
numbers differ, one line above the table says by how much.

## What the indexes show

At home, `Knowledge/INDEX.md`, under each domain: *Concepts* first — one line per concept or
synthesis page, its title and one-line definition — then *Sources*: one line per paper; one line
per book, linking its `INDEX.md` and saying which chapters were read of how many; beneath it, one
indented line per chapter read.

```markdown
## Finance

### Concepts

- [Position sizing rules](Finance/Position_Sizing_Rules.md) — how a signal becomes a weight, and
  which rules keep the signal's Sharpe ratio
- [Sharpe ratio estimation error](Finance/Sharpe_Ratio_Estimation_Error.md) — how wide the band on
  a measured Sharpe ratio is, and what that does to judging a rule

### Sources

- [Ilmanen (2011) — Expected Returns](Finance/Ilmanen_2011_Expected_Returns/INDEX.md) — read for
  Q2 and Q3: chapters 3 and 4 of 12
  - [3. The equity premium](Finance/Ilmanen_2011_Expected_Returns/03_The_Equity_Premium.md) — the
    sentence that says what the chapter settles
- [Harvey & Liu (2015) — Backtesting](Finance/Harvey_Liu_2015_Backtesting.md) — the sentence that
  says what the paper settles
```

In a strategy, `Bibliotheca/BIBLIOGRAPHY.md` is curated by hand and is not rebuilt. A note adds one
row under the part the source bears on — or, where the source was already listed as a lead, keeps
its row and loses its *No note yet* — with what it bears on, the claim, and the link:

```markdown
| Ilmanen (2011) — *Expected Returns* | the size and cyclicality of the equity premium, claim 2. Chapters 3 and 4 read: [note](Books/Ilmanen_2011_Expected_Returns/INDEX.md) |
```

## Carrying a home note into a strategy

When the home library already holds a note on a source the strategy needs, the PDF is not read
twice. The source's part travels — the claim headings and their bullets, `source` and `citation`;
`local_copy` becomes the strategy's copy or `none`; `read` keeps the date and what was read, and
says *from the researcher's library*. Everything that is the owner's is written anew, for this
strategy's claims: `## Why it is here`, every blockquote, `## What it changes`. No link points home.

## The concept page — the wiki

A source note records what one source said. A concept page records what the library knows about
one idea, across sources — the small, specific page a question lands on. It lives in the domain
folder beside the source notes, named by the idea in the same style — `Position_Sizing_Rules.md`,
`Sharpe_Ratio_Estimation_Error.md` — and `read` creates and updates it as chapters come in. Never
from memory, never by hand, never for a passing mention: a page exists when a chapter argues the
idea in the service of one of the owner's questions, or when a note already touches it. Three to
eight pages touched per chapter is usual. In a strategy there are none.

```yaml
---
type: concept
updated: 2026-09-11
sources:
  - Paleologo_2021_Advanced_Portfolio_Management/10_Use_Effective_Heuristics_for_Alpha_Sizing.md
tags: [position-sizing]
---
```

```markdown
# Position sizing rules

One paragraph: what the idea is, in the sources' own terms, as the library holds it today.

## What the sources say

- One claim in one or two lines, then where it comes from — the chapter note and the page
  ([Paleologo 2021, ch. 6, p. 93](Paleologo_2021_Advanced_Portfolio_Management/10_Use_Effective_Heuristics_for_Alpha_Sizing.md)).
- The next claim, from the same source or another, the same way.

> [!WARNING]
> Where two sources disagree, both claims stay, and this callout names the two notes.

## For the owner's questions

> **Question 1:** what the idea, as the library holds it today, says to the question — and what
> would settle it.

## Open

- What the library does not yet hold on this idea, one line per gap, each a lead for `Sources/`.
```

Every claim on a concept page cites a source note and its page; a concept page never cites a PDF
or an extract. `read` writes concept pages; `audit` lints them; `query` reads them first.

## The synthesis page

A `query` whose answer drew on three or more notes may be kept, on the owner's go, as a synthesis
page in the domain folder: `type: synthesis`, `updated`, `sources` and `tags` in the frontmatter;
the question as its title; the answer as its body, every claim linked to the note or the concept
page it rests on; `## Open` at the end. A synthesis cites notes and concept pages; a note never
cites a synthesis. In a strategy the synthesis is `OBJECTIVE.md`, which `objective` drafts on the
owner's go.
