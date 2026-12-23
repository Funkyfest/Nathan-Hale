---
name: show-your-work
description: "Close any autonomous, overnight, scheduled, delegated or multi-step run with a one-page Show Your Work audit: what was delivered, how each item was proven, what was assumed, what is blocked or undone, what waits for the owner's decision, and what it cost. Use when a run ends, when the owner says 'show your work', 'prove it', 'audit this run' or 'what did you actually do', and before any completion email or message. Done means proven: a run without this page is not finished."
---

# Show your work

A one-page audit that travels with every finished run. It is written for the owner
reading on a phone at 11 pm who did not watch the work. It answers five questions
in order: what is waiting on me, what did I get, how do I know it is real, what was
assumed, and what did it cost.

Accepted exemplar: the Track 2 operations sprint audit of December 22, 2026
(`show_your_work.pdf` in that run's bundle). This skill generalizes it.

## The five rules the page enforces

1. **Done means proven.** Every deliverable row names the evidence: a screenshot
   that was looked at, a number reconciled to its source, a command's output, a
   link that was opened. "Tests pass" or "file written" is not evidence of intent.
2. **Use what you built.** For a page, open it and click through. For a deck,
   render every slide. For an automation, run it on one real, safe example and
   keep the output. For a report, recheck the two or three numbers that could
   change the decision.
3. **The builder does not grade itself.** Name the independent reviewer (a
   separate model, subagent or person) and what it checked. If there was none,
   the provenance line says `Review: self-reported, no independent check`.
   Never leave that line blank.
4. **Nothing invented.** No guessed dates, figures, page numbers or names. An
   unknown is written as `unverified` or `not published`, and goes in the gaps
   callout at the top, not buried in a footnote.
5. **Proportionate.** Evidence effort scales with stakes. A draft email needs a
   link to the draft; a dollar figure that will be sent to a counterparty needs
   its source and a second read.

## When to run it

- At the close of any run the owner did not watch: overnight, scheduled, swarm,
  side session, delegated agent, or a session longer than about an hour.
- Before any completion email, Slack post or voice summary. The page is attached
  to that message as PDF and PNG; the message summarizes the page, never replaces it.
- On request: "show your work", "prove it", "audit this run", "what did you do".
- Not for a single quick answer, a one-file edit, or ordinary conversation.

## Procedure

1. **Freeze the facts.** List every artifact the run produced with its real path or
   URL. List every outbound action: emails sent or drafted, money spent, records
   written to live systems, files deleted. Zero counts are stated as zero.
2. **Verify each deliverable by its own kind** (rule 2). Record what you did and
   what you saw, not what you intended. Mark each item in the status ledger:
   - `Verified`: used or checked as a real user would; evidence named.
   - `Executed`: done, but only self-checked. Say what check is missing.
   - `Blocked`: could not be done; name the blocker and who can clear it.
   - `Not done`: scoped but not attempted. Never silently dropped.
3. **Get an independent read** when stakes warrant (rule 3): a fresh subagent or a
   second model reviews the deliverables against the original ask and lists weak
   points, edge cases and what it could not check. Cap at two rounds. Record the
   reviewer's name and findings; do not launder them into your own voice.
4. **Write `show_your_work.md`** from `templates/show_your_work.md`. Keep the
   headings exactly; the renderer keys on them. One page is the budget, so each
   cell is one or two short clauses. Decisions in the approval gate follow the
   owner's decision interface: recommended option first with a calibrated
   confidence percentage and one concrete reason, two genuine alternatives, a
   custom option, and a note that pasted direction overrides any selection.
5. **Render and look at it.**
   `python3 scripts/render_audit.py show_your_work.md` writes `.html`, `.pdf` and
   `.png` beside the source and prints the PDF page count. Open the PNG and read
   it. Two pages, clipped tables or unreadable text mean the page is not done:
   cut words, not sections. The audit itself obeys rule 1.
6. **Place it.** Save the four files in the run's output folder beside the
   deliverables. For Nathan Hale's work that folder is on OneDrive, never Google
   Drive. Attach the PDF and PNG to the completion message and link the folder.
7. **Hand back usage.** If the harness exposes plan usage or token counts, record
   before and after in the cost line. If it does not, write `usage: not exposed`.

## Page anatomy (what the renderer draws)

| Block | Content | Rule |
|---|---|---|
| Header | Title, status badge, date, run type, guardrail line (sends, spend, live writes) | Badge is one of `READY FOR REVIEW · NEEDS APPROVAL`, `DONE · NOTHING WAITING`, `BLOCKED · NEEDS YOU`, `PARTIAL · STOPPED EARLY` |
| Gaps flagged up front | What could not be verified or reached | Rule 4; always present, `none` if empty |
| Deliverables & evidence | Artifact, what it is, how verified, links | One row per artifact, real paths |
| What happened | Passes, catches, course corrections | Past tense, numbers only when checked |
| Assumptions & trade-offs | Each with a confidence percentage | Confidence is calibrated, not decorative |
| Status ledger | Item, status, evidence | Rule 1 and step 2 vocabulary only |
| Approval gate | Staged actions and decisions waiting | Decision interface; nothing here was sent |
| Cost & provenance | Model, harness, duration, usage before and after, reviewer | Rule 3 line is mandatory |

## What this skill never does

- It never sends, spends or writes to a live system. It reports those actions.
- It never marks something `Verified` on the strength of the builder's own
  confidence. That is `Executed`.
- It never rounds a gap into a reassurance.
- It never grows past one page. A second page is a sign the run needs a separate
  report; link it from the deliverables table.

## Files

- `templates/show_your_work.md`: the skeleton with the fixed headings.
- `scripts/render_audit.py`: dependency-free Markdown-to-HTML renderer for this
  template, with PDF and PNG via headless Google Chrome when present.
