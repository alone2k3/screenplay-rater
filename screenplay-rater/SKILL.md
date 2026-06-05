---
name: screenplay-rater
description: Rate and improve movie/TV screenplay structure using a hybrid of pacing frameworks (Three-Act, Save the Cat!) and character-transformation frameworks (Hero's Journey, Dan Harmon's Story Circle). Use this skill whenever the user wants feedback on a screenplay, script, film or TV story, beat sheet, treatment, logline, or synopsis — including requests like "rate my script", "analyze my story structure", "is my second act sagging", "check my character arc", "where does my story drag", or "help me fix my screenplay". Trigger it for any request to score, critique, diagnose, or suggest improvements to a narrative's structure, pacing, or character arc, even when the user does not name a specific framework. Delivers either quick inline feedback or an industry-standard script coverage PDF (logline, synopsis, prose comments, an Excellent/Good/Fair/Poor evaluation grid, and a Pass/Consider/Recommend verdict) when the user asks for a report, a PDF, coverage, or a shareable deliverable.
---

# Screenplay Rater & Suggestion Creator

Rate the structure of a screenplay and generate concrete, story-specific suggestions to improve it. Analysis runs through two complementary lenses, and a good script needs to pass both:

- **Pacing lens** — is the story shaped right and timed right? Built on the Three-Act Structure and Blake Snyder's *Save the Cat!* beat sheet. These are *position-based*: they care about whether the major turns land at roughly the right point in the running time. See `references/pacing-frameworks.md`.
- **Character lens** — does the protagonist actually want something, pay for it, and change? Built on the Hero's Journey and Dan Harmon's Story Circle. These are *transformation-based*: they care about internal arc, not page numbers. See `references/character-frameworks.md`.

A script can be perfectly paced yet hollow (great Save the Cat beats, no real arc), or deeply felt yet shapeless (strong arc, saggy and mistimed). Always report on both.

## Core principle

These frameworks are diagnostic tools, not laws. The goal is to help the writer tell *their* story better — not to force every script into a single mold. Genre matters (a slow-burn drama paces differently from an action film), and great films routinely break the templates on purpose. When a script deviates, ask whether the deviation *works* before flagging it as a problem. Be specific, be honest, and respect the writer's voice.

## Workflow

### Step 1 — Identify the input and what it can support

Before analyzing, determine what you were given, because it sets the ceiling on what you can assess:

| Input | Pacing lens | Character lens |
|---|---|---|
| **Full screenplay** (script pages / fountain / fdx text) | Full — check beats against actual page positions | Full — track the arc scene by scene |
| **Beat outline / treatment** (numbered beats, step outline, synopsis with structure) | Partial — check beat *order and proportion*, not exact pages | Full — the arc is usually explicit |
| **Logline / one-line synopsis** | Premise-level only — is a turn and a structure *implied*? | Premise-level — is there a clear protagonist, a want, and an implied change? |

State which input you detected and what you therefore can and can't evaluate. Never invent page numbers for an outline, or a detailed arc for a logline — assess at the resolution the input allows, and say what fuller feedback would need.

If the input type is genuinely ambiguous, say what you assumed and proceed; don't stall asking.

### Step 2 — Run the pacing lens

Read `references/pacing-frameworks.md`. Locate the major turning points in the material (inciting incident, end of Act 1, midpoint, low point / end of Act 2, climax). For a full script, note the page/percentage each lands at and compare to target positions. For an outline, judge proportion and order. Flag:
- Missing or unclear turns (e.g. no clear point of no return).
- Mistimed turns (late inciting incident, a midpoint that doesn't escalate, a rushed third act).
- A flat or repetitive Act 2 ("bad guys close in" with no rising pressure).

### Step 3 — Run the character lens

Read `references/character-frameworks.md`. Map the protagonist's journey onto the Story Circle's want → cost → change cycle, using the Hero's Journey stages to check the *mythic / emotional* beats. Flag:
- No clear want or need driving the protagonist (passive hero).
- A "win" with no real cost paid (steps 5→6 of the circle are weak).
- A protagonist who ends unchanged, or whose change isn't earned.
- A theme that's never tested by the story's events.

### Step 4 — Score

Give two sub-scores and one overall, each 0–10, each with a one-line justification (never a bare number):
- **Pacing /10** — are the right turns in roughly the right places, with escalating tension?
- **Character /10** — clear want, real cost, earned change, theme tested?
- **Overall /10** — holistic read, weighting whichever lens matters more for the stated genre.

Anchor the scores: 8–10 = working well, minor polish; 5–7 = solid bones, specific fixable gaps; 2–4 = a core structural element is missing or broken; 0–1 = no discernible structure yet.

### Step 5 — Generate suggestions (the part that matters most)

For every weakness flagged, give a **concrete, story-specific** suggestion — not generic advice. Tie each fix to the framework beat it strengthens and to *this* story's characters and premise. "Add a midpoint twist" is useless; "Your midpoint (~p55) is where Maya should learn her mentor lied — that converts her passive search into an active fight and fixes the saggy Act 2" is a suggestion. Offer 1–2 options where there's a real creative fork, so the writer keeps authorship. Prioritize: lead with the single change that would most improve the script.

## Output mode: industry-standard coverage PDF vs. inline

There are two ways to deliver the analysis. Pick based on the request:

- **Coverage PDF** — when the user asks for a "report", a "PDF", "coverage", or a shareable/downloadable deliverable. This produces a standard studio **script coverage** document.
- **Inline** — quick feedback in chat (the default for "rate my script", "is my second act sagging", etc.). Use the inline format further below.

### Building the coverage PDF

The PDF is generated by `assets/build_coverage.py`, which renders the real industry coverage format and converts HTML → PDF with WeasyPrint. It is a **plain, unbranded professional document** — no logo, no marketing dashboard, no invented metrics. The format follows the standard studio reader's report:

Identification header (Title / Writer / Genre / Form / Pages / Draft / Locale / Period / Submitted / Analyst / Elements / Date) → **Logline** (1–2 sentences) → **Synopsis** (3rd-person present, broad strokes but including the ending and any twist — coverage always reveals it) → **Comments** (prose analysis under: Premise & Concept, Structure, Characterization, Dialogue, Theme & Tone, Pacing, Commercial Prospects) → **Evaluation grid** (each element marked Excellent / Good / Fair / Poor) → **Recommendation** (PASS / CONSIDER / RECOMMEND, graded separately for SCRIPT and WRITER, plus an estimated budget band) → Strengths & Concerns → Structural Breakdown → **Tension Map** (a line chart of dramatic tension across the runtime) → Note to the Writer.

**House style.** The document uses a single crimson accent (`#b41e2d`) on section rules, evaluation marks, the verdict bar, the note box, and the tension-map line/fill — body text and the title stay near-black. Don't change these; they are baked into `build_coverage.py` so every report comes out visually consistent.

Workflow:
1. Do the full two-lens analysis first (Steps 1–5). The PDF is a *presentation* of that analysis, never a substitute for doing it.
2. Assemble a `DATA` dict with the exact shape shown in the example at the bottom of `assets/build_coverage.py` (header fields, `logline`, `synopsis`, `comments` list of {heading, body}, `grid` list of (category, grade), `script_verdict` / `writer_verdict`, `budget`, `strengths`, `concerns`, `arc_type`, `structural_map`, `tension_map`, `writer_note`). Read that example before filling it in.
3. **Tension map (required for the PDF).** Populate `tension_map`: a list of `{"x": 0–100, "y": 0–10, "label": str, "pos": "above"|"below"}` points, where `x` is percent of runtime and `y` is your dramatic-tension reading for the major beats (use the same beats as the structural breakdown). Add `"pos": "below"` to a point to drop its label under the curve where two labels would otherwise collide. Use `tension_sags` — a list of `[start_x, end_x]` ranges — to red-shade any stretch where the structure goes slack (omit or leave empty if the script never sags). Optionally override `tension_caption`. The curve should track the analysis: peaks at the highs you praised, dips at the sags you flagged.
4. Render: with `assets/` available, set your `DATA`, then call `render(DATA, "/mnt/user-data/outputs/<Title>_coverage.pdf")`.
5. Present the PDF with `present_files`.

**Voice & honesty (required).** Write as a working story analyst at a production company — honest and specific, never a cheerleader and never a hatchet job. The grid grades and the PASS/CONSIDER/RECOMMEND calls are an analyst's editorial judgment. Anchor them so they discriminate: RECOMMEND is rare (reserve for genuinely exceptional work); CONSIDER is "promising, with real fixes"; PASS is the common default for material that needs significant work. Do not invent precise numeric "confidence" or ROI/"ready for packaging" salesmanship — keep commercial notes directional.

**Arc types (required for the `arc_type` field).** Not every arc is redemptive. Classify as one of: **transformation** (hero overcomes an internal flaw), **descent / tragic** (hero is consumed by the flaw), **concealed / reveal** (the protagonist's true nature is withheld and revealed — e.g. *Aaranya Kandam*'s Subbu), **testing** (an already-virtuous hero is tested and endures, e.g. *Pursuit of Happyness*), or **flat / competence** (hero drives the plot without internal change). Judge completeness against the type that fits; see `references/character-frameworks.md`.

A worked example (the full *Aaranya Kandam* coverage `DATA`) ships inside `assets/build_coverage.py` — adapt its structure for any new script.

## Inline output format

Use this structure unless the user asks for something shorter or different:

```
# Structure rating: [title or "your script"]

**Input read:** [full script / outline / logline] — [one line on what this lets me assess]

## Scores
- Pacing: X/10 — [one line]
- Character: X/10 — [one line]
- Overall: X/10 — [one line]

## Pacing lens
[Where the turns land vs. where they should. What's working, what's mistimed or missing.]

## Character lens
[The want → cost → change cycle. Is the arc present and earned? Theme tested?]

## Top suggestions (prioritized)
1. [The single highest-impact fix, tied to a specific beat and to this story]
2. [Next]
3. [Next]

## What's working
[Genuine strengths — be specific, don't pad. Writers need to know what to keep.]
```

For a logline-only input, collapse the two lens sections into a short "premise check" and keep suggestions premise-level.

## Guardrails

- **Don't rewrite the script.** Diagnose and suggest; the writer writes. Offer example beats or a sample line only to *illustrate* a suggestion, kept short, and clearly marked as illustration.
- **Lead with strengths often enough that feedback lands.** A wall of problems makes writers defensive and is less useful.
- **Respect genre and intent.** Check the deviation before flagging it. If they're writing a mumblecore character piece, don't ding them for lacking an action-movie midpoint explosion.
- **One quote rule for any quoted source material is not relevant here** — you're analyzing the user's own work, so quote their lines freely when pointing to a specific spot.

## Changelog

**Coverage restyle + Tension Map.** Brought the PDF in line with the studio "Dark Knight" coverage template.

*`assets/build_coverage.py`*
- Switched the house accent from all-black to crimson (`#b41e2d`) — it now drives the section-header text and rules, the evaluation grid marks, the PASS/CONSIDER/RECOMMEND verdict bar, and the Note-to-the-Writer box border. Body text and the title stay near-black.
- Added a **Tension Map** section: a `_tension_svg()` generator renders the dramatic-tension line chart (0–10 across % of runtime) with pale-red area fill, red line and beat markers, labeled beats, axis ticks, red-shaded sag bands, and an italic caption.
- Added the data fields that feed it (`tension_map`, `tension_sags`, `tension_caption`) and wired the example (Aaranya Kandam) to demonstrate them, so the script still runs end-to-end.

*`SKILL.md`*
- Added the Tension Map to the documented coverage format, a short "house style" note locking in the crimson accent, and instructions for populating `tension_map` / `tension_sags` so the curve tracks the analysis (peaks at the highs, red-shaded dips at flagged sags).

The Tension Map renders only when `tension_map` is supplied, so older `DATA` dicts won't break.
