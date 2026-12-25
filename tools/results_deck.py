#!/usr/bin/env python3
"""Build the lab results deck: the mentor's reference row first, then every team in the
same columns, so differences stand out. Reads results/<id>/*.json (written by ./cn).

  python3 tools/results_deck.py [--out decks/Chip_Niyama_Lab_Results.pptx] [--labs lab04,lab05]

Colour code in the tables:
  amber row  = mentor reference (same multiplier choice as the team)
  red cell   = must match the mentor and does not (tests, fails, cycles, DRC, LVS ...)
  value (+x%) = PD numbers: difference from the mentor, for discussion
"""
import argparse, datetime, glob, json, os, sys
from pptx import Presentation
from pptx.util import Emu, Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVY, PALE, AMBER, WHITE, INK, RED, GREEN = (RGBColor.from_string(x) for x in
                                             ("2C4A7C", "CADCFC", "FFC857", "FFFFFF", "1B2A38", "F4A3A3", "BFE8C0"))
MUST_MATCH = {"tests", "fails", "fails_iverilog", "fails_verilator", "cycles_mul_15x17", "cycles_fib14",
              "func_bins_hit", "spec_sections_done", "wavedrom_json", "own_design_clean", "suspect_caught",
              "lint_errors", "lvs_errors", "route_drc", "magic_drc", "klayout_drc", "flow_ok", "mul_tests",
              "fails_xcelium", "lec_nonequivalent", "pegasus_drc", "synth_ok"}
PCT_KEYS = {"cells", "cell_area_um2", "die_area_um2", "wirelength_um", "power_w", "setup_wns_ns", "hold_wns_ns",
            "clock_skew_ns", "line_coverage_pct", "block_coverage_pct",
            "signoff_setup_wns_ns", "signoff_hold_wns_ns", "lec_equivalent_points"}
LAB_TITLES = {"lab01": "Lab 1: kit check", "lab02": "Lab 2: specification", "lab03": "Lab 3: architecture trade-off",
              "lab04": "Lab 4: RTL", "lab05": "Lab 5: verification and coverage", "lab06": "Lab 6: SVA assertions",
              "lab07": "Lab 7: synthesis and timing", "lab08": "Lab 8: floor plan to clock tree",
              "lab09": "Lab 9: routing and sign-off", "capstone": "Capstone",
              "lab01c": "Lab 1 (Cadence): kit check", "lab04c": "Lab 4 (Cadence): RTL", "lab05c": "Lab 5 (Cadence): coverage",
              "lab06c": "Lab 6 (Cadence): SVA", "lab07c": "Lab 7 (Cadence): Genus and LEC",
              "lab08c": "Lab 8 (Cadence): Innovus to CTS", "lab09c": "Lab 9 (Cadence): route and sign-off",
              "capstonec": "Capstone (Cadence)"}
SKIP_COLS = {"lab01": {"gtkwave", "python", "docker"}, "lab01c": {"simvision"}}


def load():
    recs = []
    for f in glob.glob(os.path.join(ROOT, "results", "*", "*.json")):
        try:
            r = json.load(open(f)); r["_file"] = f; recs.append(r)
        except Exception as e:
            print(f"skip {f}: {e}")
    return recs


def fmt(v):
    if isinstance(v, float):
        return f"{v:.3g}" if abs(v) < 1e-2 else f"{v:.2f}".rstrip("0").rstrip(".")
    return str(v)


def compare(key, val, ref):
    """Returns (text, colour or None)."""
    if ref is None:
        return fmt(val), None
    if key in MUST_MATCH:
        return fmt(val), (GREEN if str(val) == str(ref) else RED)
    if key in PCT_KEYS:
        try:
            a, b = float(val), float(ref)
            if b != 0 and a != b:
                return f"{fmt(val)} ({(a - b) / abs(b) * 100:+.0f}%)", None
        except (TypeError, ValueError):
            pass
    return fmt(val), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "decks", "Chip_Niyama_Lab_Results.pptx"))
    ap.add_argument("--labs", default="")
    a = ap.parse_args()
    recs = load()
    if not recs:
        sys.exit("No results yet: run a lab first (./cn lab01).")
    labs = [l for l in LAB_TITLES if any(r["lab"] == l for r in recs)]
    if a.labs:
        labs = [l for l in labs if l in a.labs.split(",")]

    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    blank = prs.slide_layouts[6]
    slides = []

    def slide(title, sub=""):
        s = prs.slides.add_slide(blank); s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
        tb = s.shapes.add_textbox(Inches(0.5), Inches(0.2), Inches(12.3), Inches(0.8)).text_frame
        r = tb.paragraphs[0].add_run(); r.text = title; r.font.size = Pt(30); r.font.bold = True
        r.font.name = "Cambria"; r.font.color.rgb = WHITE
        if sub:
            p = tb.add_paragraph(); r = p.add_run(); r.text = sub; r.font.size = Pt(15); r.font.color.rgb = PALE
        slides.append(s); return s

    def table(s, rows, colors, y=1.35, size=13):
        n, m = len(rows), len(rows[0])
        h = min(0.42, 5.6 / n)
        t = s.shapes.add_table(n, m, Inches(0.4), Inches(y), Inches(12.5), Inches(h * n)).table
        first = 1.6
        t.columns[0].width = Inches(first)
        for j in range(1, m):
            t.columns[j].width = Inches((12.5 - first) / (m - 1))
        for i, row in enumerate(rows):
            t.rows[i].height = Inches(h)
            for j, val in enumerate(row):
                c = t.cell(i, j); c.fill.solid()
                c.fill.fore_color.rgb = colors[i][j] or (AMBER if i == 0 else (PALE if i % 2 else WHITE))
                c.margin_left = c.margin_right = Inches(0.04); c.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf = c.text_frame; tf.word_wrap = True; tf.paragraphs[0].text = ""
                r = tf.paragraphs[0].add_run(); r.text = str(val)
                r.font.size = Pt(size if i else size - 1); r.font.color.rgb = INK; r.font.bold = (i == 0 or j == 0)

    teams = sorted({r["id"] for r in recs if r["id"] != "mentor"})
    slide("Lab results", f"Mentor reference first, then {len(teams)} team(s) in the same format · built {datetime.date.today()}")
    # completion matrix
    s = slide("Who has finished what", "green: recorded and matches the mentor on every must-match value · red: recorded with a difference · blank: not run")
    rows = [["Team"] + [l.replace("lab0", "L").replace("lab", "L").replace("capstone", "Cap") for l in labs]]
    cols = [[None] * len(rows[0])]
    for t in ["mentor"] + teams:
        row, col = [t], [None]
        for l in labs:
            mine = [r for r in recs if r["id"] == t and r["lab"] == l]
            if not mine:
                row.append(""); col.append(None); continue
            r = sorted(mine, key=lambda x: x["time"])[-1]
            ref = next((x for x in recs if x["id"] == "mentor" and x["lab"] == l and x.get("mul_impl") == r.get("mul_impl")), None)
            bad = ref and any(k in MUST_MATCH and str(v) != str(ref["values"].get(k)) for k, v in r["values"].items()
                              if k in ref["values"])
            if t == "mentor":
                row.append("reference"); col.append(AMBER); continue
            row.append(f"m{r['mul_impl']}" if r.get("mul_impl") is not None else "done")
            col.append(RED if bad else GREEN)
        rows.append(row); cols.append(col)
    table(s, rows, cols, size=14)

    for l in labs:
        lrecs = [r for r in recs if r["lab"] == l]
        impls = sorted({r.get("mul_impl") for r in lrecs}, key=lambda x: -1 if x is None else x)
        for m in impls:
            group = [r for r in lrecs if r.get("mul_impl") == m]
            ref = next((r for r in group if r["id"] == "mentor"), None)
            others = sorted([r for r in group if r["id"] != "mentor"], key=lambda r: r["id"])
            if not ref and not others:
                continue
            keys = [k for k in (ref or others[0])["values"] if k not in SKIP_COLS.get(l, set())]
            for chunk in range(0, len(keys), 8):
                ks = keys[chunk:chunk + 8]
                sub = "" if m is None else f"MUL_IMPL={m}"
                s = slide(LAB_TITLES[l] + (f" · {sub}" if sub else ""),
                          "Amber: mentor reference · red: must match and does not · (±%): difference from the mentor")
                rows = [["Who"] + [k.replace("_", " ") for k in ks]]
                cols = [[None] * len(rows[0])]
                if ref:
                    rows.append(["mentor"] + [fmt(ref["values"].get(k, "")) for k in ks]); cols.append([AMBER] * len(rows[0]))
                for r in others:
                    row, col = [r["id"]], [None]
                    for k in ks:
                        txt, c = compare(k, r["values"].get(k, "—"), ref["values"].get(k) if ref else None)
                        row.append(txt); col.append(c if c == RED else None)
                    rows.append(row); cols.append(col)
                table(s, rows[:14], cols[:14])
    for i, s in enumerate(slides, 1):
        tb = s.shapes.add_textbox(Inches(11.3), Inches(7.05), Inches(1.6), Inches(0.35)).text_frame
        p = tb.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
        r = p.add_run(); r.text = f"{i}/{len(slides)}"; r.font.size = Pt(12); r.font.color.rgb = PALE
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    prs.save(a.out)
    print(f"Wrote {os.path.relpath(a.out, ROOT)} ({len(slides)} slides, {len(teams)} team(s))")


if __name__ == "__main__":
    main()
