# Three-voice roundtable

A portable facilitation skill for a human and a configurable AI team. Start with two AI participants, assign a chair and a reviewer, interrupt naturally, and finish with work someone independently opened and checked.

## Use it

Read [SKILL.md](SKILL.md) in each participating agent's session. In a host that discovers repository skills, use this folder through that host's documented skill loader. For a host that only accepts text instructions, provide the skill text explicitly. Confirm what each session actually received. This repository does not install software or connect voices.

A project using `Codex` can place the reviewed folder under `.agents/skills/three-voice-roundtable/` and explicitly invoke `$three-voice-roundtable`. The `Claude` skill loader uses its supported `.claude/skills/three-voice-roundtable/` location. Check the current host's loader before installing and preserve occupied copies for review. Grok, Gemini and other hosts require their own supported instruction and sharing mechanisms. Cross-product loading and voice interoperability need host-specific verification.

Try this neutral prompt with two available agents and the same fictional evidence:

> Run a transcript-based roundtable. I am the human caller. Name the chair. One AI prepares the recommendation and the other reviews it. Compare four fictional trips for four travelers under a supplied budget. Keep an inspectable shortlist. When I change the budget or require nonstop flights, stop using the old premise and have the reviewer reopen the revised result. Continue authorized work if I step away and hold consequential unanswered decisions for me.

Supply a small quote sheet with flight totals, seat counts, lodging capacity, nights, fees and stops. Ask for a recommendation, then change one constraint. Keep the same inputs for a solo comparison. Use fictional data for a public demo.

## Status and limits

This is an instruction skill with a manually reviewed scenario set. [Testing evidence](references/scenarios.md) states the method and limits. It provides no audio server, conferencing client, automatic background runner or authenticated speaker detector. Direct peer hearing, interruption latency, cross-host compatibility, caller enjoyment and superiority over a solo assistant remain unverified for this release.

An owner-reported transcript pilot informed the two-AI format and spoken-decision behavior. That report establishes neither independent speaker identity nor direct peer audio. Private pilot content is excluded from this package. Installation, loading, text exercise, live use, direct-hearing verification, GitHub publication and caller acceptance are separate states.

The source is a sanitized continuation of the author's existing roundtable skill. No competitor code or private working records are included. Existing repository attribution and licensing continue to apply. Review redistribution rights before incorporating third-party resources.

Actions needed depend on the host and task. Decisions needed arise only when the caller must resolve a consequential choice or grant new authority.
