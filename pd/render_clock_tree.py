#!/usr/bin/env python3
"""Draw the clock tree of a LibreLane run from its DEF files, with the clock in bright colours.

  python3 pd/render_clock_tree.py pd/work/<id>/runs/<tag> <out-folder> [cell-lef]

Writes three pictures: PNG when Pillow is installed, otherwise SVG (opens in any web browser):
  clock_before_cts.png  placement, before CTS: one clock net from the pin to every flip-flop
  clock_after_cts.png   after CTS: the buffer tree, each level its own colour
  clock_routed.png      routed design: all wires dim, the clock wires bright
Flip-flops are blue, clock buffers orange, every other cell dark grey.
"""
import glob, os, re, sys
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None

BG, CELL, FLOP, BUF, WIRE = (12, 16, 28), (55, 62, 78), (70, 140, 255), (255, 150, 40), (70, 78, 96)
LEVEL = [(255, 235, 60), (255, 120, 200), (60, 255, 200), (255, 255, 255)]
SIZE = 1600; MARGIN = 60


def lef_sizes(path):
    sizes, cur = {}, None
    for line in open(path):
        t = line.split()
        if not t: continue
        if t[0] == "MACRO": cur = t[1]
        elif t[0] == "SIZE" and cur: sizes[cur] = (float(t[1]), float(t[3]))
    return sizes


def parse(defp):
    txt = open(defp).read()
    unit = int(re.search(r"UNITS DISTANCE MICRONS (\d+)", txt).group(1))
    die = [int(v) for v in re.search(r"DIEAREA \( (-?\d+) (-?\d+) \) \( (-?\d+) (-?\d+) \)", txt).groups()]
    comps = {}
    sec = txt[txt.index("\nCOMPONENTS"):txt.index("END COMPONENTS")]
    for m in re.finditer(r"- (\S+) (\S+) .*?\+ (?:PLACED|FIXED) \( (-?\d+) (-?\d+) \) (\S+)", sec):
        comps[m.group(1)] = (m.group(2), int(m.group(3)), int(m.group(4)))
    pins = {}
    psec = txt[txt.index("\nPINS"):txt.index("END PINS")]
    for blk in psec.split("\n    - ")[1:]:
        name = blk.split()[0]; p = re.search(r"PLACED \( (-?\d+) (-?\d+) \)", blk)
        if p: pins[name] = (int(p.group(1)), int(p.group(2)))
    nets = {}
    nsec = txt[txt.index("\nNETS"):txt.index("END NETS")]
    for blk in nsec.split("\n    - ")[1:]:
        name = blk.split()[0]
        conns = re.findall(r"\( (\S+) (\S+) \)", blk.split("+")[0])
        segs = []
        if "ROUTED" in blk:
            for part in re.split(r"ROUTED|NEW", blk)[1:]:
                pts, last = [], None
                for x, y in re.findall(r"\( (\S+) (\S+)(?: \S+)? \)", part):
                    if not (x.lstrip("-").isdigit() or x == "*"): continue
                    if not (y.lstrip("-").isdigit() or y == "*"): continue
                    px = last[0] if x == "*" else int(x); py = last[1] if y == "*" else int(y)
                    last = (px, py); pts.append(last)
                if len(pts) > 1: segs.append(pts)
        nets[name] = (conns, segs)
    return unit, die, comps, pins, nets


def hexc(c): return "#%02x%02x%02x" % c


class Canvas:
    """Draws with Pillow (PNG) or writes SVG text when Pillow is missing."""
    def __init__(self, die, unit, title):
        self.die, self.unit = die, unit
        w, h = die[2] - die[0], die[3] - die[1]; self.s = (SIZE - 2 * MARGIN) / max(w, h)
        self.W, self.H = SIZE, SIZE + 70
        if Image:
            self.im = Image.new("RGB", (self.W, self.H), BG); self.d = ImageDraw.Draw(self.im)
            try: self.font = ImageFont.truetype("DejaVuSans.ttf", 30)
            except OSError: self.font = ImageFont.load_default()
        else:
            self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{self.H}">',
                        f'<rect width="100%" height="100%" fill="{hexc(BG)}"/>']
        self.text((MARGIN, 18), title)
        x0, y0 = self.xy(die[0], die[1]); x1, y1 = self.xy(die[2], die[3])
        self.rect([x0, y1, x1, y0], outline=(120, 130, 150))

    def xy(self, x, y):
        return MARGIN + (x - self.die[0]) * self.s, 70 + SIZE - MARGIN - (y - self.die[1]) * self.s

    def rect(self, box, fill=None, outline=None):
        if Image:
            self.d.rectangle(box, fill=fill, outline=outline, width=2 if outline else 0); return
        x0, y0, x1, y1 = box
        self.svg.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" '
                        f'fill="{hexc(fill) if fill else "none"}" stroke="{hexc(outline) if outline else "none"}" stroke-width="2"/>')

    def line(self, pts, fill, width):
        if Image:
            self.d.line(pts, fill=fill, width=width); return
        self.svg.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" '
                        f'stroke="{hexc(fill)}" stroke-width="{width}"/>')

    def text(self, xy, s):
        if Image:
            self.d.text(xy, s, fill=(230, 230, 230), font=self.font); return
        self.svg.append(f'<text x="{xy[0]}" y="{xy[1] + 26}" font-family="sans-serif" font-size="28" fill="#e6e6e6">{s}</text>')

    def save(self, path):
        if Image:
            self.im.save(path); return path
        path = path[:-4] + ".svg"; open(path, "w").write("\n".join(self.svg + ["</svg>"])); return path


def kind(cell):
    if "clkbuf" in cell or "clkinv" in cell: return "buf"
    if re.search(r"__df|__edf|__sdf", cell): return "flop"
    if "fill" in cell or "decap" in cell or "tap" in cell: return "skip"
    return "cell"


def draw_cells(cv, comps, sizes, unit):
    centre = {}
    for name, (cell, x, y) in comps.items():
        w, h = sizes.get(cell, (1.0, 2.72)); k = kind(cell)
        cx, cy = x + w * unit / 2, y + h * unit / 2; centre[name] = (cx, cy)
        if k == "skip": continue
        a = cv.xy(x, y); b = cv.xy(x + w * unit, y + h * unit)
        cv.rect([a[0], b[1], b[0], a[1]], fill={"buf": BUF, "flop": FLOP, "cell": CELL}[k])
    return centre


def at(conn, centre, pins):
    inst, pin = conn
    return pins.get(pin) if inst == "PIN" else centre.get(inst)


def legend(cv, items):
    x = MARGIN
    for colour, label in items:
        cv.rect([x, SIZE + 30, x + 26, SIZE + 56], fill=colour)
        cv.text((x + 34, SIZE + 26), label); x += 60 + len(label) * 16


def main():
    run, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    lef = sys.argv[3] if len(sys.argv) > 3 else None
    if not lef:
        hits = glob.glob(os.path.expanduser("~/.ciel/**/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef"), recursive=True) + \
               glob.glob(os.path.join(os.environ.get("PDK_ROOT", "/nonexistent"), "**/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef"), recursive=True)
        lef = hits[0] if hits else None
    sizes = lef_sizes(lef) if lef else {}
    pick = lambda pat: sorted(glob.glob(os.path.join(run, pat)))
    stages = [("clock_before_cts.png", (pick("*-openroad-detailedplacement/*.def") or [None])[0], "Before CTS: one clock net drives every flip-flop"),
              ("clock_after_cts.png", (pick("*-openroad-cts/*.def") or [None])[0], "After CTS: a balanced tree of clock buffers"),
              ("clock_routed.png", (pick("final/def/*.def") if pick("*-openroad-detailedrouting") else [None])[0],
               "Routed: the clock wires in yellow")]
    for fname, defp, title in stages:
        if not defp: print("skip", fname, "(this run has no such stage)"); continue
        unit, die, comps, pins, nets = parse(defp)
        cv = Canvas(die, unit, title)
        if fname == "clock_routed.png":
            for name, (conns, segs) in nets.items():
                if name == "clk" or name.startswith("clknet"): continue
                for pts in segs: cv.line([cv.xy(*p) for p in pts], fill=WIRE, width=1)
        centre = draw_cells(cv, comps, sizes, unit)
        clock = {n: v for n, v in nets.items() if n == "clk" or n.startswith("clknet")}
        for name, (conns, segs) in clock.items():
            if fname == "clock_routed.png":
                for pts in segs: cv.line([cv.xy(*p) for p in pts], fill=LEVEL[0], width=4)
                continue
            lvl = 0 if name == "clk" else (2 if "leaf" in name else 1)
            pts = [at(c, centre, pins) for c in conns]
            drv = [at(c, centre, pins) for c in conns if c[0] == "PIN" or c[1] in ("X", "Y")]
            src = drv[0] if drv else (pts[0] if pts else None)
            for p in pts:
                if p and src and p != src:
                    cv.line([cv.xy(*src), cv.xy(*p)], fill=LEVEL[lvl], width=2)
        legend(cv, [(FLOP, "flip-flop"), (BUF, "clock buffer"), (CELL, "other cell")] +
               ([(LEVEL[0], "clock wire")] if fname == "clock_routed.png" else
                [(LEVEL[0], "clock pin net")] if fname == "clock_before_cts.png" else
                [(LEVEL[0], "pin"), (LEVEL[1], "root"), (LEVEL[2], "leaves")]))
        print("wrote", cv.save(os.path.join(out, fname)))


if __name__ == "__main__":
    main()
