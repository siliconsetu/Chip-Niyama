"""Draw a wafer map and count the bins.   Usage: python3 wafer_map.py wafer_1.csv
Needs Python 3 only; with matplotlib installed it also saves a picture (wafer_1.png).
Your part: add the yield by zone (radius_mm) and by probe site, the same way as the bins."""
import csv, math, sys
path = sys.argv[1]
rows = list(csv.DictReader(open(path)))
bins = {1: "Pass", 2: "Contact", 3: "Leakage", 4: "Logic", 5: "Speed"}
grid = {(int(r["die_x"]), int(r["die_y"])): int(r["bin"]) for r in rows}
for y in range(10, -11, -1):
    print(" ".join("." if grid.get((x, y)) == 1 else str(grid.get((x, y), " ")) for x in range(-10, 11)))
good = sum(b == 1 for b in grid.values()); y = good / len(grid)
print(f"\n{good} good of {len(grid)} dies, yield {100*y:.1f} %, D0 = {-math.log(y)/0.81:.2f} per cm2")
for b, name in bins.items():
    n = sum(v == b for v in grid.values()); print(f"bin {b} {name:8s} {n:4d}  {100*n/len(grid):5.1f} %")
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    col = {1: "#BFE3C0", 2: "#2B2B2B", 3: "#E4572E", 4: "#3D7DD8", 5: "#F2B134"}
    fig, ax = plt.subplots(figsize=(6.4, 6.4))
    for (x, yy), b in grid.items(): ax.add_patch(plt.Rectangle((x-.5, yy-.5), .94, .94, color=col[b]))
    ax.add_patch(plt.Circle((0, 0), 100/9, fill=False, color="#2C4A7C", lw=2)); ax.set_xlim(-11.5, 11.5); ax.set_ylim(-11.5, 11.5); ax.set_aspect("equal")
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=col[b], label=bins[b]) for b in bins], ncol=5, loc="upper center", bbox_to_anchor=(.5, -.05), frameon=False, fontsize=9)
    ax.set_title(path.rsplit("/", 1)[-1]); fig.savefig(path[:-4] + ".png", dpi=130, bbox_inches="tight"); print("saved", path[:-4] + ".png")
except ImportError: print("(no matplotlib: text map only)")
