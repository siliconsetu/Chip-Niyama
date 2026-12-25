#!/usr/bin/env python3
"""Capstone talk template (10 minutes, 6 slides). Usage: python3 decks/source/build_capstone_template.py"""
import os
from pptx import Presentation
from pptx.util import Emu, Pt, Inches
from pptx.dml.color import RGBColor
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAVY, PALE, AMBER, WHITE = (RGBColor.from_string(x) for x in ("2C4A7C", "CADCFC", "FFC857", "FFFFFF"))
SLIDES = [
    ("Team NN: our CPU8-X", ["Names, college, department", "Our multiplier: MUL_IMPL = _ (software / iterative / single-cycle)", "One line: what we promised and what we got"]),
    ("1. Spec: what we promised (1 min)", ["MUL behaviour, flags, cycles", "Our non-functional target: clock, area", "Paste the timing diagram"]),
    ("2. Choice: why this multiplier (2 min)", ["Lab 3 PPA table: cycles, area, delay", "What the spec needed, what we traded", "Would we choose the same at 32 bits?"]),
    ("3. Verification: how we know it works (2 min)", ["Tests, functional bins, line coverage (Labs 4, 5)", "Our assertions; did they catch the suspect? (Lab 6)"]),
    ("4. Silicon: results (2 min)", ["Fastest clean clock, cells, area, power (Labs 7 to 9)", "DRC 0, LVS 0, setup and hold slack", "One layout picture (pd/capture_stages.sh)"]),
    ("5. How I will teach this (2 min)", ["Which course, which semester, which labs", "What I change for my students", "What I need: tools, machines, help"]),
]
prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
for i, (t, items) in enumerate(SLIDES, 1):
    s = prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
    tf = s.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(1)).text_frame
    r = tf.paragraphs[0].add_run(); r.text = t; r.font.size = Pt(36); r.font.bold = True; r.font.name = "Cambria"; r.font.color.rgb = WHITE
    tf = s.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(12), Inches(5)).text_frame; tf.word_wrap = True
    for j, it in enumerate(items):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph(); p.space_after = Pt(14)
        r = p.add_run(); r.text = "• " + it; r.font.size = Pt(26); r.font.color.rgb = WHITE
    tf = s.shapes.add_textbox(Inches(10.8), Inches(6.9), Inches(2), Inches(0.5)).text_frame
    r = tf.paragraphs[0].add_run(); r.text = f"{i}/{len(SLIDES)}"; r.font.size = Pt(22); r.font.color.rgb = PALE
out = os.path.join(ROOT, "decks", "Capstone_Template.pptx"); prs.save(out); print(out)
