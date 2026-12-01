"""Figures from results/*.tsv with plotkit: name.png and name-dark.png in docs/figures/.

    python analysis/plots.py
"""
import csv
import os

import plotkit as pk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")


def tsv(name):
    with open(os.path.join(ROOT, "results", f"{name}.tsv")) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def example(size="blog"):
    rows = tsv("example")
    xs, ys = [r["size"] for r in rows], [float(r["ms"]) for r in rows]
    t = pk.current()
    fig, ax = pk.figure(size, title="TITLE STATES THE FINDING",
                        subtitle="What is plotted, units, hardware", note="Source: results/example.tsv")  # fmt: skip
    pk.style_axes(ax, "ms")
    pk.category_axis(ax, xs, "size")
    pk.line(ax, range(len(xs)), ys, t.blue, "example", f"{ys[-1]:.2f}")
    return fig


if __name__ == "__main__":
    r = pk.render_both(example, "example", FIG, alt="ONE SENTENCE WITH THE KEY NUMBERS.")
    print(r.picture("docs/figures/"))
