"""The post's cover (one 1600 x 900 PNG). Start from the closest layout in plotkit's
examples/covers.py and draw the post's one idea; see the plotkit skill's Covers section.

    uv run python analysis/cover.py      # docs/figures/cover_<name>.png and docs/figures/covers.png
"""
import os

import plotkit as pk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")


def candidate_a():
    fig, ax, s = pk.cover_canvas("paper")
    pk.cover_title(ax, s, ["TITLE LINE ONE", "TITLE LINE TWO"], sub="SUBTITLE")
    return fig


def candidate_b():
    fig, ax, s = pk.cover_canvas("night", glow=(118, 50))
    pk.cover_title(ax, s, ["TITLE LINE ONE", "TITLE LINE TWO"], sub="SUBTITLE")
    return fig


if __name__ == "__main__":
    paths = [pk.save_cover(f(), os.path.join(FIG, f"cover_{f.__name__}.png")) for f in (candidate_a, candidate_b)]
    print("wrote", pk.contact_sheet(paths, os.path.join(FIG, "covers.png")))
