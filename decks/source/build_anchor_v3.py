#!/usr/bin/env python3
"""Build the Chip Niyama anchor decks v3 (one per day) from anchor_content_v3.py and the
mentor's reference results in results/mentor/.

Every slide: 22 pt or larger, the session time segment in the subtitle, a timeline bar for the
session, page number n/N, and presenter notes. Lab results slides are placed midway through
each lab and say when to show them.
v3 adds real-output slides after every demo (so no lab machine is needed to present), clock-tree
pictures, the Lab 8/9 pictures step, abbreviations in the notes and a glossary per day.
Usage (repo root): python3 decks/source/build_anchor_v3.py
Output: decks/Anchor_Day1_Chip_Niyama_v3.pptx ... Day3 (the v1 and v2 decks are left as they are).
"""
import glob, json, os, sys, textwrap
from pptx import Presentation
from pptx.util import Emu, Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from anchor_content_v3 import DAYS
NAVY, CARD, PALE, AMBER, WHITE, INK, CODEBG, LABBG, DIM = (RGBColor.from_string(x) for x in
    ("2C4A7C", "3E639E", "CADCFC", "FFC857", "FFFFFF", "1B2A38", "15233A", "6B4E16", "5B79AD"))
TAGS = {"C": "Concept", "K": "Code", "D": "Demo", "LB": "Lab brief", "LS": "Lab steps", "R": "Results",
        "A": "Activity", "I": "Concept", "O": "Output", "P": "Picture", "P2": "Picture", "G": "Glossary"}
LOGO = os.path.join(HERE, "logos_strip.png")
IMG = os.path.join(HERE, "img")
PREF = {"lab01": ["iverilog", "verilator", "yosys", "fails_iverilog", "fails_verilator", "cycles_fib14"],
        "lab02": ["spec_sections_done", "wavedrom_json", "block_diagram"],
        "lab04": ["lint_errors", "tests", "fails", "cycles_mul_15x17", "cycles_fib14"],
        "lab05": ["fails", "mul_tests", "func_bins_hit", "line_coverage_pct"],
        "lab06": ["assertions_in_file", "own_design_clean", "suspect_caught"],
        "lab07": ["cells", "cell_area_um2", "setup_wns_ns", "hold_wns_ns", "power_w"],
        "lab08": ["utilization", "die_area_um2", "clock_skew_ns", "setup_wns_ns", "hold_wns_ns"],
        "lab09": ["route_drc", "magic_drc", "lvs_errors", "setup_wns_ns", "wirelength_um"]}


def mins(t):
    h, m = t.split(":"); return int(h) * 60 + int(m)


def hhmm(x):
    return f"{x // 60:02d}:{x % 60:02d}"


def fmt(v):
    if isinstance(v, float):
        return f"{v:.1f}" if abs(v) >= 100 else f"{v:.4g}"
    return str(v)


def mentor_rows(lab):
    return [json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, "results", "mentor", f"{lab}*.json")))
            if os.path.basename(f).split(".")[0].split("_m")[0] == lab]


def build(day, spec):
    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    blank = prs.slide_layouts[6]; slides = []

    def new(notes):
        s = prs.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
        s.notes_slide.notes_text_frame.text = notes
        slides.append(s); return s

    def text(s, x, y, w, h, paras, size=24, color=WHITE, bold=False, font="Calibri", anchor=MSO_ANCHOR.TOP, align=None):
        tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        tf.word_wrap = True; tf.vertical_anchor = anchor
        for i, p in enumerate(paras):
            if isinstance(p, str): p = dict(t=p)
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            if align: para.alignment = align
            para.space_after = Pt(p.get("after", 8))
            r = para.add_run(); r.text = p["t"]; f = r.font
            f.size = Pt(p.get("size", size)); f.bold = p.get("bold", bold); f.name = p.get("font", font); f.color.rgb = p.get("color", color)

    def box(s, x, y, w, h, fill, rounded=True):
        b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        if rounded: b.adjustments[0] = 0.05
        b.fill.solid(); b.fill.fore_color.rgb = fill; b.line.fill.background(); b.shadow.inherit = False

    def head(s, title, tag, sub):
        text(s, 0.5, 0.2, 10.2, 0.9, [title], size=32, font="Cambria", bold=True)
        box(s, 10.75, 0.3, 2.05, 0.55, AMBER)
        text(s, 10.75, 0.3, 2.05, 0.55, [dict(t=tag, color=INK, bold=True, size=22)], anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
        text(s, 0.5, 1.0, 12.3, 0.5, [dict(t=sub, size=22, color=AMBER)])

    def bar(s, segs, cur):
        """Session timeline: one block per segment, current one amber."""
        t0, t1 = mins(segs[0][0]), mins(segs[-1][1]); x = 0.5; W = 12.3
        for i, (a, b, *_rest) in enumerate(segs):
            w = W * (mins(b) - mins(a)) / (t1 - t0)
            box(s, x + 0.02, 6.68, max(w - 0.04, 0.05), 0.14, AMBER if i == cur else DIM, rounded=False); x += w

    def table(s, data, y=1.7, rowh=0.6, col0bold=True):
        n, m = len(data), len(data[0])
        t = s.shapes.add_table(n, m, Inches(0.5), Inches(y), Inches(12.3), Inches(rowh * n)).table
        for i, row in enumerate(data):
            for j, val in enumerate(row):
                c = t.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = AMBER if i == 0 else (PALE if i % 2 else WHITE)
                tf = c.text_frame; tf.word_wrap = True; tf.paragraphs[0].text = ""
                r = tf.paragraphs[0].add_run(); r.text = str(val)
                r.font.size = Pt(22 if i else 20); r.font.color.rgb = INK; r.font.bold = (i == 0 or (j == 0 and col0bold))

    # ---- title and day plan
    s = new(f"{day}: {spec['theme']}. Anchor deck v3 with presenter notes on every slide. "
            "Every demo is followed by a slide with its real output, so the deck can be presented from any laptop. "
            "The orange line under each title gives the time segment; the bar at the bottom shows where you are in the session.")
    text(s, 0.6, 1.0, 12, 1, ["Chip Niyama"], size=54, font="Cambria", bold=True)
    text(s, 0.6, 2.0, 12, 0.7, [dict(t="The Art and Discipline of Taking Code to Silicon", color=PALE, size=30)])
    text(s, 0.6, 2.8, 12, 1.4, [dict(t=f"Anchor deck · {day}: {spec['theme']}", size=30, color=AMBER, bold=True),
                               dict(t="A 3-Day Bootcamp for Faculty on Spec to GDSII", size=24)])
    if os.path.exists(LOGO):
        box(s, 0.5, 5.2, 12.35, 1.4, WHITE); s.shapes.add_picture(LOGO, Inches(0.7), Inches(5.3), height=Inches(1.2))

    s = new("Walk through the day in one minute. Breaks: 10:40 to 11:00, lunch 12:40 to 13:30, tea 15:00 to 15:20, "
            "clinic 17:00 to 17:30 for anyone who wants help.")
    head(s, f"{day} at a glance", "Plan", spec["theme"])
    rows = [["Time", "Session", "Labs and activities"]]
    for sess in spec["sessions"]:
        a, b = sess["segments"][0][0], sess["segments"][-1][1]
        labs = ", ".join(seg[2] for seg in sess["segments"] if seg[2].startswith(("Lab", "Capstone", "Review", "Talks", "Quiz")))
        rows.append([f"{a}–{b}", sess["title"], labs or "—"])
    table(s, rows, y=1.7, rowh=0.75)

    s = new("Every participant works in their own login, in ~/Chip-Niyama. Results always go to results/<team id>/. "
            "Layout runs go to pd/work/<team id>/runs/. Point at the lab README: every lab has one with the same steps as these slides.")
    head(s, "Where things are", "Plan", "Your copy of the course kit: ~/Chip-Niyama")
    box(s, 0.6, 1.7, 12.1, 4.8, CODEBG)
    text(s, 0.8, 1.8, 11.8, 4.6, [dict(t=x, size=22, font="Consolas", after=6) for x in [
        "design/cpu8x/        the design: spec rtl tb sva prog",
        "labs/labNN_*/        each lab's README",
        "arch/                cycle model, PPA table",
        "pd/configs/          layout settings and SDC",
        "pd/work/<id>/runs/   your layout runs",
        "results/<id>/        your numbers",
        "results/mentor/      the reference numbers",
        "./cn   ./cn show   ./cn pack"]])

    # ---- sessions
    for sess in spec["sessions"]:
        segs = sess["segments"]; short = sess["slot"].split(" ")[0]
        plan_rows = [["Time", "Segment", "What happens"]]
        for a, b, label, sl in segs:
            what = ", ".join(x["t"].split(":")[0] for x in sl if x["k"] in ("LB", "D", "A"))[:70] or \
                   ", ".join(x["t"] for x in sl[:2])[:70]
            plan_rows.append([f"{a}–{b}", label, what])
        s = new(f"{sess['title']}. Lead: {sess['lead']}. Timed plan: " +
                "; ".join(f"{a} to {b} {label}" for a, b, label, _ in segs) + ". Keep to the segment times: the bar at the "
                "bottom of every slide shows the current segment.")
        text(s, 0.6, 0.4, 12, 1.0, [sess["title"]], size=36, font="Cambria", bold=True)
        text(s, 0.6, 1.3, 12, 0.5, [dict(t=f"{day} · {sess['slot']} · Lead: {sess['lead']}", color=AMBER, size=22)])
        table(s, plan_rows, y=2.0, rowh=0.6)
        bar(s, segs, -1)

        for i, (a, b, label, sl) in enumerate(segs):
            for x in sl:
                sub = f"{day} · {short} · {a}–{b} {label}"
                if x["k"] == "R":
                    mid = hhmm((mins(a) + mins(b)) // 2)
                    sub = f"{day} · {short} · show at about {mid}, midway through {label}"
                s = new(x["n"]); head(s, x["t"], TAGS[x["k"]], sub); bar(s, segs, i)
                k = x["k"]
                if k in ("C", "A"):
                    text(s, 0.7, 1.75, 12, 4.8, [dict(t="• " + b_, size=26, after=14) for b_ in x["b"]])
                elif k in ("K", "D"):
                    box(s, 0.6, 1.7, 12.1, 4.85, CODEBG)
                    y = 1.8
                    if k == "D":
                        text(s, 0.8, 1.75, 11.8, 0.5, [dict(t="Run live if a lab login is at hand; the next slide shows the real output", size=22, color=AMBER)]); y = 2.35
                    text(s, 0.8, y, 11.8, 4.2, [dict(t=b_, size=22, font="Consolas", after=10) for b_ in x["b"]])
                elif k == "I":
                    p = os.path.join(IMG, x["img"])
                    if os.path.exists(p):
                        s.shapes.add_picture(p, Inches(0.6), Inches(1.6), height=Inches(4.95))
                    text(s, 5.8, 1.75, 7.0, 4.8, [dict(t="• " + b_, size=24, after=14) for b_ in x["b"]])
                elif k == "LB":
                    box(s, 0.6, 1.6, 12.1, 0.95, CARD)
                    text(s, 0.75, 1.62, 11.8, 0.95, [dict(t=x["goal"], size=22, bold=True)], anchor=MSO_ANCHOR.MIDDLE)
                    cols = [("You will", x["you"], LABBG), ("Done when", x["done"], CARD), ("Files", x["files"], CODEBG)]
                    for j, (h, items, fill) in enumerate(cols):
                        cx = 0.6 + j * 4.07
                        box(s, cx, 2.7, 3.95, 3.85, fill)
                        fnt = "Consolas" if h == "Files" else "Calibri"
                        text(s, cx + 0.12, 2.75, 3.7, 3.8, [dict(t=h + (f"  ({x['time']})" if j == 0 else ""), size=22, bold=True, color=AMBER)] +
                             [dict(t=("" if h == "Files" else "• ") + it, size=22 if h != "Files" else 20, font=fnt, after=6) for it in items])
                elif k == "LS":
                    box(s, 0.6, 1.7, 12.1, 4.3, LABBG)
                    text(s, 0.8, 1.8, 11.8, 4.1, [dict(t=b_, size=22, font="Consolas", after=8) for b_ in x["b"]])
                    if x.get("cad"):
                        text(s, 0.6, 6.08, 12.1, 0.5, [dict(t=x["cad"], size=22, color=PALE)])
                elif k == "O":
                    box(s, 0.6, 1.6, 12.1, 4.95, CODEBG)
                    text(s, 0.8, 1.62, 11.8, 0.45, [dict(t=x["cap"], size=18, color=AMBER)])
                    for size in (20, 18, 16, 15, 14, 13, 12):
                        per = int(11.6 / (size * 0.62 / 72)); lines = []
                        for ln in x["b"]:
                            lines += textwrap.wrap(ln, per, subsequent_indent="      ", drop_whitespace=False,
                                                   replace_whitespace=False) or [""]
                        if len(lines) * size * 1.2 / 72 <= 4.35: break
                    tf = s.shapes.add_textbox(Inches(0.75), Inches(2.05), Inches(11.9), Inches(4.4)).text_frame
                    tf.word_wrap = True
                    for j, ln in enumerate(lines):
                        para = tf.paragraphs[0] if j == 0 else tf.add_paragraph(); para.space_after = Pt(0)
                        r = para.add_run(); r.text = ln; r.font.size = Pt(size); r.font.name = "Consolas"
                        r.font.color.rgb = AMBER if ln.startswith("$") else WHITE
                elif k == "P":
                    p = os.path.join(IMG, x["img"])
                    from PIL import Image as _I
                    w, h = _I.open(p).size; H = 4.45; W = min(12.1, H * w / h); H = W * h / w
                    box(s, 0.6, 1.55, 12.1, 4.55, WHITE if x["img"].startswith("spec_") else CODEBG)
                    s.shapes.add_picture(p, Inches(0.6 + (12.1 - W) / 2), Inches(1.6 + (4.45 - H) / 2), width=Inches(W))
                    text(s, 0.6, 6.12, 12.1, 0.5, [dict(t=x["cap"], size=18, color=PALE)])
                elif k == "P2":
                    for j, (img, cp) in enumerate(zip(x["img"], x["cap"])):
                        cx = 0.6 + j * 6.15
                        s.shapes.add_picture(os.path.join(IMG, img), Inches(cx + 0.55), Inches(1.5), height=Inches(4.35))
                        text(s, cx, 5.88, 5.95, 0.75, [dict(t=cp, size=18, color=PALE)], align=PP_ALIGN.CENTER)
                elif k == "G":
                    n_ = len(x["b"]); rh = min(0.42, 4.8 / (n_ + 1))
                    t = s.shapes.add_table(n_ + 1, 2, Inches(0.5), Inches(1.6), Inches(12.3), Inches(rh * (n_ + 1))).table
                    t.columns[0].width = Inches(2.6); t.columns[1].width = Inches(9.7)
                    for i_, row in enumerate([("Short", "Stands for")] + list(x["b"])):
                        for j_, val in enumerate(row):
                            cl = t.cell(i_, j_); cl.fill.solid(); cl.fill.fore_color.rgb = AMBER if i_ == 0 else (PALE if i_ % 2 else WHITE)
                            cl.margin_top = cl.margin_bottom = Inches(0.02)
                            tf = cl.text_frame; tf.paragraphs[0].text = ""; r = tf.paragraphs[0].add_run(); r.text = val
                            r.font.size = Pt(18); r.font.color.rgb = INK; r.font.bold = (i_ == 0 or j_ == 0)
                elif k == "R":
                    rows = mentor_rows(x["b"])
                    if not rows:
                        text(s, 0.7, 1.9, 12, 3, [dict(t="Live: the mentor's run first, then each team's in the same table.", size=26),
                                                 dict(t="./cn results  →  decks/Chip_Niyama_Lab_Results.pptx", size=24, font="Consolas", color=AMBER)])
                        continue
                    if x["b"] == "lab03":
                        v = rows[0]["values"]
                        data = [["Multiplier", "Area µm²", "Flip-flops", "Logic delay ns", "Cycles 15×17", "ns per multiply"]]
                        for m, nm in ((0, "0 software"), (1, "1 iterative"), (2, "2 single-cycle")):
                            data.append([nm, v[f"m{m}_area_um2"], v[f"m{m}_flops"], v[f"m{m}_logic_delay_ns"], v[f"m{m}_cycles_mul"], v[f"m{m}_ns_per_mul"]])
                    else:
                        keys = [kk for kk in PREF.get(x["b"], list(rows[0]["values"])[:5]) if kk in rows[0]["values"]]
                        data = [["Mentor run"] + [kk.replace("_", " ") for kk in keys]]
                        for r in rows:
                            data.append(["reference" if r.get("mul_impl") is None else f"MUL_IMPL {r['mul_impl']}"] +
                                        [fmt(r["values"].get(kk, "")) for kk in keys])
                    table(s, data)
                    text(s, 0.5, 6.05, 12.3, 0.5, [dict(t="Expected values: check yours now; teams' rows come in the results session (./cn results)", size=22, color=AMBER)])

    for i, s in enumerate(slides, 1):
        text(s, 0.5, 6.9, 9, 0.45, [dict(t=f"Chip Niyama · {day}", size=22, color=PALE)])
        text(s, 10.8, 6.9, 2, 0.45, [dict(t=f"{i}/{len(slides)}", size=22, color=PALE)], align=PP_ALIGN.RIGHT)
    out = os.path.join(ROOT, "decks", f"Anchor_{day.replace(' ', '')}_Chip_Niyama_v3.pptx")
    prs.save(out); print(out, len(slides))


if __name__ == "__main__":
    for day, spec in DAYS.items():
        build(day, spec)
