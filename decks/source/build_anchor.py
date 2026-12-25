#!/usr/bin/env python3
"""Build the Chip Niyama anchor decks (one per day) from anchor_content.py and the
mentor's reference results in results/mentor/. Font 22 pt or more, navy background,
x/y page numbers, as in Chip Yathirai.
Usage (repo root): python3 decks/source/build_anchor.py"""
import glob, json, os, sys
from pptx import Presentation
from pptx.util import Emu, Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from anchor_content import DAYS
NAVY, CARD, PALE, AMBER, WHITE, INK, CODEBG, LABBG = (RGBColor.from_string(x) for x in
    ("2C4A7C", "3E639E", "CADCFC", "FFC857", "FFFFFF", "1B2A38", "15233A", "6B4E16"))
TAGS = {"concept": "Concept", "code": "Code", "demo": "Demo", "lab": "Lab", "results": "Results", "activity": "Activity"}
LOGO = os.path.join(ROOT, "decks", "source", "logos_strip.png")


def mentor_rows(lab):
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, "results", "mentor", f"{lab}*.json"))):
        r = json.load(open(f)); rows.append(r)
    return rows


def build(day, spec):
    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    blank = prs.slide_layouts[6]; slides = []

    def new():
        s = prs.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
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

    def box(s, x, y, w, h, fill):
        b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        b.adjustments[0] = 0.05; b.fill.solid(); b.fill.fore_color.rgb = fill; b.line.fill.background(); b.shadow.inherit = False

    def head(s, title, tag, sub):
        text(s, 0.5, 0.2, 10.4, 0.9, [title], size=32, font="Cambria", bold=True)
        box(s, 10.9, 0.3, 1.9, 0.55, AMBER)
        text(s, 10.9, 0.3, 1.9, 0.55, [dict(t=tag, color=INK, bold=True, size=22)], anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
        text(s, 0.5, 1.0, 12.3, 0.5, [dict(t=sub, size=22, color=PALE)])

    # title slide
    s = new()
    text(s, 0.6, 1.0, 12, 1, ["Chip Niyama"], size=54, font="Cambria", bold=True)
    text(s, 0.6, 2.0, 12, 0.7, [dict(t="The Art and Discipline of Taking Code to Silicon", color=PALE, size=30)])
    text(s, 0.6, 2.8, 12, 1.4, [dict(t=f"Anchor deck · {day}: {spec['theme']}", size=30, color=AMBER, bold=True),
                               dict(t="A 3-Day Bootcamp for Faculty on Spec to GDSII · first cut, open-source flow", size=22)])
    if os.path.exists(LOGO):
        box(s, 0.5, 5.2, 12.35, 1.4, WHITE); s.shapes.add_picture(LOGO, Inches(0.7), Inches(5.3), height=Inches(1.2))
    # agenda
    s = new(); head(s, f"{day} at a glance", "Plan", spec["theme"])
    text(s, 0.6, 1.7, 12.2, 5, [dict(t=f"{x['slot']}  ·  {x['title']}", size=24, after=14) for x in spec["sessions"]])
    for sess in spec["sessions"]:
        s = new()
        text(s, 0.6, 2.0, 12, 1.2, [sess["title"]], size=40, font="Cambria", bold=True)
        text(s, 0.6, 3.3, 12, 1.2, [dict(t=f"{day} · {sess['slot']}", color=AMBER, size=26), dict(t="Lead: " + sess["lead"], color=PALE, size=24)])
        sub = f"{day} · {sess['slot']} · {sess['title']}"
        for kind, title, body in sess["slides"]:
            s = new(); head(s, title, TAGS[kind], sub)
            if kind in ("concept", "activity"):
                text(s, 0.7, 1.75, 12, 5, [dict(t="• " + b, size=26, after=14) for b in body])
            elif kind in ("code", "demo"):
                box(s, 0.6, 1.75, 12.1, 4.9, CODEBG)
                if kind == "demo":
                    text(s, 0.8, 1.8, 11.8, 0.5, [dict(t="Mentor runs this live; screen shows the terminal", size=22, color=AMBER)])
                y = 2.4 if kind == "demo" else 1.95
                text(s, 0.8, y, 11.8, 4.2, [dict(t=b, size=24, font="Consolas", color=WHITE, after=10) for b in body])
            elif kind == "lab":
                box(s, 0.6, 1.75, 7.4, 4.9, LABBG)
                text(s, 0.8, 1.8, 7.1, 4.8, [dict(t=f"Steps ({body['time']})", size=24, bold=True, color=AMBER)] +
                     [dict(t=x, size=22, font="Consolas", after=10) for x in body["steps"]])
                box(s, 8.2, 1.75, 4.5, 4.9, CARD)
                text(s, 8.35, 1.8, 4.2, 4.8, [dict(t="Done when", size=24, bold=True, color=AMBER)] +
                     [dict(t="• " + x, size=22, after=10) for x in body["done"]])
            elif kind == "results":
                rows = mentor_rows(body)
                if not rows:
                    text(s, 0.7, 2.0, 12, 3, [dict(t="Live: the mentor shows this lab's run first, then each team's in the same table.", size=26),
                                             dict(t="./cn results  →  decks/Chip_Niyama_Lab_Results.pptx", size=24, font="Consolas", color=AMBER)])
                    continue
                pref = {"lab01": ["iverilog", "verilator", "yosys", "fails_iverilog", "fails_verilator"],
                        "lab04": ["lint_errors", "tests", "fails", "cycles_mul_15x17", "cycles_fib14"],
                        "lab05": ["fails", "mul_tests", "func_bins_hit", "line_coverage_pct"],
                        "lab06": ["assertions_in_file", "own_design_clean", "suspect_caught"],
                        "lab07": ["cells", "cell_area_um2", "setup_wns_ns", "hold_wns_ns", "power_w"],
                        "lab08": ["utilization", "die_area_um2", "clock_skew_ns", "setup_wns_ns", "hold_wns_ns"],
                        "lab09": ["route_drc", "magic_drc", "lvs_errors", "setup_wns_ns", "wirelength_um"]}
                keys = [k for k in pref.get(body, list(rows[0]["values"])[:5]) if k in rows[0]["values"]]
                if body == "lab03":
                    keys = None
                if keys is None:
                    v = rows[0]["values"]
                    data = [["Multiplier", "Area µm²", "Flip-flops", "Logic delay ns", "Cycles 15×17", "ns per multiply"]]
                    for m, nm in ((0, "0 software"), (1, "1 iterative"), (2, "2 single-cycle")):
                        data.append([nm, v[f"m{m}_area_um2"], v[f"m{m}_flops"], v[f"m{m}_logic_delay_ns"], v[f"m{m}_cycles_mul"], v[f"m{m}_ns_per_mul"]])
                else:
                    data = [["Mentor run"] + [k.replace("_", " ") for k in keys]]
                    for r in rows:
                        lab = "reference" if r.get("mul_impl") is None else f"MUL_IMPL {r['mul_impl']}"
                        data.append([lab] + [str(r["values"].get(k, "")) for k in keys])
                n, m = len(data), len(data[0])
                t = s.shapes.add_table(n, m, Inches(0.5), Inches(1.75), Inches(12.3), Inches(0.62 * n)).table
                for i, row in enumerate(data):
                    for j, val in enumerate(row):
                        c = t.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = AMBER if i == 0 else (PALE if i % 2 else WHITE)
                        tf = c.text_frame; tf.word_wrap = True; tf.paragraphs[0].text = ""
                        r = tf.paragraphs[0].add_run(); r.text = str(val)
                        r.font.size = Pt(22 if i else 20); r.font.color.rgb = INK; r.font.bold = (i == 0 or j == 0)
                text(s, 0.5, 6.45, 12.3, 0.5, [dict(t="Then each team's row in the same columns: ./cn results", size=22, color=AMBER)])
    for i, s in enumerate(slides, 1):
        text(s, 0.5, 6.95, 9, 0.45, [dict(t=f"Chip Niyama · {day}", size=22, color=PALE)])
        text(s, 10.8, 6.95, 2, 0.45, [dict(t=f"{i}/{len(slides)}", size=22, color=PALE)], align=PP_ALIGN.RIGHT)
    out = os.path.join(ROOT, "decks", f"Anchor_{day.replace(' ', '')}_Chip_Niyama.pptx")
    prs.save(out); print(out, len(slides))


if __name__ == "__main__":
    for day, spec in DAYS.items():
        build(day, spec)
