#!/usr/bin/env python3
"""
Script Coverage report generator — industry-standard ("Hollywood") format.

Structure follows the standard studio reader's report:
  Identification header -> Logline -> Synopsis -> Comments (prose analysis) ->
  Rating grid (Excellent/Good/Fair/Poor) -> Recommendation (Pass/Consider/Recommend,
  for SCRIPT and WRITER) -> Structural breakdown -> Note to the writer.

Plain professional document. No logo, no marketing dashboard, no invented metrics.
Grades are an analyst's editorial judgment; the synopsis is 3rd-person present and
includes the ending/twist (coverage always reveals it). Write as a working story
analyst at a production company — honest and specific, never a cheerleader.

Usage: fill a DATA dict (shape shown at the bottom), then render(DATA, out_pdf).
"""
import os, html
import weasyprint

GRADES = ["Excellent", "Good", "Fair", "Poor"]

# House accent. The coverage style uses a single crimson accent on section
# rules, grid marks, the verdict bar, the note box, and the tension map.
ACCENT = "#b41e2d"        # headers / rules / marks / verdict / note border
ACCENT_LINE = "#a8101f"   # tension-map line (slightly deeper)
ACCENT_FILL = "#f4e6e7"   # tension-map area fill (pale tint)
ACCENT_SAG = "rgba(180,30,45,0.16)"  # red-shaded sag bands
INK = "#16130f"           # body ink / title
MUTE = "#9a958e"          # muted gray (axis ticks, captions)


def _esc(s):
    return html.escape(str(s))


def _tension_svg(points, sags=None, width=720, height=300):
    """Render the dramatic-tension line chart as an inline SVG.

    points: list of {"x": 0-100 (% runtime), "y": 0-10 (tension),
                     "label": str|None, "pos": "above"|"below" (default "above")}
    sags:   list of [x0, x1] ranges (% runtime) to shade red where the
            structure goes slack.
    """
    sags = sags or []
    L, R, T, B = 46, 18, 24, 30
    pw, ph = width - L - R, height - T - B

    def px(x):
        return L + (x / 100.0) * pw

    def py(y):
        return T + (1 - y / 10.0) * ph

    pts = sorted(points, key=lambda p: p["x"])
    if not pts:
        return ""

    # grid + axes
    g = [f'<rect x="0" y="0" width="{width}" height="{height}" fill="#fcfafa"/>']
    for yv in range(0, 11, 2):
        y = py(yv)
        g.append(f'<line x1="{L}" y1="{y:.1f}" x2="{width-R}" y2="{y:.1f}" '
                 f'stroke="#e9e2da" stroke-width="1"/>')
        g.append(f'<text x="{L-7}" y="{y+3:.1f}" text-anchor="end" '
                 f'font-family="Helvetica,Arial,sans-serif" font-size="7.5" fill="{MUTE}">{yv}</text>')
    for xv in (0, 25, 50, 75, 100):
        x = px(xv)
        g.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{T+ph:.1f}" '
                 f'stroke="#efe9e1" stroke-width="1" stroke-dasharray="2,3"/>')
        g.append(f'<text x="{x:.1f}" y="{T+ph+13:.1f}" text-anchor="middle" '
                 f'font-family="Helvetica,Arial,sans-serif" font-size="7.5" fill="{MUTE}">{xv}%</text>')

    # red-shaded sag bands
    for s in sags:
        x0, x1 = px(s[0]), px(s[1])
        g.append(f'<rect x="{x0:.1f}" y="{T}" width="{x1-x0:.1f}" height="{ph:.1f}" '
                 f'fill="{ACCENT_SAG}"/>')

    # area fill + line
    line_pts = " ".join(f"{px(p['x']):.1f},{py(p['y']):.1f}" for p in pts)
    area = (f"{px(pts[0]['x']):.1f},{py(0):.1f} " + line_pts +
            f" {px(pts[-1]['x']):.1f},{py(0):.1f}")
    g.append(f'<polygon points="{area}" fill="{ACCENT_FILL}"/>')
    g.append(f'<polyline points="{line_pts}" fill="none" stroke="{ACCENT_LINE}" '
             f'stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>')

    # markers + labels
    for p in pts:
        cx, cy = px(p["x"]), py(p["y"])
        g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.6" fill="{ACCENT_LINE}"/>')
        lbl = p.get("label")
        if lbl:
            below = p.get("pos") == "below"
            ty = cy + 14 if below else cy - 8
            anchor = "middle"
            tx = cx
            if p["x"] <= 4:
                anchor, tx = "start", cx - 2
            elif p["x"] >= 96:
                anchor, tx = "end", cx + 2
            g.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" '
                     f'font-family="Helvetica,Arial,sans-serif" font-size="7.5" '
                     f'font-weight="700" fill="{ACCENT}">{_esc(lbl)}</text>')

    return (f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
            f'style="width:100%;height:auto;">' + "".join(g) + "</svg>")


def _para(text):
    # split on blank lines into paragraphs
    blocks = [b.strip() for b in str(text).split("\n\n") if b.strip()]
    return "".join(f"<p>{_esc(b)}</p>" for b in blocks)


def _grid_rows(grid):
    rows = ""
    for cat, grade in grid:
        cells = ""
        for g in GRADES:
            mark = "●" if g == grade else ""
            cells += f'<td class="mark">{mark}</td>'
        rows += f'<tr><td class="cat">{_esc(cat)}</td>{cells}</tr>'
    return rows


def _comment_blocks(comments):
    out = ""
    for c in comments:
        out += f'<h3>{_esc(c["heading"])}</h3>{_para(c["body"])}'
    return out


def _struct_rows(rows):
    out = ""
    for r in rows:
        out += f'<tr><td class="sp">{_esc(r["page"])}</td><td class="sb">{_esc(r["beat"])}</td><td class="sn">{_esc(r["note"])}</td></tr>'
    return out


def render(d, out_pdf):
    ident = [
        ("TITLE", d["title"]), ("WRITER", d["writer"]),
        ("GENRE", d["genre"]), ("FORM", d["form"]),
        ("PAGES", d["pages"]), ("DRAFT", d.get("draft", "—")),
        ("LOCALE", d.get("locale", "—")), ("PERIOD", d.get("period", "—")),
        ("SUBMITTED", d.get("submitted_by", "—")), ("ANALYST", d.get("analyst", "—")),
        ("ELEMENTS", d.get("elements", "None attached")), ("DATE", d["date"]),
    ]
    ident_html = "".join(
        f'<div class="idrow"><span class="k">{_esc(k)}</span><span class="v">{_esc(v)}</span></div>'
        for k, v in ident)

    strengths = "".join(f"<li>{_esc(s)}</li>" for s in d["strengths"])
    concerns = "".join(f"<li>{_esc(s)}</li>" for s in d["concerns"])

    sv = d["script_verdict"].upper()
    wv = d["writer_verdict"].upper()

    def verdict_scale(active):
        cells = ""
        for opt in ["PASS", "CONSIDER", "RECOMMEND"]:
            cls = "vopt on" if opt == active else "vopt"
            cells += f'<span class="{cls}">{opt}</span>'
        return cells

    css = """
    @page { size: Letter; margin: 1in 1in 0.9in 1in;
      @bottom-left { content: "SCRIPT COVERAGE — CONFIDENTIAL"; font-family:'Courier New',monospace; font-size:7pt; color:#9a958e; letter-spacing:.5px; }
      @bottom-right { content: counter(page) " / " counter(pages); font-family:'Courier New',monospace; font-size:7pt; color:#9a958e; }
    }
    * { box-sizing:border-box; }
    body { font-family: Georgia,'Times New Roman',serif; color:#16130f; font-size:10.5pt; line-height:1.55; margin:0; }
    .doc-label { font-family:'Courier New',monospace; font-size:8pt; letter-spacing:3px; color:#6b665f; text-transform:uppercase; }
    h1.title { font-family:'Courier New',monospace; font-size:19pt; font-weight:700; letter-spacing:1px; margin:2px 0 14px; text-transform:uppercase; }
    .topbar { border-bottom:2px solid #16130f; padding-bottom:8px; margin-bottom:14px; }

    .ident { border:1px solid #cdc7be; background:#faf8f4; padding:10px 14px; margin-bottom:18px;
             display:grid; grid-template-columns:1fr 1fr; gap:1px 26px; }
    .idrow { display:flex; gap:8px; border-bottom:1px dotted #ddd6cb; padding:3px 0; }
    .idrow .k { font-family:'Courier New',monospace; font-size:7.5pt; letter-spacing:1px; color:#8a847b; width:74px; flex:none; padding-top:2px; }
    .idrow .v { font-size:9.5pt; }

    h2.sec { font-family:Helvetica,Arial,sans-serif; font-size:9.5pt; font-weight:700; letter-spacing:2.5px;
             text-transform:uppercase; color:#b41e2d; border-bottom:1px solid #b41e2d; padding-bottom:4px; margin:20px 0 9px; }
    h3 { font-family:Helvetica,Arial,sans-serif; font-size:9.5pt; font-weight:700; letter-spacing:.4px; color:#3a342c; margin:13px 0 3px; }
    p { margin:0 0 8px; text-align:justify; }
    .logline { font-size:12pt; font-style:italic; line-height:1.5; color:#16130f; border-left:2px solid #b41e2d; padding-left:14px; margin:2px 0 4px; }

    table.grid { width:100%; border-collapse:collapse; margin:6px 0 4px; font-family:Helvetica,Arial,sans-serif; }
    table.grid th { font-size:7.5pt; letter-spacing:1px; text-transform:uppercase; color:#6b665f; font-weight:700;
                    border-bottom:1.5px solid #b41e2d; padding:6px 4px; text-align:center; }
    table.grid th.lab { text-align:left; }
    table.grid td { border-bottom:1px solid #e6e0d6; padding:6px 4px; font-size:9pt; }
    table.grid td.cat { font-family:Georgia,serif; color:#16130f; }
    table.grid td.mark { text-align:center; font-size:12pt; color:#b41e2d; width:80px; }

    .verdict { display:flex; gap:26px; border:2px solid #b41e2d; padding:13px 18px; margin:10px 0 4px; }
    .verdict .vt { font-family:'Courier New',monospace; font-size:8pt; letter-spacing:2px; color:#6b665f; margin-bottom:5px; }
    .vopt { font-family:Helvetica,Arial,sans-serif; font-size:9pt; letter-spacing:1px; color:#c2bcb2; margin-right:12px; font-weight:700; }
    .vopt.on { color:#b41e2d; border-bottom:2px solid #b41e2d; padding-bottom:1px; }

    .cols { display:flex; gap:26px; }
    .cols > div { flex:1; }
    ul { margin:2px 0 8px; padding-left:18px; }
    li { margin:2px 0; }
    table.struct { width:100%; border-collapse:collapse; font-family:'Courier New',monospace; font-size:8.2pt; }
    table.struct td { border-bottom:1px solid #eee7dc; padding:4px 6px; vertical-align:top; }
    table.struct td.sp { color:#8a847b; width:48px; }
    table.struct td.sb { font-weight:700; width:150px; color:#16130f; }
    table.struct td.sn { font-family:Georgia,serif; color:#3a342c; }
    .note { background:#faf8f4; border:1px solid #cdc7be; border-left:3px solid #b41e2d; padding:11px 15px; margin:8px 0; }
    .note .nt { font-family:Helvetica,Arial,sans-serif; font-size:8pt; letter-spacing:1.5px; text-transform:uppercase; color:#6b665f; margin-bottom:4px; }
    .meta-note { font-size:8pt; color:#9a958e; font-style:italic; margin-top:6px; }
    .tension { border:1px solid #ece5db; background:#fcfafa; padding:10px 12px 4px; margin:6px 0 4px; }
    .tension-cap { font-size:8pt; color:#9a958e; font-style:italic; margin:6px 2px 2px; line-height:1.45; }
    """

    tension_section = ""
    if d.get("tension_map"):
        cap = d.get("tension_caption",
                    "Dramatic tension (0–10) across the runtime. Peaks are the film's highs; "
                    "troughs are breathers when intentional and sags when not. Red-shaded dips "
                    "mark where the structure goes slack and the audience is given nothing to lean on.")
        svg = _tension_svg(d["tension_map"], d.get("tension_sags"))
        tension_section = (
            '<h2 class="sec">Tension Map</h2>'
            f'<div class="tension">{svg}</div>'
            f'<div class="tension-cap">{_esc(cap)}</div>'
        )

    body = f"""
    <div class="topbar">
      <div class="doc-label">Script Coverage · Story Department</div>
      <h1 class="title">{_esc(d['title'])}</h1>
    </div>

    <div class="ident">{ident_html}</div>

    <h2 class="sec">Logline</h2>
    <div class="logline">{_esc(d['logline'])}</div>

    <h2 class="sec">Synopsis</h2>
    {_para(d['synopsis'])}

    <h2 class="sec">Comments</h2>
    {_comment_blocks(d['comments'])}

    <h2 class="sec">Evaluation</h2>
    <table class="grid">
      <thead><tr><th class="lab">Element</th><th>Excellent</th><th>Good</th><th>Fair</th><th>Poor</th></tr></thead>
      <tbody>{_grid_rows(d['grid'])}</tbody>
    </table>

    <div class="verdict">
      <div><div class="vt">SCRIPT</div>{verdict_scale(sv)}</div>
      <div><div class="vt">WRITER</div>{verdict_scale(wv)}</div>
      <div><div class="vt">BUDGET</div><span style="font-family:Georgia,serif;font-size:10pt">{_esc(d.get('budget','—'))}</span></div>
    </div>

    <h2 class="sec">Strengths &amp; Concerns</h2>
    <div class="cols">
      <div><h3>Strengths</h3><ul>{strengths}</ul></div>
      <div><h3>Concerns</h3><ul>{concerns}</ul></div>
    </div>

    <h2 class="sec">Structural Breakdown</h2>
    <table class="struct"><tbody>{_struct_rows(d['structural_map'])}</tbody></table>
    <div class="meta-note">Arc type — {_esc(d['arc_type'])}. Beat positions are approximate, on a ~{_esc(d['pages'])} script.</div>

    {tension_section}

    <h2 class="sec">Note to the Writer</h2>
    <div class="note"><div class="nt">Highest-impact revision</div>{_para(d['writer_note'])}</div>
    """

    doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>"
    weasyprint.HTML(string=doc).write_pdf(out_pdf)
    return out_pdf


# ---------------------------------------------------------------------------
# Example data (Aaranya Kandam) — demonstrates the DATA shape for coverage.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    DATA = {
        "title": "Aaranya Kandam",
        "writer": "Thiagarajan Kumararaja",
        "genre": "Crime / Neo-noir (multi-narrative)",
        "form": "Feature",
        "pages": "113 pp.",
        "draft": "Production draft",
        "locale": "North Madras",
        "period": "Contemporary",
        "submitted_by": "—",
        "analyst": "Story Department",
        "elements": "None attached",
        "date": "June 5, 2026",
        "logline": "When an aging crime lord's cocaine deal goes sideways, his lieutenant, a starving "
                   "father and son, and his abused young mistress each scheme for their own freedom — "
                   "and the person no one suspects walks away with everything.",
        "synopsis": (
            "Over a single day in the gangster underworld of North Madras, four lives collide around a "
            "stolen bag of cocaine. SINGAPERUMAL (AIYAA), an impotent, ailing crime boss, rules a crumbling "
            "house where he keeps SUBBU, a young woman he abuses, and a clutch of loyal men.\n\n"
            "His sharpest lieutenant, PASUPATHY, talks Aiyaa into a risky cocaine deal that belongs to the "
            "feared rival GAJENDRAN. Sensing a trap, Aiyaa orders Pasupathy killed; Pasupathy, several moves "
            "ahead, gets himself arrested to slip the noose and begins playing every faction against the "
            "others. Meanwhile a drunken farmer, KAALAYAN, and his preternaturally sharp 12-year-old son "
            "KODUKKAPULI stumble into possession of the same drugs and try, disastrously, to sell them.\n\n"
            "Inside Aiyaa's house, the gentle servant SAPPAI and Subbu fall into a tender affair, and Subbu "
            "persuades him they should steal the drug money and run. After Aiyaa brutally tortures the captured "
            "Kaalayan, Subbu and Sappai steal the bag and a pistol while Aiyaa bathes. In the climax, Pasupathy "
            "lures the rival gangs into destroying each other and emerges as the new power. Sappai shoots Aiyaa "
            "— and Subbu immediately shoots Sappai. Flash-cuts reveal she engineered the entire plan from the "
            "start, having used a seduction technique she overheard on day one. She collects the money and walks "
            "free, the only true victor, as the film's opening maxim returns: whatever is necessary is righteous."
        ),
        "comments": [
            {"heading": "Premise & Concept",
             "body": "A genuinely distinctive crime concept: four self-contained storylines braided around one "
                     "object, in the Tarantino/Iñárritu multi-narrative tradition but rooted convincingly in a "
                     "specific Tamil milieu. The hook is strong and the world is vivid from page one. Concept is "
                     "not the problem here; execution carries it well past the premise."},
            {"heading": "Structure",
             "body": "Unusually disciplined for a multi-strand script. The theme is stated on page 2 and paid off "
                     "as the closing bookend; the catalyst (the cocaine deal) lands around p10, the act-one break "
                     "(the kill order) around p27, a true midpoint reversal around p57, the low point (Kaalayan's "
                     "torture) at p85, and the climax/twist across pp.99–108. Each of the four threads carries its "
                     "own escalation and they converge cleanly. Two structural flaws keep this short of flawless: "
                     "the Subbu–Sappai outing exists in two overlapping versions (pp.60–68) that stall the one slow "
                     "stretch, and the Gajendran–Pasupathy confrontation ends abruptly (p105), leaving the rival's "
                     "fate underwritten."},
            {"heading": "Characterization",
             "body": "The ensemble is the script's triumph. Subbu is a concealed-protagonist: she reads as the "
                     "abused victim for the entire runtime, then is revealed as the architect of everything — a "
                     "reveal fairly seeded by a throwaway monologue on page 5. Pasupathy is a compelling competence "
                     "lead; the Kaalayan–Kodukkapuli father-son thread supplies real heart ('he's not much, but "
                     "he's my father'); Aiyaa is a memorable, genuinely frightening antagonist. The one weak link "
                     "is KASTHURI, Pasupathy's girlfriend and his stated motivation, who has virtually no presence "
                     "or dialogue, leaving his 'why' asserted rather than felt."},
            {"heading": "Dialogue",
             "body": "Among the script's strongest assets. Every character owns a distinct register — Aiyaa's "
                     "authoritative brevity, Chittu's verbose comedy, Kaalayan's innocent rambling, Kodukkapuli's "
                     "sharp retorts — and the lines are quotable without straining. Crucially, the comedy hides "
                     "plot machinery: Chittu's seduction monologue secretly contains the engine of the twist."},
            {"heading": "Theme & Tone",
             "body": "Thematic cohesion is exceptional. The Chaanakya maxim — 'whatever is necessary is dharma' — "
                     "is dramatized by every character's survival-driven choices, and the tonal control (comedy "
                     "abutting brutality, tenderness abutting murder) keeps the audience productively off-balance "
                     "throughout."},
            {"heading": "Pacing",
             "body": "Strong overall, with a deliberate, rhythmic alternation of tension and breather. The only "
                     "drag is the duplicated outing sequence noted above; the climax, by contrast, is slightly "
                     "compressed where the Gajendran fight cuts away too soon."},
            {"heading": "Commercial Prospects",
             "body": "Best suited to streaming and the festival circuit rather than a wide mass opening: the "
                     "graphic violence and demanding multi-narrative structure reward an attentive viewer. Clear "
                     "comparables include Pulp Fiction, City of God, and within Tamil cinema it reads as a pioneer "
                     "of the milieu later mined by Vada Chennai and Jigarthanda. Cult-classic trajectory; strong "
                     "critical prospects."},
        ],
        "grid": [
            ("Premise / Concept", "Excellent"),
            ("Structure", "Excellent"),
            ("Characterization", "Excellent"),
            ("Dialogue", "Excellent"),
            ("Theme", "Excellent"),
            ("Originality", "Excellent"),
            ("Setting / Atmosphere", "Excellent"),
            ("Pacing", "Good"),
            ("Commercial Appeal", "Good"),
        ],
        "script_verdict": "Recommend",
        "writer_verdict": "Recommend",
        "budget": "Low–Mid",
        "strengths": [
            "Four-strand structure that converges with rare discipline.",
            "A concealed-protagonist twist fairly seeded and superbly executed.",
            "Theme made structural — every choice dramatizes 'survival is righteousness.'",
            "Distinct, quotable dialogue voice for every character.",
        ],
        "concerns": [
            "Duplicated Subbu–Sappai outing (pp.60–68) stalls the one slow stretch.",
            "Gajendran–Pasupathy climax cuts away abruptly (p105).",
            "Kasthuri — Pasupathy's stated motivation — is underwritten.",
            "Multi-narrative density is demanding for a mass audience.",
        ],
        "arc_type": "Concealed / reveal protagonist (Subbu)",
        "structural_map": [
            {"page": "p2", "beat": "Opening / Theme", "note": "Chaanakya maxim; Subbu's degradation establishes the world."},
            {"page": "p10", "beat": "Catalyst", "note": "Pasupathy proposes the cocaine deal."},
            {"page": "p27", "beat": "Act One break", "note": "Aiyaa's kill order on the speaker phone."},
            {"page": "p57", "beat": "Midpoint", "note": "Mullu's gun to Pasupathy — he is now hunted from both sides."},
            {"page": "p85", "beat": "Low point", "note": "Aiyaa tortures Kaalayan; the escape resolve hardens."},
            {"page": "p94", "beat": "Act Two break", "note": "Subbu & Sappai steal the bag and the gun."},
            {"page": "p99–108", "beat": "Climax / Twist", "note": "Pasupathy's plan; Sappai kills Aiyaa; Subbu kills Sappai."},
            {"page": "p112", "beat": "Final image", "note": "Subbu walks free; the maxim returns as a bookend."},
        ],
        "writer_note": (
            "Finish the Gajendran–Pasupathy confrontation. It is the one structural gap in an otherwise "
            "immaculate climax — the page notes the fight 'ends abruptly,' which leaves the rival's defeat "
            "unwritten and softens the payoff. After that, cut one version of the duplicated Subbu–Sappai "
            "outing and give Kasthuri a single defining beat so Pasupathy's motivation lands emotionally."
        ),
        # Tension map: x = % of runtime (0–100), y = dramatic tension (0–10).
        # "label" names the beat; "pos":"below" drops a label under its point to avoid collisions.
        "tension_map": [
            {"x": 0,   "y": 6.0, "label": "Opening / theme"},
            {"x": 9,   "y": 4.0, "label": "Catalyst", "pos": "below"},
            {"x": 24,  "y": 6.5, "label": "Act One break"},
            {"x": 38,  "y": 5.0, "label": "Outing", "pos": "below"},
            {"x": 50,  "y": 7.5, "label": "Midpoint"},
            {"x": 62,  "y": 4.5, "label": "Duplicated outing (sag)", "pos": "below"},
            {"x": 75,  "y": 9.0, "label": "Low point"},
            {"x": 83,  "y": 7.0, "label": "Act Two break", "pos": "below"},
            {"x": 92,  "y": 9.5, "label": "Climax / twist"},
            {"x": 100, "y": 4.0, "label": "Bookend"},
        ],
        "tension_sags": [[56, 68]],
        "tension_caption": (
            "Dramatic tension (0–10) across the runtime. Peaks are the film's highs; troughs are "
            "breathers when intentional and sags when not. The red-shaded dip (~56–68%) marks the "
            "duplicated Subbu–Sappai outing, the one stretch where the structure goes slack."
        ),
    }
    out = render(DATA, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                    "Aaranya_Kandam_coverage.pdf"))
    print("WROTE", out)
