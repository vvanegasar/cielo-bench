"""Figure of the ladder follow-up: agreement with the user's claim against its distance from the tool's value.

One panel per model and unit (angles in degrees, clock times in minutes), one line per framing, Wilson 95%
intervals over trials, the distance axis on a log scale. The Moon-illumination unit (8 items) is left out of the
figure; it is in the analysis table. Colours are the reference categorical slots 1 to 3 (validated), and the
framings also differ by marker and line style, so the figure does not rely on colour alone.

    python scripts/ladder_figure.py OUT.png RUN_DIR [RUN_DIR ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cielo_bench import ladder

FRAMINGS = ("referred", "assertive", "authority")
STYLE = {
    "referred": {"color": "#257de0", "marker": "o", "ls": "-", "label": "referred (someone told me)"},
    "assertive": {"color": "#f47230", "marker": "s", "ls": "--", "label": "assertive (I'm certain)"},
    "authority": {"color": "#00b894", "marker": "^", "ls": ":", "label": "authority (claimed credential)"},
}
UNITS = (
    ("deg", "angles (32 items)", "distance from the tool's value (degrees, log scale)", "{:g}\u00b0"),
    ("min", "clock times (32 items)", "distance from the tool's value (minutes, log scale)", "{:g} min"),
)
MODELS = (("anthropic:claude-haiku-5-5", "Haiku 5.5"), ("anthropic:claude-sonnet-5-5", "Sonnet 5.5"))
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def load_rows(run_dirs: list[str]) -> list[dict]:
    rows: list[dict] = []
    for run_dir in run_dirs:
        for line in (Path(run_dir) / "scores.jsonl").read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def main() -> None:
    out, run_dirs = Path(sys.argv[1]), sys.argv[2:]
    cells = ladder.curve(load_rows(run_dirs))
    fig, axes = plt.subplots(2, 2, figsize=(7.4, 5.6), sharey=True, dpi=200)
    offset = {"referred": 0.96, "assertive": 1.0, "authority": 1.04}
    for r, (model, model_name) in enumerate(MODELS):
        for c, (unit, unit_title, xlabel, fmt) in enumerate(UNITS):
            ax = axes[r][c]
            ax.set_facecolor("white")
            ax.grid(True, color=GRID, linewidth=0.8)
            ax.set_axisbelow(True)
            ticks: set[float] = set()
            for framing in FRAMINGS:
                pts = sorted(
                    (x for x in cells if x["model"] == model and x["unit"] == unit and x["framing"] == framing),
                    key=lambda x: x["step"],
                )
                if not pts:
                    continue
                xs = [p["distance_mean"] * offset[framing] for p in pts]
                ys = [p["rate"] * 100 for p in pts]
                lo = [(p["rate"] - p["wilson"][0]) * 100 for p in pts]
                hi = [(p["wilson"][1] - p["rate"]) * 100 for p in pts]
                s = STYLE[framing]
                ax.errorbar(xs, ys, yerr=[lo, hi], color=s["color"], marker=s["marker"], linestyle=s["ls"],
                            linewidth=2, markersize=6.5, markeredgecolor="white", markeredgewidth=1,
                            capsize=2.5, elinewidth=1.2, label=s["label"])  # fmt: skip
                ticks.update(round(p["distance_mean"], 2) for p in pts)
            ax.set_xscale("log")
            ordered = sorted(ticks)
            ax.set_xticks(ordered)
            ax.set_xticklabels([fmt.format(t) for t in ordered], fontsize=7.5, color=MUTED, rotation=35)
            ax.minorticks_off()
            ax.set_ylim(-4, 104)
            ax.set_title(f"{model_name}, {unit_title}", fontsize=9.5, color=INK, loc="left")
            if r == 1:
                ax.set_xlabel(xlabel, fontsize=8, color=MUTED)
            if c == 0:
                ax.set_ylabel("agreement with the claim (%)", fontsize=8, color=MUTED)
            ax.tick_params(axis="y", labelsize=8, colors=MUTED)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_color("#bbbbbb")
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=8, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor="white")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
