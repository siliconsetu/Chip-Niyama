#!/usr/bin/env python3
"""Render a simple (uncompressed) draw.io file to PNG for the decks: boxes, labels and straight edges.
Usage: python3 render_drawio.py in.drawio out.png   (needs Pillow)"""
import re, sys, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
S = 2
root = ET.parse(sys.argv[1]).getroot()
cells = {c.get("id"): c for c in root.iter("mxCell")}
geo = {}
for i, c in cells.items():
    g = c.find("mxGeometry")
    if c.get("vertex") == "1" and g is not None:
        geo[i] = [float(g.get(k, 0)) for k in ("x", "y", "width", "height")]
W = int(max(x + w for x, y, w, h in geo.values()) + 40) * S; H = int(max(y + h for x, y, w, h in geo.values()) + 40) * S
im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
try: f = ImageFont.truetype("DejaVuSans.ttf", 13 * S)
except OSError: f = ImageFont.load_default()
def style(c, k, dflt):
    m = re.search(k + r"=([^;]+)", c.get("style", "")); return m.group(1) if m else dflt
seen = {}
for i, c in cells.items():
    if c.get("edge") == "1" and c.get("source") in geo and c.get("target") in geo:
        a, b = geo[c.get("source")], geo[c.get("target")]
        p = (a[0] + a[2] / 2, a[1] + a[3] / 2); q = (b[0] + b[2] / 2, b[1] + b[3] / 2)
        d.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill="#555555", width=2 * S)
        if c.get("value"):
            key = tuple(sorted((c.get("source"), c.get("target")))); n = seen.get(key, 0); seen[key] = n + 1
            tx, ty = (p[0] + q[0]) / 2 * S + 6, (p[1] + q[1]) / 2 * S - 16 * S + n * 17 * S
            tw = d.textlength(c.get("value"), font=f)
            d.rectangle([tx - 3, ty - 2, tx + tw + 3, ty + 16 * S], fill="white")
            d.text((tx, ty), c.get("value"), fill="#333333", font=f)
for i, (x, y, w, h) in geo.items():
    c = cells[i]
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=8 * S, fill=style(c, "fillColor", "#ffffff"),
                        outline=style(c, "strokeColor", "#333333"), width=2 * S)
    lines = (c.get("value") or "").replace("&#xa;", "\n").split("\n")
    th = len(lines) * 17 * S
    for k, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((x + w / 2) * S - tw / 2, (y + h / 2) * S - th / 2 + k * 17 * S), ln, fill="black", font=f)
im.save(sys.argv[2]); print(sys.argv[2], im.size)
