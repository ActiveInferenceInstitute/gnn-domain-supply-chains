"""Generate the graphical abstract, evidence plates and registered figures.

Every displayed number is read from the committed evidence records at generation
time. The script is deterministic and offline; it writes:

* docs/manuscript/figures/*.png (RGB, white background, >=1800 px wide)
* docs/manuscript/00a_plate.md ... 00d_plate.md
* the registered image lines inside the manuscript chapters
* docs/manuscript/figures/figure_registry.json
* docs/manuscript/config.yaml
"""

from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import matplotlib
import yaml
from PIL import Image

matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"
SPEC = json.loads((ROOT / "scripts/edition.json").read_text())
RECORD = json.loads((ROOT / "publication.json").read_text())

INK = "#102d42"
MUTED = "#465d70"
RULE = "#ccd7de"
WHITE = "#ffffff"
ACCENT = SPEC["color"]
LIGHT = SPEC["light"]
TEAL = "#006e69"
SLATE = "#465d70"
BLUE = "#1f5f8b"
PURPLE = "#6b4fa1"
POLICY_COLORS = {
    "Base stock": SLATE,
    "Forecast": ACCENT,
    "Belief + report": TEAL,
    "Belief only": PURPLE,
}
POLICY_MARKERS = {
    "Base stock": "o",
    "Forecast": "s",
    "Belief + report": "D",
    "Belief only": "^",
}

matplotlib.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.edgecolor": RULE,
        "axes.linewidth": 0.8,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "figure.facecolor": WHITE,
        "axes.facecolor": WHITE,
        "savefig.facecolor": WHITE,
    }
)


def load(name: str):
    return json.loads((ROOT / name).read_bytes())


def fmt(value: float, digits: int = 4) -> str:
    return format(value, f".{digits}g")


def label_num(value: float, digits: int = 4) -> str:
    text = fmt(value, digits)
    return text.replace("-", "−")


def save_figure(fig: Figure, name: str, width: int, height: int) -> None:
    canvas = FigureCanvasAgg(fig)
    canvas.draw()
    buf = canvas.buffer_rgba()
    im = Image.frombytes("RGBA", canvas.get_width_height(), buf).convert("RGB")
    if im.size != (width, height):
        raise ValueError(f"Unexpected size for {name}: {im.size} != {(width, height)}")
    if im.getpixel((0, 0)) != (255, 255, 255):
        raise ValueError(f"Non-white corner in {name}")
    im.save(FIG / name)


def new_figure(width: int, height: int, dpi: int = 150) -> Figure:
    return Figure(figsize=(width / dpi, height / dpi), dpi=dpi, facecolor=WHITE)


def top_rule(fig: Figure, y: float = 0.985, color: str = ACCENT) -> None:
    line = matplotlib.lines.Line2D(
        [0.035, 0.965], [y, y], transform=fig.transFigure, color=color, lw=3.2
    )
    fig.add_artist(line)


def header(
    fig: Figure,
    kicker: str,
    title: str,
    subtitle: str,
    right: str,
    *,
    title_size: int = 21,
) -> None:
    top_rule(fig)
    fig.text(0.038, 0.958, kicker.upper(), color=ACCENT, weight="bold", size=10)
    fig.text(0.962, 0.958, right, color=MUTED, size=9.5, ha="right")
    fig.text(0.038, 0.914, title, color=INK, weight="bold", size=title_size)
    fig.text(0.038, 0.872, subtitle, color=MUTED, size=10.5)


def wrap(text: str, width: int = 95) -> str:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if len(trial) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return "\n".join(lines)


def takeaway_box(
    fig: Figure,
    text: str,
    label: str = "TAKEAWAY",
    y: float = 0.04,
    height: float = 0.105,
    wrap_chars: int = 135,
    color: str = ACCENT,
    facecolor: str = "#f7f3ed",
) -> None:
    band = Rectangle(
        (0.038, y),
        0.924,
        height,
        transform=fig.transFigure,
        facecolor=facecolor,
        edgecolor=RULE,
        lw=0.8,
    )
    fig.patches.append(band)
    fig.text(0.052, y + height - 0.018, label, color=color, weight="bold", size=9.2, va="top")
    fig.text(
        0.052,
        y + height - 0.048,
        wrap(text, wrap_chars),
        color=INK,
        size=9.8,
        va="top",
        linespacing=1.32,
    )


# ---------------------------------------------------------------------------
# Cover graphical abstract


def draw_cover():
    width, height = 2200, 1320
    fig = new_figure(width, height)
    heading = RECORD.get("heading", "")
    if not heading:
        raise ValueError("publication.json needs a heading")
    vs = load("evidence/validation-summary.json")
    ps = load("evidence/public-summary.json")
    p1 = load("studies/primary/design.json")
    p2 = load("studies/second/design.json")
    n_val = vs["primary"]["phases"]["mechanism"]["n"]
    n_pub = ps["studies"]["primary"]["phases"]["mechanism"]["n"]
    if not (
        vs["primary"]["phases"]["stress"]["n"] == n_val
        and vs["second"]["phases"]["stress"]["n"] == n_val
        and ps["studies"]["second"]["phases"]["mechanism"]["n"] == n_pub
    ):
        raise ValueError("Sample size mismatch in summaries")
    val_i = vs["primary"]["phases"]["mechanism"]["gain"]
    val_ii = vs["second"]["phases"]["mechanism"]["gain"]
    pub_i = ps["studies"]["primary"]["phases"]["mechanism"]["gain"]
    pub_ii = ps["studies"]["second"]["phases"]["mechanism"]["gain"]
    stress_vals = [
        vs["primary"]["phases"]["stress"]["gain"],
        vs["second"]["phases"]["stress"]["gain"],
        ps["studies"]["primary"]["phases"]["stress"]["gain"],
        ps["studies"]["second"]["phases"]["stress"]["gain"],
    ]
    stress_ties = [
        vs["primary"]["phases"]["stress"]["ties"],
        vs["second"]["phases"]["stress"]["ties"],
        ps["studies"]["primary"]["phases"]["stress"]["ties"],
        ps["studies"]["second"]["phases"]["stress"]["ties"],
    ]
    if any(v[0] != 0 or v[1] != 0 for v in stress_vals) or any(t != n_val for t in stress_ties):
        raise ValueError("Unexpected stress tie record")
    changed_stress = [
        vs["primary"]["phases"]["stress"]["actions_changed"],
        vs["second"]["phases"]["stress"]["actions_changed"],
        ps["studies"]["primary"]["phases"]["stress"]["changed"],
        ps["studies"]["second"]["phases"]["stress"]["changed"],
    ]
    if any(changed_stress):
        raise ValueError("Stress outputs changed")
    waste = vs["second"]["phases"]["mechanism"]["endpoints"]["discarded"]
    primary_params = p1["parameters"]
    primary_settings = p1["settings"]
    second_params = p2["parameters"]
    second_settings = p2["settings"]

    top_rule(fig, y=0.982)
    fig.text(
        0.035,
        0.952,
        ("GNN   /   " + RECORD["category"]).upper(),
        color=ACCENT,
        weight="bold",
        size=11.5,
    )
    fig.text(
        0.965,
        0.952,
        SPEC["id"] + "   /   " + RECORD["version"],
        color=INK,
        size=11.5,
        ha="right",
    )
    fig.text(0.035, 0.902, heading, color=INK, weight="bold", size=25.5)
    fig.text(
        0.035,
        0.858,
        "Two linked synthetic paired studies: a report-timing decision against the replenishment clock and a nine-day expiry-and-substitution shop episode",
        color=MUTED,
        size=10.4,
    )

    # Left column: two mechanism schematics.
    fig.text(0.035, 0.812, "MECHANISM", color=ACCENT, weight="bold", size=9.5)
    ax1 = fig.add_axes([0.035, 0.555, 0.435, 0.225])
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    ax1.axis("off")
    ax1.add_patch(
        FancyBboxPatch(
            (0.0, 0.0),
            1.0,
            1.0,
            boxstyle="round,pad=0.012,rounding_size=0.02",
            facecolor="#f6f1ea",
            edgecolor=LIGHT,
            lw=1.2,
        )
    )
    ax1.text(0.04, 0.86, "I  Report timing vs replenishment clock", fontsize=10.2, weight="bold", color=INK, va="center")
    due = primary_params["due"]
    mech_lead = primary_params["lead"]
    lag = primary_params["report_lag"]
    stress_lead = primary_settings["stress"]["lead"]
    stress_lag = primary_settings["stress"]["report_lag"]
    mech_latest = due - mech_lead - lag
    stress_latest = due - stress_lead - stress_lag
    ax1.plot([0.13, 0.93], [0.38, 0.38], color=SLATE, lw=2.4)
    tick_labels = {0: "0", stress_latest: f"{stress_latest}", mech_latest: f"{mech_latest}", due: f"{due}"}
    for week, text in tick_labels.items():
        x = 0.13 + 0.80 * week / due
        ax1.plot([x, x], [0.325, 0.43], color=SLATE, lw=1.3)
        ax1.text(x, 0.22, text, ha="center", va="top", fontsize=8.2, color=MUTED)
    ax1.scatter([0.13], [0.38], s=42, color=SLATE, zorder=3)
    ax1.scatter([0.13 + 0.80 * mech_latest / due], [0.38], s=58, color=TEAL, marker="D", zorder=4)
    ax1.scatter([0.13 + 0.80 * due / due], [0.38], s=58, color=ACCENT, marker="s", zorder=4)
    ax1.text(0.13, 0.65, "opening snapshot", fontsize=8.0, color=SLATE, ha="left")
    ax1.text(0.13 + 0.80 * mech_latest / due, 0.65, f"mechanism latest s*={mech_latest}", fontsize=8.0, color=TEAL, ha="center")
    ax1.text(0.93, 0.65, f"service D={due}", fontsize=8.0, color=ACCENT, ha="right")
    ax1.text(
        0.035,
        0.06,
        f"Stress (lead {stress_lead}, lag {stress_lag}, rho {primary_settings['stress']['persistence']}): latest snapshot {stress_latest} = opening; both arms coincide ({n_val} and {n_pub} ties).",
        fontsize=7.9,
        color=INK,
        va="bottom",
    )

    ax2 = fig.add_axes([0.035, 0.21, 0.435, 0.305])
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    ax2.add_patch(
        FancyBboxPatch(
            (0.0, 0.0),
            1.0,
            1.0,
            boxstyle="round,pad=0.012,rounding_size=0.02",
            facecolor="#f2f6f5",
            edgecolor="#b7d5d0",
            lw=1.2,
        )
    )
    ax2.text(0.04, 0.91, "II  Expiry and one-way substitution", fontsize=10.2, weight="bold", color=INK, va="center")
    ax2.add_patch(Rectangle((0.05, 0.36), 0.20, 0.40, facecolor="#e8ded2", edgecolor=SLATE, lw=1.2))
    ax2.add_patch(Rectangle((0.29, 0.36), 0.20, 0.40, facecolor="#d9ece9", edgecolor=TEAL, lw=1.2))
    ax2.text(0.15, 0.68, "Product 1", ha="center", fontsize=8.3, color=INK, weight="bold")
    ax2.text(0.15, 0.58, "preferred", ha="center", fontsize=7.8, color=MUTED)
    ax2.text(0.39, 0.68, "Product 2", ha="center", fontsize=8.3, color=INK, weight="bold")
    ax2.text(0.39, 0.58, "substitute", ha="center", fontsize=7.8, color=MUTED)
    ax2.text(0.15, 0.43, "unmet D1", ha="center", fontsize=8.0, color=SLATE)
    ax2.text(0.39, 0.43, "spare stock", ha="center", fontsize=8.0, color=TEAL)
    ax2.add_patch(FancyArrowPatch((0.29, 0.50), (0.25, 0.50), arrowstyle="-|>", mutation_scale=14, color=TEAL, lw=2.0))
    ax2.text(0.54, 0.74, "S = A · min{(D1 - I1)+,", fontsize=8.4, color=TEAL, weight="bold", va="center")
    ax2.text(0.54, 0.63, "        (I2 - D2)+}", fontsize=8.4, color=TEAL, weight="bold", va="center")
    ax2.text(0.54, 0.44, "accepted substitution reduces\nshortage and leftover stock", fontsize=7.9, color=INK, va="center", linespacing=1.25)
    ax2.text(0.05, 0.19, "old stock expires at closing; unsold fresh carries 1 day", fontsize=7.8, color=MUTED)
    ax2.text(
        0.04,
        0.06,
        f"Mechanism acceptance {fmt(second_params['acceptance'])} / capacity {second_params['capacity']} vs stress {fmt(second_settings['stress']['acceptance'])} / {second_settings['stress']['capacity']}; discarded units +{fmt(waste[0])} (SE {fmt(waste[1])}).",
        fontsize=7.9,
        color=INK,
        va="bottom",
    )

    # Right column: headline evidence tiles.
    fig.text(0.505, 0.812, "HEADLINE EVIDENCE", color=ACCENT, weight="bold", size=9.5)

    def tile(y, big, caption, detail, color=ACCENT):
        rect = Rectangle((0.502, y), 0.463, 0.135, transform=fig.transFigure, facecolor=WHITE, edgecolor=RULE, lw=0.8)
        fig.patches.append(rect)
        fig.text(0.518, y + 0.085, big, fontsize=22, weight="bold", color=color, va="center")
        fig.text(0.518, y + 0.045, caption, fontsize=10.2, weight="bold", color=INK, va="center")
        fig.text(0.518, y + 0.012, detail, fontsize=8.6, color=MUTED, va="bottom")

    tile(
        0.665,
        "0",
        "Mean stress gain · both studies",
        f"{int(stress_ties[0])}/{int(n_val)} ties in validation and {int(stress_ties[2])}/{int(n_pub)} in replication · 0 output changes",
        color=TEAL,
    )
    tile(
        0.515,
        f"{fmt(val_ii[0], 4)} ± {val_ii[1]:.3f}",
        "Study II mechanism gain · shop cost units per episode",
        f"Validation: {vs['second']['phases']['mechanism']['wins']} wins / {vs['second']['phases']['mechanism']['losses']} losses of {n_val} · discarded units +{fmt(waste[0], 3)} (SE {waste[1]:.3f})",
        color=ACCENT,
    )
    tile(
        0.365,
        f"{fmt(val_i[0], 4)} ± {val_i[1]:.3f}",
        "Study I mechanism gain · inventory + report cost units per episode",
        f"Validation: {vs['primary']['phases']['mechanism']['wins']} wins / {vs['primary']['phases']['mechanism']['losses']} losses of {n_val} · replication {fmt(pub_i[0], 3)} ± {pub_i[1]:.3f}",
        color=ACCENT,
    )

    # Mini paired evidence forest on the lower right.
    ax3 = fig.add_axes([0.52, 0.115, 0.445, 0.205])
    ax3.set_xlim(-3.4, 22.5)
    ax3.set_ylim(0.15, 3.95)
    ax3.axis("off")
    ax3.plot([0, 0], [0.35, 3.45], color=SLATE, lw=0.9, ls="--")
    rows = [
        ("Study II · validation", val_ii, 3.0, ACCENT, "o"),
        ("Study II · replication", pub_ii, 2.30, ACCENT, "D"),
        ("Study I · validation", val_i, 1.45, TEAL, "o"),
        ("Study I · replication", pub_i, 0.75, TEAL, "D"),
    ]
    for text, gain, ypos, color, marker in rows:
        ax3.text(-0.6, ypos, text, ha="right", va="center", fontsize=7.9, color=INK)
        ax3.errorbar(gain[0], ypos, xerr=1.96 * gain[1], fmt=marker, color=color, capsize=2.2, ms=4.8, lw=1.4)
        ax3.text(
            min(21.8, gain[0] + 1.96 * gain[1] + 0.45),
            ypos,
            f"{fmt(gain[0], 4)} ± {gain[1]:.3f}",
            va="center",
            fontsize=7.9,
            color=color,
        )
    ax3.text(-3.4, 3.72, "Mechanism gains with 95% paired intervals (labels give mean ± SE; units differ by study)", fontsize=8.4, color=INK, weight="bold")
    ax3.text(-3.4, 0.20, "Stress and restored rows are exact zero ties in both cohorts", fontsize=7.8, color=MUTED)

    footer = (
        f"Synthetic paired simulations only; no field validation. Validation: n={n_val} fresh worlds per study and setting. "
        f"Prospective replication: n={n_pub} shared labels per study. Values are mean ± SE in tiles; forest whiskers span ±1.96 SE. "
        "Units per replenishment or shop episode."
    )
    fig.text(0.035, 0.078, wrap(footer, 142), fontsize=8.2, color=MUTED, va="top", linespacing=1.35)
    fig.text(
        0.035,
        0.020,
        "Sources: evidence/validation-summary.json, evidence/public-summary.json, studies/*/design.json; full trace in paper/receipt.json and docs/claims.md.",
        fontsize=7.4,
        color=MUTED,
    )
    save_figure(fig, "cover.png", width, height)


# ---------------------------------------------------------------------------
# Frontmatter plates


def plate_payloads():
    pilot = load("evidence/pilot.json")
    keys = ["base_stock", "forecast", "belief", "belief_masked"]
    labels = pilot["panels"][0]["labels"]
    cfg = pilot["design"]["config"]
    n = len(pilot["episodes"])
    weeks = pilot["episodes"][0]["conditions"]["belief"]["scores"]["evaluation_weeks"]

    def series(metric):
        values = []
        errors = []
        for key in keys:
            vals = [
                (ep["conditions"][key]["scores"][metric][-1]
                 if metric == "variance_ratio"
                 else ep["conditions"][key]["peak_retailer_backlog"]
                 if metric == "peak_retailer_backlog"
                 else ep["conditions"][key]["scores"][metric])
                for ep in pilot["episodes"]
            ]
            mean = sum(vals) / len(vals)
            se = (sum((v - mean) ** 2 for v in vals) / (len(vals) - 1) / len(vals)) ** 0.5
            values.append(mean)
            errors.append(se)
        return values, errors

    def paired(a, b, metric):
        vals = []
        for ep in pilot["episodes"]:
            va = ep["conditions"][a]["scores"][metric]
            vb = ep["conditions"][b]["scores"][metric]
            if metric == "variance_ratio":
                va, vb = va[-1], vb[-1]
            vals.append(va - vb)
        mean = sum(vals) / len(vals)
        se = (sum((v - mean) ** 2 for v in vals) / (len(vals) - 1) / len(vals)) ** 0.5
        return mean, se, min(vals), max(vals)

    panels = []
    for i, panel in enumerate(pilot["panels"], 1):
        metric = ["variance_ratio", "total_cost", "immediate_fill_rate", "peak_retailer_backlog"][i - 1]
        values, errors = series(metric)
        for a, b in zip(values, panel["values"]):
            if abs(a - b) > 1e-7 * max(1.0, abs(b)):
                raise ValueError(("Pilot panel mismatch", i, a, b))
        panels.append(dict(panel=panel, values=values, errors=errors, n=n, weeks=weeks, cfg=cfg))

    fill_pair = paired("belief", "belief_masked", "immediate_fill_rate")
    cost_pair = paired("belief", "belief_masked", "total_cost")
    var_pair = paired("belief", "belief_masked", "variance_ratio")
    cost_forecast = paired("belief", "forecast", "total_cost")
    return panels, fill_pair, cost_pair, var_pair, cost_forecast


def draw_plate(k: int, data, fill_pair, cost_pair, var_pair, cost_forecast):
    width, height = 1800, 1260
    fig = new_figure(width, height)
    panel = data["panel"]
    values = data["values"]
    errors = data["errors"]
    labels = panel["labels"]
    n = data["n"]
    weeks = data["weeks"]
    title = panel["title"]
    extra = {
        1: f"Forecast amplification is {fmt(values[1] / values[3], 3)}x the belief-only value ({fmt(values[1], 5)} vs {fmt(values[3], 5)}); paid reports do not lower it further ({fmt(values[2], 5)}).",
        2: f"Base stock costs {fmt(values[0], 5)} credits; paid reports add {fmt(cost_pair[0], 5)} ± {fmt(cost_pair[1], 3)} credits per path versus belief-only (paired range {fmt(cost_pair[2], 3)} to {fmt(cost_pair[3], 3)}).",
        3: f"Belief policies fill at least 99% of requested units immediately; belief+report minus belief-only = {fmt(fill_pair[0] * 100, 3)} ± {fmt(fill_pair[1] * 100, 3)} percentage points.",
        4: f"Base stock peaks at {fmt(values[0], 5)} items per path versus {fmt(values[3], 5)} for belief-only; value is each path's maximum before averaging.",
    }[k]
    subtitle = f"{panel['unit']} · {n} matched demand paths · {weeks} scored weeks per path · mean ± 1 SE"
    if k == 3:
        subtitle = f"{panel['unit']} · {n} matched demand paths · {weeks} scored weeks per path · percent labels, mean ± 1 SE"
    header(
        fig,
        "GNN / Supply networks",
        title,
        subtitle,
        f"PLATE {k:02d} / 04",
        title_size=22,
    )

    ax = fig.add_axes([0.195, 0.255, 0.585, 0.555])
    ax.set_facecolor(WHITE)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(RULE)
    ax.set_axisbelow(True)
    ypos = list(range(len(labels) - 1, -1, -1))
    logx = k == 1
    if logx:
        ax.set_xscale("log")
        ax.set_xlim(1.0, 200.0)
        ax.set_xticks([1, 10, 100], ["1", "10", "100"])
        ax.set_xlabel("Order variance ratio (orders / demand; log scale)", fontsize=11.2, labelpad=8)
    else:
        if k == 3:
            lo, hi = 0.70, 1.00
            ticks = [0.70, 0.80, 0.90, 1.00]
            fmt_tick = lambda x: f"{x:.0%}"
            xlabel = "Immediate fill rate (share of requested units; axis 0.70-1.00)"
        elif k == 2:
            lo, hi = 0.0, 7400.0
            ticks = [0, 2000, 4000, 6000]
            fmt_tick = lambda x: f"{x:,.0f}"
            xlabel = "Mean evaluated inventory cost (simulation credits per path)"
        else:
            lo, hi = 0.0, 6.0
            ticks = [0, 2, 4, 6]
            fmt_tick = lambda x: f"{x:.0f}"
            xlabel = "Peak weekly retailer backlog (items per path)"
        ax.set_xlim(lo, hi)
        ax.set_xticks(ticks, [fmt_tick(t) for t in ticks])
        ax.set_xlabel(xlabel, fontsize=11.2, labelpad=8)
        ax.grid(axis="x", color="#e3eaee", lw=0.8)
        if k in (2, 4):
            ax.axvline(0, color=SLATE, lw=1.0)

    ax.tick_params(axis="x", labelsize=10.5, pad=7)
    ax.set_yticks(ypos, labels)
    ax.tick_params(axis="y", labelsize=12, pad=8)
    from matplotlib.transforms import blended_transform_factory

    label_transform = blended_transform_factory(ax.transAxes, ax.transData)
    for y, name, value, err in zip(ypos, labels, values, errors):
        color = POLICY_COLORS[name]
        marker = POLICY_MARKERS[name]
        ax.plot(
            [1 if logx else 0, value],
            [y, y],
            color=color,
            alpha=0.30,
            lw=5.2,
            solid_capstyle="round",
            zorder=1,
        )
        ax.errorbar(
            value,
            y,
            xerr=1.96 * err,
            fmt=marker,
            color=color,
            ms=9.5,
            capsize=4,
            lw=2.0,
            markeredgecolor=WHITE,
            markeredgewidth=1.2,
            zorder=4,
        )
        if k == 3:
            label = f"{value * 100:.3f}% ± {err * 100:.3f} pp"
        else:
            label = f"{fmt(value, 5)} ± {fmt(err, 3)}"
        ax.text(
            1.035,
            y,
            label,
            transform=label_transform,
            va="center",
            ha="left",
            fontsize=10.6,
            color=INK,
            clip_on=False,
        )
    takeaway_box(fig, extra, y=0.04, height=0.11, wrap_chars=125)
    save_figure(fig, f"panel-{k}.png", width, height)


def plate_captions(panels, fill_pair, cost_pair):
    p = [d["panel"] for d in panels]
    v = [d["values"] for d in panels]
    n = panels[0]["n"]
    w = panels[0]["weeks"]
    caps = [
        f"Factory order amplification (order variance / demand variance) over {n} matched synthetic paths ({w} scored weeks each; mean ± 1 SE). Belief-only reaches {fmt(v[0][3], 5)} versus {fmt(v[0][1], 5)} under the adaptive forecast and {fmt(v[0][2], 5)} with paid reports; base stock stays at {fmt(v[0][0], 5)}. Whiskers in the figure span 1.96 standard errors.",
        f"Evaluated inventory costs over {n} matched paths ({w} scored weeks; simulation credits, mean ± 1 SE). Base stock costs {fmt(v[1][0], 5)} with {v[2][0] * 100:.2f}% immediate fill; belief-only costs {fmt(v[1][3], 5)} and belief+report {fmt(v[1][2], 5)}, so buying reports adds {fmt(cost_pair[0], 5)} credits per path (paired range {fmt(cost_pair[2], 3)} to {fmt(cost_pair[3], 3)}). Whiskers span 1.96 standard errors.",
        f"Immediate retailer fill within the request week (share of requested units; {n} matched paths; mean ± 1 SE). Belief-only fills {v[2][3] * 100:.2f}%, belief+report {v[2][2] * 100:.2f}%, the adaptive forecast {v[2][1] * 100:.2f}% and base stock {v[2][0] * 100:.2f}%; the paid-report difference is {fmt(fill_pair[0], 4)} in share units. Whiskers span 1.96 standard errors.",
        f"Peak weekly retailer backlog per path (items; {n} matched paths; mean ± 1 SE). Each path contributes its largest deficit before averaging: base stock {fmt(v[3][0], 5)}, adaptive forecast {fmt(v[3][1], 5)}, belief+report {fmt(v[3][2], 5)} and belief-only {fmt(v[3][3], 5)}; backlog excludes queues elsewhere in the chain. Whiskers span 1.96 standard errors.",
    ]
    alts = [
        f"Horizontal dot plot on a log scale of order variance divided by demand variance for four policies on {n} matched paths: base stock {fmt(v[0][0], 5)}, adaptive forecast {fmt(v[0][1], 5)}, belief plus report {fmt(v[0][2], 5)}, belief only {fmt(v[0][3], 5)}; whiskers show 1.96 standard errors and direct labels give mean and standard error. The forecast ratio is {fmt(v[0][1] / v[0][3], 3)} times the belief-only ratio.",
        f"Horizontal dot plot of mean simulation credits per path on {n} matched paths: base stock {fmt(v[1][0], 5)} with {v[2][0] * 100:.1f}% immediate fill, adaptive forecast {fmt(v[1][1], 5)}, belief plus report {fmt(v[1][2], 5)}, belief only {fmt(v[1][3], 5)}; whiskers show 1.96 standard errors; paid reports add {fmt(cost_pair[0], 5)} credits per path over belief-only.",
        f"Horizontal dot plot of immediate fill rate (share of requested units) on {n} matched paths: base stock {v[2][0] * 100:.2f}%, adaptive forecast {v[2][1] * 100:.2f}%, belief plus report {v[2][2] * 100:.2f}%, belief only {v[2][3] * 100:.2f}%; whiskers show 1.96 standard errors; the axis covers 70 to 100 percent.",
        f"Horizontal dot plot of peak retailer backlog in items per path on {n} matched paths: base stock {fmt(v[3][0], 5)}, adaptive forecast {fmt(v[3][1], 5)}, belief plus report {fmt(v[3][2], 5)}, belief only {fmt(v[3][3], 5)}; whiskers show 1.96 standard errors.",
    ]
    return caps, alts


# ---------------------------------------------------------------------------
# Robustness / extension / held-out figures


def draw_panel5():
    width, height = 1900, 1050
    fig = new_figure(width, height)
    data = load("evidence/robustness.json")
    scenarios = data["outputs"]["price_scenarios"]
    paths = data["inputs"]["matched_paths"]
    n = len(paths)
    weeks = next(iter(paths.values()))["scoring_weeks"]
    prices = [row["price"] for row in scenarios]
    means = [row["mean_cost_difference"] for row in scenarios]
    errors = []
    for row in scenarios:
        vals = list(row["cost_differences_by_seed"].values())
        mean = sum(vals) / len(vals)
        se = (sum((v - mean) ** 2 for v in vals) / (len(vals) - 1) / len(vals)) ** 0.5
        errors.append(se)
    if any(abs(a - c) > 1e-9 for a, c in zip(means, data["panel"]["values"])):
        raise ValueError("Robustness panel mismatch")
    header(
        fig,
        "GNN / Supply networks",
        "Cost of repricing periodic reports",
        f"Extra credits per path (with reports minus masked; positive favors masking) · {n} matched paths · {weeks} scored weeks · mean ± 1 SE",
        "FOLLOW-UP",
    )
    ax = fig.add_axes([0.09, 0.215, 0.57, 0.60])
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.axhline(0, color=SLATE, lw=1.0, ls="--")
    ax.errorbar(
        prices,
        means,
        yerr=errors,
        color=ACCENT,
        marker="o",
        ms=8,
        lw=2.0,
        capsize=5,
        zorder=3,
    )
    ax.plot(prices, means, color=ACCENT, lw=1.2, alpha=0.65, zorder=2)
    for price, value, se in zip(prices, means, errors):
        ax.annotate(
            f"{fmt(value)} ± {fmt(se, 3)}",
            (price, value),
            textcoords="offset points",
            xytext=(0, 12 if price not in (2, 4) else -18),
            ha="center",
            fontsize=10,
            color=INK,
        )
    ax.set_xlabel("Report price (credits per report; observed schedule holds purchases fixed)", fontsize=11.5, labelpad=8)
    ax.set_ylabel("Mean extra credits per path (report − masked)", fontsize=11.5, labelpad=8)
    ax.set_xticks(prices, [f"{p:g}" for p in prices])
    ax.tick_params(labelsize=10.5, pad=7)
    ax.set_ylim(-10, 315)
    ax.grid(axis="y", color="#e3eaee", lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Mean paired difference and standard error", loc="left", fontsize=12, weight="bold", pad=10)

    ax2 = fig.add_axes([0.72, 0.24, 0.225, 0.575])
    for spine in ax2.spines.values():
        spine.set_visible(False)
    y = list(range(len(scenarios)))
    more = [row["more_costly_paths"] for row in scenarios]
    less = [row["less_costly_paths"] for row in scenarios]
    equal = [row["equal_cost_paths"] for row in scenarios]
    bar_more = ax2.barh(y, more, color=ACCENT, height=0.55, label="more costly")
    bar_less = ax2.barh(y, less, left=more, color=TEAL, height=0.55, label="less costly")
    bar_equal = ax2.barh(y, equal, left=[m + l for m, l in zip(more, less)], color="#b9c7cf", height=0.55, label="equal")
    for i, (m, l, e) in enumerate(zip(more, less, equal)):
        ax2.text(m / 2, i, f"{m}", ha="center", va="center", color=WHITE, fontsize=10, weight="bold")
        if l:
            ax2.text(m + l / 2, i, f"{l}", ha="center", va="center", color=WHITE, fontsize=10, weight="bold")
        if e:
            ax2.text(m + l + e / 2, i, f"{e}", ha="center", va="center", color=INK, fontsize=10)
    ax2.set_yticks(y, [f"{row['price']:g}" for row in scenarios])
    ax2.set_xlim(0, n)
    ax2.set_xlabel("Paths (of 10)", fontsize=10.5, labelpad=7)
    ax2.set_ylabel("Price per report", fontsize=10.5, labelpad=6)
    ax2.tick_params(labelsize=10, pad=6)
    ax2.invert_yaxis()
    ax2.set_title("Direction by path", loc="left", fontsize=12, weight="bold", pad=10)
    ax2.legend(
        handles=[bar_more, bar_less, bar_equal],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.13),
        ncol=3,
        frameon=False,
        fontsize=8.8,
        handlelength=1.1,
        handletextpad=0.35,
        columnspacing=0.9,
    )

    subsidy = -data["outputs"]["break_even_price"]
    takeaway_box(
        fig,
        f"Free reports still add {fmt(means[0])} credits per path; mean break-even would require a {fmt(subsidy, 3)}-credit subsidy per report. "
        f"All {n} paths cost more at price ≥1 credit; {data['outputs']['scored_purchases']} scored purchases underlie the revaluation.",
        y=0.02,
        height=0.105,
        wrap_chars=132,
    )
    caption = (
        f"On {n} matched pilot paths, the observed periodic reporting schedule costs more on average even at a zero report price ({fmt(means[0])} extra credits per path, SE {fmt(errors[0], 3)}; "
        f"{scenarios[0]['more_costly_paths']} of {n} paths costlier). Mean extra cost rises from {fmt(means[0])} at price 0 to {fmt(means[-1])} at price 4 credits per report; "
        f"reach zero difference requires a subsidy of {fmt(subsidy, 3)} credits per report. Right-hand stacked bars show paths where reports cost more (brown), cost less (teal) or equally (grey). Positive values favor masking."
    )
    alt = (
        f"Paired line and bar figure over {n} matched paths. Left, mean extra credits per path with standard errors for report prices "
        + ", ".join(f"{p:g}: {fmt(v)}" for p, v in zip(prices, means))
        + f". Right, stacked bars count paths where reports cost more (brown), cost less (teal) or equally (grey) at each price. Break-even subsidy is {fmt(subsidy, 3)} credits per report."
    )
    save_figure(fig, "panel-5.png", width, height)
    return caption, alt


def draw_panel6():
    width, height = 1900, 1050
    fig = new_figure(width, height)
    data = load("evidence/extension.json")
    series = sorted(data["series"], key=lambda s: s["delay_weeks"])
    delays = [s["delay_weeks"] for s in series]
    means = [s["mean_delta"]["total"] for s in series]
    cis = [s["mean_total_delta_bootstrap_95"] for s in series]
    if any(abs(a - b) > 1e-9 for a, b in zip(means, data["plot"]["values"])):
        raise ValueError("Extension panel mismatch")
    n = len(data["seeds"])
    reports = series[0]["reports_per_path"]
    header(
        fig,
        "GNN / Supply networks",
        "Report cost under physical shipment delays",
        f"Report access minus masked reporting at fixed target coverage · {n} paired demand paths · {reports:g} reports per path · 95% bootstrap intervals",
        "CONTRAST",
    )
    ax = fig.add_axes([0.075, 0.225, 0.455, 0.59])
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.axvline(0, color=SLATE, lw=1.0, ls="--")
    y = list(range(len(series)))
    ax.errorbar(
        means,
        y,
        xerr=[[m - c[0] for m, c in zip(means, cis)], [c[1] - m for m, c in zip(means, cis)]],
        fmt="o",
        color=ACCENT,
        ms=8,
        lw=2.0,
        capsize=5,
    )
    for yi, m, c in zip(y, means, cis):
        ax.text(c[1] + 3, yi, f"{fmt(m, 5)} [{fmt(c[0], 5)}, {fmt(c[1], 5)}]", va="center", fontsize=9.6, color=INK)
    ax.set_yticks(y, [f"{d} wk" for d in delays])
    ax.set_ylim(-0.6, len(series) - 0.4)
    ax.invert_yaxis()
    ax.tick_params(labelsize=10.5, pad=7)
    ax.set_xlim(120, 330)
    ax.set_xlabel("Mean extra credits per path (report − masked; positive favors masking)", fontsize=11, labelpad=8)
    ax.set_title("Cost difference with 95% bootstrap interval", loc="left", fontsize=12, weight="bold", pad=10)
    ax.grid(axis="x", color="#e3eeea", lw=0.8)
    ax.set_axisbelow(True)

    ax2 = fig.add_axes([0.655, 0.225, 0.305, 0.59])
    for spine in ("top", "right"):
        ax2.spines[spine].set_visible(False)
    masked = [s["mean_immediate_fill_rate"]["masked"] for s in series]
    report = [s["mean_immediate_fill_rate"]["report"] for s in series]
    ax2.plot(delays, masked, marker="o", color=SLATE, lw=1.8, ms=7, label="Masked")
    ax2.plot(delays, report, marker="D", color=TEAL, lw=1.8, ms=7, label="Report access")
    for d, a, b in zip(delays, masked, report):
        ax2.text(
            d,
            max(a, b) + 0.025,
            f"{a:.3f} / {b:.3f}",
            ha="center",
            fontsize=8.6,
            color=INK,
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=1.0, alpha=0.88),
            zorder=6,
        )
    ax2.set_xticks(delays, [f"{d} wk" for d in delays])
    ax2.set_xlim(0.72, 4.42)
    ax2.set_ylim(0.48, 1.10)
    ax2.set_yticks([0.5, 0.75, 1.0], ["0.50", "0.75", "1.00"])
    ax2.tick_params(labelsize=10.2, pad=6)
    ax2.set_xlabel("Physical shipment delay", fontsize=10.8, labelpad=7)
    ax2.set_ylabel("Immediate fill rate (share of units)", fontsize=10.8, labelpad=7)
    ax2.set_title("Service under delay (masked / report)", loc="left", fontsize=12, weight="bold", pad=10)
    ax2.grid(axis="y", color="#e3eaee", lw=0.8)
    ax2.set_axisbelow(True)
    ax2.legend(loc="lower left", frameon=False, fontsize=9.0)

    takeaway_box(
        fig,
        f"Report access costs more than masking at every delay: {fmt(means[0])} to {fmt(max(means))} extra credits per path; all 95% intervals exclude zero. "
        f"Immediate fill falls from {masked[0]:.3f} to {masked[-1]:.3f} as delay lengthens, but report access changes fill by at most {fmt(max(abs(r - m) for r, m in zip(report, masked)), 2)} share units.",
        y=0.03,
        height=0.11,
        wrap_chars=132,
    )
    caption = (
        f"Mean report-access minus masked-report cost at fixed target coverage across {n} paired demand paths ({reports:g} reports per path). "
        + "; ".join(f"{d} wk: {fmt(m, 5)} extra credits per path (95% CI {fmt(c[0], 5)} to {fmt(c[1], 5)})" for d, m, c in zip(delays, means, cis))
        + ". Positive values favor masking; the right panel gives masked and report-access immediate fill rates."
    )
    alt = (
        f"Two-panel figure over {n} paired demand paths. Left, horizontal intervals of mean report-access minus masked cost: "
        + ", ".join(f"{d} week delay {fmt(m, 5)} extra credits per path (95% CI {fmt(c[0], 5)} to {fmt(c[1], 5)})" for d, m, c in zip(delays, means, cis))
        + ". Right, immediate fill rates decline with delay: masked "
        + ", ".join(f"{d} wk {a:.3f}" for d, a in zip(delays, masked))
        + " and report access "
        + ", ".join(f"{d} wk {b:.3f}" for d, b in zip(delays, report))
        + "."
    )
    save_figure(fig, "panel-6.png", width, height)
    return caption, alt


def draw_panel7():
    width, height = 2000, 1120
    fig = new_figure(width, height)
    data = load("evidence/generative.json")
    spec = data["spec"]
    held = data["phases"]["heldout"]
    dev = data["phases"]["development"]
    names = [spec["baseline"], spec["proposal"]] + [
        k for k in held["scores"] if k not in (spec["baseline"], spec["proposal"])
    ]
    pretty = [n.replace("_", " ") for n in names]
    n_dev, n_held = dev["n"], held["n"]
    rows = []
    for path in (ROOT / "evidence/evaluator.jsonl",):
        records = [json.loads(line) for line in path.read_bytes().splitlines()]
        for phase, group_n in (("development", n_dev), ("heldout", n_held)):
            subset = [r for r in records if r["phase"] == phase]
            if len(subset) != group_n:
                raise ValueError(("Evaluator count", phase, len(subset)))
            rows.append({k: sum(r["truth"]["outcomes"][k]["purchases"] for r in subset) / group_n for k in names})
    header(
        fig,
        "GNN / Supply networks",
        "Held-out performance of the stochastic four-stage chain",
        f"Mean simulation credits per chain (lower is better) · development n={n_dev} · held-out n={n_held} worlds · whiskers ±1.96 SE",
        "HELD OUT",
    )
    ax = fig.add_axes([0.17, 0.205, 0.78, 0.60])
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    y = list(range(len(names) - 1, -1, -1))
    for yi, name, label in zip(y, names, pretty):
        dmean, dse = dev["scores"][name]["mean"], dev["scores"][name]["se"]
        hmean, hse = held["scores"][name]["mean"], held["scores"][name]["se"]
        color = ACCENT if name == spec["proposal"] else SLATE if name == spec["baseline"] else TEAL if name == "base_stock" else PURPLE
        ax.errorbar(
            dmean,
            yi + 0.12,
            xerr=1.96 * dse,
            fmt="o",
            mfc=WHITE,
            mec=color,
            ecolor=color,
            ms=7,
            capsize=4,
            lw=1.6,
        )
        ax.errorbar(
            hmean,
            yi - 0.12,
            xerr=1.96 * hse,
            fmt="o",
            color=color,
            ms=7,
            capsize=4,
            lw=1.9,
        )
        ax.text(dmean - 1.96 * dse - 22, yi + 0.12, fmt(dmean, 5), ha="right", va="center", fontsize=9.5, color=MUTED)
        ax.text(hmean + 1.96 * hse + 22, yi - 0.12, fmt(hmean, 5), ha="left", va="center", fontsize=10.2, color=color, weight="bold")
    ax.set_yticks(y, pretty)
    ax.set_ylim(-0.6, len(names) - 0.4)
    ax.tick_params(axis="y", labelsize=11.5, pad=8)
    ax.tick_params(axis="x", labelsize=10.5, pad=7)
    ax.set_xlim(0, 1520)
    ax.set_xlabel("Mean simulation credits per chain (holding, backlog, missed-service and report costs; lower is better)", fontsize=11, labelpad=8)
    ax.grid(axis="x", color="#e3eaee", lw=0.8)
    ax.set_axisbelow(True)
    from matplotlib.lines import Line2D

    handles = [
        Line2D([], [], marker="o", color=SLATE, mfc=WHITE, ls="", label=f"Development (n={n_dev})"),
        Line2D([], [], marker="o", color=SLATE, ls="", label=f"Held-out (n={n_held})"),
    ]
    ax.legend(handles=handles, loc="lower left", frameon=False, fontsize=9.2)
    contrast = held["contrast"]
    dev_contrast = dev["contrast"]
    takeaway_box(
        fig,
        f"Preassigned adaptive minus periodic contrast: {fmt(dev_contrast['mean'])} credits (SE {fmt(dev_contrast['se'], 3)}) development and {fmt(contrast['mean'])} (SE {fmt(contrast['se'], 3)}) held out; "
        f"{contrast['favorable']}/{n_held} held-out worlds favor adaptive. Both rules buy {rows[0]['periodic']:.0f} reports per chain; base stock costs {fmt(held['scores']['base_stock']['mean'], 5)} credits.",
        y=0.03,
        height=0.11,
        wrap_chars=140,
    )
    caption = (
        f"Mean simulation credits per chain across {n_dev} development and {n_held} held-out worlds (mean ± 1.96 SE; lower is preferred). "
        f"The preassigned adaptive minus periodic contrast is {fmt(dev_contrast['mean'])} credits in development (SE {fmt(dev_contrast['se'], 3)}) and "
        f"{fmt(contrast['mean'])} credits held out (SE {fmt(contrast['se'], 3)}; {contrast['favorable']} favorable, {contrast['adverse']} adverse); "
        f"both rules average {rows[0]['periodic']:.0f} purchases per chain, while base stock averages {fmt(held['scores']['base_stock']['mean'], 5)} credits and EWMA {fmt(held['scores']['ewma']['mean'], 5)} credits."
    )
    alt = (
        f"Dot and interval plot of mean simulation credits per chain for four policies. Development n={n_dev}: "
        + ", ".join(f"{label} {fmt(dev['scores'][name]['mean'], 5)}" for name, label in zip(names, pretty))
        + f". Held-out n={n_held}: "
        + ", ".join(f"{label} {fmt(held['scores'][name]['mean'], 5)}" for name, label in zip(names, pretty))
        + f". Whiskers show 1.96 standard errors; paired adaptive minus periodic contrast is {fmt(contrast['mean'])} credits held out."
    )
    save_figure(fig, "panel-7.png", width, height)
    return caption, alt


# ---------------------------------------------------------------------------
# New evidence figures


def draw_design():
    width, height = 2100, 1220
    fig = new_figure(width, height)
    primary = load("evidence/primary.json")
    second = load("evidence/second.json")
    pilot = load("evidence/pilot.json")
    domain = load("evidence/domain-check.json")
    vs = load("evidence/validation-summary.json")
    ps = load("evidence/public-summary.json")
    exp1 = load("exploratory/primary.json")
    exp2 = load("exploratory/second.json")
    p1 = load("studies/primary/design.json")
    p2 = load("studies/second/design.json")
    proto1 = load("studies/primary/protocol.json")
    proto2 = load("studies/second/protocol.json")
    n_dev = primary["phases"]["development"]["summary"]["n"]
    n_mech = primary["phases"]["mechanism"]["summary"]["n"]
    n_stress = primary["phases"]["stress"]["summary"]["n"]
    n_val = vs["primary"]["phases"]["mechanism"]["n"]
    n_pub = ps["studies"]["primary"]["phases"]["mechanism"]["n"]
    n_exp = exp1["n"]
    n_pilot = len(pilot["episodes"])
    n_domain = len(domain["measures"]["rows"])
    n_cells1 = len(exp1["cells"])
    n_cells2 = len(exp2["cells"])
    header(
        fig,
        "GNN / Supply networks",
        "Evidence architecture: two linked paired studies and their controls",
        "Paired synthetic worlds or shared labels; separate generators, evaluators and score units; no field or empirical validation",
        "DESIGN",
    )
    cards = [
        (
            "01  DEVELOPMENT & CONTROLS",
            f"n={n_dev}",
            [
                "worlds per study",
                f"historical mechanism: {n_mech}",
                f"historical stress: {n_stress}",
                f"four-stage pilot: {n_pilot} paths",
                f"equal-count phases: {n_domain} paths",
            ],
            SLATE,
        ),
        (
            "02  HISTORICAL PAIRED SETTINGS",
            f"{n_mech}+{n_stress}",
            [
                "mechanism + stress worlds",
                "Study I: opening vs deadline",
                "Study II: separate vs substitute",
                f"stress lead {p1['settings']['stress']['lead']}, lag {p1['settings']['stress']['report_lag']}, rho {p1['settings']['stress']['persistence']}",
                f"stress acceptance {p2['settings']['stress']['acceptance']:.2f}, cap {p2['settings']['stress']['capacity']}",
                f"mechanism lead {p1['parameters']['lead']}, lag {p1['parameters']['report_lag']}, rho {p1['parameters']['persistence']}",
                f"mechanism acceptance {p2['parameters']['acceptance']:.2f}, cap {p2['parameters']['capacity']}",
            ],
            ACCENT,
        ),
        (
            "03  INDEPENDENT VALIDATION",
            f"n={n_val}",
            [
                "fresh worlds per study and setting",
                "independent generator and evaluator",
                "2 studies x mechanism/stress",
                "score + recovery endpoints",
                "same admissible observations",
            ],
            TEAL,
        ),
        (
            "04  PROSPECTIVE REPLICATION",
            f"n={n_pub}",
            [
                "shared labels per study",
                "mechanism / stress / restored",
                "primary endpoint: stress gain",
                f"restore lead {proto1['intervention']['stress']}→{proto1['intervention']['restored']}; acceptance {proto2['intervention']['stress']}→{proto2['intervention']['restored']:.2f}",
                "preregistered before draw",
            ],
            ACCENT,
        ),
        (
            "05  EXPLORATORY & MARGINS",
            f"n={n_exp}",
            [
                "matched labels per cell",
                f"Study I: {n_cells1} cells (lead x persistence)",
                f"Study II: {n_cells2} cells (acceptance x capacity)",
                "paired interaction contrasts",
                "omission margins; post hoc",
            ],
            PURPLE,
        ),
    ]
    left, right = 0.028, 0.972
    gap = 0.012
    card_w = (right - left - gap * (len(cards) - 1)) / len(cards)
    y0, h = 0.225, 0.605
    for i, (kicker, big, lines, color) in enumerate(cards):
        x = left + i * (card_w + gap)
        rect = FancyBboxPatch(
            (x, y0),
            card_w,
            h,
            boxstyle="round,pad=0.004,rounding_size=0.008",
            transform=fig.transFigure,
            facecolor=WHITE,
            edgecolor=RULE,
            lw=1.0,
        )
        fig.patches.append(rect)
        fig.text(x + 0.012, y0 + h - 0.040, kicker, color=color, weight="bold", size=8.0)
        fig.text(x + 0.012, y0 + h - 0.125, big, color=INK, weight="bold", size=22)
        yy = y0 + h - 0.185
        for line in lines:
            wrapped = wrap(line, 32)
            fig.text(x + 0.012, yy, wrapped, color=MUTED, size=7.6, va="top", linespacing=1.22)
            yy -= 0.028 * (wrapped.count("\n") + 1) + 0.010
        if i < len(cards) - 1:
            arrow = FancyArrowPatch(
                (x + card_w + 0.0015, y0 + h / 2),
                (x + card_w + gap - 0.0015, y0 + h / 2),
                transform=fig.transFigure,
                arrowstyle="-|>",
                mutation_scale=11,
                color=SLATE,
                lw=1.6,
            )
            fig.add_artist(arrow)
    metric_note = (
        "Pairing unit: one world or label. Uncertainty: paired standard error across differences. "
        "Study I score: inventory and report cost per replenishment episode; Study II score: lost-sales and waste cost per shop episode. "
        "Recovery: Study I absolute unit mismatch at deadline; Study II units left unserved after substitution. "
        "Stress settings combine several parameter changes; exploratory cells are post hoc and reuse public labels."
    )
    takeaway_box(fig, metric_note, label="DESIGN INVARIANTS", y=0.045, height=0.135, wrap_chars=150, facecolor=WHITE)
    caption = (
        f"Evidence architecture of the two linked paired studies. The development and historical phase has {n_dev} development worlds per study plus {n_mech} mechanism and {n_stress} stress worlds; "
        f"independent validation adds {n_val} fresh worlds per study and setting; the preregistered replication uses {n_pub} shared labels per study across mechanism, stress and restored settings; "
        f"exploratory grids use {n_exp} labels in {n_cells1} (Study I) and {n_cells2} (Study II) cells. Earlier four-stage controls cover {n_pilot} matched pilot paths and {n_domain} equal-count phase paths."
    )
    alt = (
        f"Five-column schematic of the evidence architecture. Column 1 development and controls: {n_dev} development worlds per study, {n_mech} mechanism and {n_stress} stress historical worlds, "
        f"{n_pilot} four-stage pilot paths and {n_domain} equal-count phase paths. Column 2 historical paired settings with mechanism and stress parameters. "
        f"Column 3 independent validation on {n_val} fresh worlds per study and setting. Column 4 prospective replication on {n_pub} shared labels per study across mechanism, stress and restored settings. "
        f"Column 5 exploratory grids on {n_exp} labels per cell, {n_cells1} cells for Study I and {n_cells2} for Study II, plus omission margins."
    )
    save_figure(fig, "design.png", width, height)
    return caption, alt


def draw_sensitivity():
    width, height = 2100, 1260
    fig = new_figure(width, height)
    exp1 = load("exploratory/primary.json")
    exp2 = load("exploratory/second.json")
    header(
        fig,
        "GNN / Supply networks",
        "Exploratory sensitivity of the paired comparisons",
        "Gain (paired SE) across two-factor grids at 512 matched labels per cell; positive gain favors the proposed policy; post hoc analysis of public labels",
        "EXPLORATORY",
    )

    def draw_grid(ax, data, panel_title, xname, yname):
        levels = data["levels"]
        contexts = data["contexts"]
        ax.set_xlim(0, len(contexts))
        ax.set_ylim(0, len(levels))
        ax.axis("off")
        for j, ctx in enumerate(contexts):
            ax.text(j + 0.5, len(levels) + 0.16, f"{xname} {ctx:g}", ha="center", va="bottom", fontsize=10.2, color=INK, weight="bold")
        for i, lev in enumerate(levels):
            y = len(levels) - 1 - i
            ax.text(-0.08, y + 0.5, f"{lev:g}", ha="right", va="center", fontsize=10.4, color=INK, weight="bold")
        cells = data["cells"]
        by = {(c["context"], c["value"]): c for c in cells}
        for j, ctx in enumerate(contexts):
            for i, lev in enumerate(levels):
                y = len(levels) - 1 - i
                cell = by[(ctx, lev)]
                gain, se = cell["gain"]
                changed = cell["within_context"]["changed"]
                outputs = changed["output"]
                observations = changed["observation"]
                if gain == 0:
                    face = WHITE
                    edge = RULE
                    line1 = "0.000"
                    line2 = "exact tie"
                    hatch = "///"
                else:
                    if gain > 0:
                        face = "#f7ddbd" if se < abs(gain) else "#fbead7"
                        symbol = "+"
                    else:
                        face = "#cfe3ee"
                        symbol = "−"
                    edge = ACCENT if gain > 0 else BLUE
                    line1 = f"{symbol}{fmt(abs(gain), 3)}"
                    line2 = f"SE {fmt(se, 3)}"
                    hatch = None
                rect = Rectangle((j + 0.03, y + 0.05), 0.94, 0.90, facecolor=face, edgecolor=edge, lw=1.2, hatch=hatch)
                ax.add_patch(rect)
                ax.text(j + 0.5, y + 0.60, line1, ha="center", va="center", fontsize=11.2, weight="bold", color=INK)
                ax.text(j + 0.5, y + 0.40, line2, ha="center", va="center", fontsize=8.8, color=INK)
                out_text = f"outputs {outputs}/{data['n']}" if outputs else "outputs 0"
                obs_text = f"obs {observations}/{data['n']}"
                ax.text(j + 0.5, y + 0.22, f"{out_text} · {obs_text}", ha="center", va="center", fontsize=7.4, color=MUTED)
        fig.text(
            ax.get_position().x0 + ax.get_position().width / 2,
            0.822,
            panel_title,
            ha="center",
            va="bottom",
            fontsize=12.5,
            weight="bold",
            color=INK,
        )
        fig.text(
            ax.get_position().x0 - 0.052,
            ax.get_position().y0 + ax.get_position().height / 2,
            yname,
            ha="center",
            va="center",
            rotation=90,
            fontsize=9.5,
            color=MUTED,
        )

    ax1 = fig.add_axes([0.115, 0.285, 0.35, 0.485])
    draw_grid(ax1, exp1, "A  Study I: lead x persistence", "persistence", "lead (weeks)")
    ax2 = fig.add_axes([0.575, 0.285, 0.35, 0.485])
    draw_grid(ax2, exp2, "B  Study II: acceptance x capacity", "capacity", "acceptance")
    i1, i2 = exp1["interaction"], exp2["interaction"]
    summary = (
        f"Study I two-factor interaction (lead endpoint x persistence): {fmt(i1[0], 3)} (SE {fmt(i1[1], 3)}); only lead 3 and 2 at persistence 0.92 differ (512/512 labels). "
        f"Study II interaction: {fmt(i2[0], 3)} (SE {fmt(i2[1], 3)}); all ten cells tie. "
        "Cells report gain (SE), direction symbol or exact tie, and labels whose recorded outputs or observations differ; hatched cells are exact zero ties on every label. "
        "Study I unit: inventory and report cost per replenishment episode. Study II unit: lost-sales and waste cost per shop episode. "
        "Observation counts show where demand realizations change even when policy outputs and scores do not; exploratory grids reuse public labels and are not independent replication."
    )
    takeaway_box(fig, summary, label="SUMMARY AND INTERPRETATION", y=0.04, height=0.155, wrap_chars=165, color=PURPLE, facecolor=WHITE)
    nonzero1 = [c for c in exp1["cells"] if c["gain"][0] != 0]
    caption = (
        f"Exploratory two-factor sensitivity grids over {exp1['n']} matched labels per cell. "
        f"Study I (lead x persistence, {len(exp1['cells'])} cells; inventory and report cost units per replenishment episode): "
        + "; ".join(
            f"lead {c['value']:g}, persistence {c['context']:g}: gain {fmt(c['gain'][0], 3)} (SE {fmt(c['gain'][1], 3)}), outputs differ in {c['within_context']['changed']['output']}/{exp1['n']}"
            for c in nonzero1
        )
        + f"; interaction {fmt(i1[0], 3)} (SE {fmt(i1[1], 3)}). "
        f"Study II (acceptance x capacity, {len(exp2['cells'])} cells; lost-sales and waste cost units per shop episode): all cells tie on score with zero output differences; interaction {fmt(i2[0], 3)} (SE {fmt(i2[1], 3)})."
    )
    alt = (
        f"Two annotated heatmap grids with direct text labels and hatching for ties. Grid A, Study I lead by persistence over {exp1['n']} labels per cell: "
        + "; ".join(
            f"persistence {c['context']:g}, lead {c['value']:g}: gain {fmt(c['gain'][0], 3)} (SE {fmt(c['gain'][1], 3)}), {c['within_context']['changed']['output']} outputs differ"
            for c in exp1["cells"]
        )
        + f". Grid B, Study II acceptance by capacity: all {len(exp2['cells'])} cells show gain 0 (exact tie) with 0 output differences and observation changes up to 512. "
        f"Study I interaction {fmt(i1[0], 3)} (SE {fmt(i1[1], 3)}); Study II interaction {fmt(i2[0], 3)}. "
        "Study I gains are inventory and report cost units per replenishment episode; Study II gains are lost-sales and waste cost units per shop episode."
    )
    save_figure(fig, "sensitivity.png", width, height)
    return caption, alt


# ---------------------------------------------------------------------------
# Paired cohort synthesis


def draw_paired():
    width, height = 2200, 1480
    fig = new_figure(width, height)
    original = {k: load(f"evidence/{k}.json") for k in ("primary", "second")}
    validation = load("evidence/validation-summary.json")
    public = load("evidence/public-summary.json")
    header(
        fig,
        "GNN / Supply networks",
        "Paired policy contrasts across cohorts and settings",
        "Oriented mean gains with 1.96 paired-standard-error whiskers; positive values favor the proposed policy; panels use different score units",
        "SYNTHESIS",
    )

    def original_gain(key, phase):
        summary = original[key]["phases"][phase]["summary"]
        # Both linked studies minimize cost, so oriented gain = baseline - proposal = -delta.
        gain = -summary["delta"]
        se = summary["se"]
        wins = summary.get("favorable", 0)
        losses = summary.get("adverse", 0)
        ties = summary.get("ties", 0)
        n = summary.get("n", 0) or original[key]["phases"][phase].get("n") or len(original[key]["phases"][phase]["rows"])
        return gain, se, wins, losses, ties, n

    rows = [
        (
            "Original · mechanism",
            original_gain("primary", "mechanism"),
            original_gain("second", "mechanism"),
            "original",
        ),
        (
            "Original · stress",
            original_gain("primary", "stress"),
            original_gain("second", "stress"),
            "original",
        ),
        (
            "Validation · mechanism",
            (
                validation["primary"]["phases"]["mechanism"]["gain"][0],
                validation["primary"]["phases"]["mechanism"]["gain"][1],
                validation["primary"]["phases"]["mechanism"]["wins"],
                validation["primary"]["phases"]["mechanism"]["losses"],
                validation["primary"]["phases"]["mechanism"]["ties"],
                validation["primary"]["phases"]["mechanism"]["n"],
            ),
            (
                validation["second"]["phases"]["mechanism"]["gain"][0],
                validation["second"]["phases"]["mechanism"]["gain"][1],
                validation["second"]["phases"]["mechanism"]["wins"],
                validation["second"]["phases"]["mechanism"]["losses"],
                validation["second"]["phases"]["mechanism"]["ties"],
                validation["second"]["phases"]["mechanism"]["n"],
            ),
            "validation",
        ),
        (
            "Validation · stress",
            (
                validation["primary"]["phases"]["stress"]["gain"][0],
                validation["primary"]["phases"]["stress"]["gain"][1],
                validation["primary"]["phases"]["stress"]["wins"],
                validation["primary"]["phases"]["stress"]["losses"],
                validation["primary"]["phases"]["stress"]["ties"],
                validation["primary"]["phases"]["stress"]["n"],
            ),
            (
                validation["second"]["phases"]["stress"]["gain"][0],
                validation["second"]["phases"]["stress"]["gain"][1],
                validation["second"]["phases"]["stress"]["wins"],
                validation["second"]["phases"]["stress"]["losses"],
                validation["second"]["phases"]["stress"]["ties"],
                validation["second"]["phases"]["stress"]["n"],
            ),
            "validation",
        ),
        (
            "Registered · mechanism",
            (
                public["studies"]["primary"]["phases"]["mechanism"]["gain"][0],
                public["studies"]["primary"]["phases"]["mechanism"]["gain"][1],
                public["studies"]["primary"]["phases"]["mechanism"]["wins"],
                public["studies"]["primary"]["phases"]["mechanism"]["losses"],
                public["studies"]["primary"]["phases"]["mechanism"]["ties"],
                public["studies"]["primary"]["phases"]["mechanism"]["n"],
            ),
            (
                public["studies"]["second"]["phases"]["mechanism"]["gain"][0],
                public["studies"]["second"]["phases"]["mechanism"]["gain"][1],
                public["studies"]["second"]["phases"]["mechanism"]["wins"],
                public["studies"]["second"]["phases"]["mechanism"]["losses"],
                public["studies"]["second"]["phases"]["mechanism"]["ties"],
                public["studies"]["second"]["phases"]["mechanism"]["n"],
            ),
            "registered",
        ),
        (
            "Registered · stress",
            (
                public["studies"]["primary"]["phases"]["stress"]["gain"][0],
                public["studies"]["primary"]["phases"]["stress"]["gain"][1],
                public["studies"]["primary"]["phases"]["stress"]["wins"],
                public["studies"]["primary"]["phases"]["stress"]["losses"],
                public["studies"]["primary"]["phases"]["stress"]["ties"],
                public["studies"]["primary"]["phases"]["stress"]["n"],
            ),
            (
                public["studies"]["second"]["phases"]["stress"]["gain"][0],
                public["studies"]["second"]["phases"]["stress"]["gain"][1],
                public["studies"]["second"]["phases"]["stress"]["wins"],
                public["studies"]["second"]["phases"]["stress"]["losses"],
                public["studies"]["second"]["phases"]["stress"]["ties"],
                public["studies"]["second"]["phases"]["stress"]["n"],
            ),
            "registered",
        ),
        (
            "Registered · restored",
            (
                public["studies"]["primary"]["phases"]["restored"]["gain"][0],
                public["studies"]["primary"]["phases"]["restored"]["gain"][1],
                public["studies"]["primary"]["phases"]["restored"]["wins"],
                public["studies"]["primary"]["phases"]["restored"]["losses"],
                public["studies"]["primary"]["phases"]["restored"]["ties"],
                public["studies"]["primary"]["phases"]["restored"]["n"],
            ),
            (
                public["studies"]["second"]["phases"]["restored"]["gain"][0],
                public["studies"]["second"]["phases"]["restored"]["gain"][1],
                public["studies"]["second"]["phases"]["restored"]["wins"],
                public["studies"]["second"]["phases"]["restored"]["losses"],
                public["studies"]["second"]["phases"]["restored"]["ties"],
                public["studies"]["second"]["phases"]["restored"]["n"],
            ),
            "registered",
        ),
    ]
    markers = {"original": "s", "validation": "o", "registered": "D"}
    colors = {"original": SLATE, "validation": TEAL, "registered": ACCENT}

    def panel(rect, study_idx, title, unit, xlim):
        ax = fig.add_axes(rect)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.axvline(0, color=SLATE, lw=1.0, ls="--")
        y = list(range(len(rows) - 1, -1, -1))
        for yi, row in zip(y, rows):
            label, primary, secondary, cohort = row
            gain, se, wins, losses, ties, n = (primary if study_idx == 0 else secondary)
            color = colors[cohort]
            marker = markers[cohort]
            if gain == 0 and se == 0:
                ax.errorbar(0, yi, xerr=0, fmt="o", mfc=WHITE, mec=color, ecolor=color, ms=7.5, capsize=3, lw=1.4, zorder=3)
                ax.text(0.35, yi, f"0  ({ties}/{n} ties)", va="center", fontsize=8.8, color=color, weight="bold")
            else:
                ax.errorbar(
                    gain,
                    yi,
                    xerr=1.96 * se,
                    fmt=marker,
                    color=color,
                    mfc=color,
                    ms=7.5,
                    capsize=3.5,
                    lw=1.8,
                    zorder=3,
                )
                text = f"{fmt(gain, 3)} ± {se:.3f}  ({wins} wins / {losses} losses)"
                xtext = gain + 1.96 * se + 0.35 if gain >= 0 else gain - 1.96 * se - 0.35
                ha = "left" if gain >= 0 else "right"
                ax.text(xtext, yi, text, va="center", ha=ha, fontsize=8.6, color=color)
        ax.set_yticks(y, [f"{r[0]}  (n={r[1][5]})" for r in rows])
        ax.tick_params(axis="y", labelsize=9.3, pad=6)
        ax.tick_params(axis="x", labelsize=9.5, pad=6)
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_xlim(*xlim)
        ax.set_xlabel(unit, fontsize=10.2, labelpad=6)
        ax.set_title(title, loc="left", fontsize=11.8, weight="bold", pad=8, color=INK)
        ax.grid(axis="x", color="#e3eaee", lw=0.7)
        ax.set_axisbelow(True)

    panel(
        [0.19, 0.545, 0.77, 0.245],
        0,
        "A  Study I: report timing against the replenishment clock",
        "Gain in inventory and report cost per replenishment episode (positive favors deadline report)",
        (-4.2, 6.2),
    )
    panel(
        [0.19, 0.195, 0.77, 0.245],
        1,
        "B  Study II: expiry and substitution in replenishment",
        "Gain in lost-sales and waste cost per shop episode (positive favors substitution stock)",
        (-4.0, 24.5),
    )
    from matplotlib.lines import Line2D

    handles = [
        Line2D([], [], marker=markers[k], color=colors[k], ls="", ms=7, label=label)
        for k, label in (
            ("original", "Original historical"),
            ("validation", "Independent validation"),
            ("registered", "Prospective replication"),
        )
    ]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.965, 0.855), ncol=3, frameon=False, fontsize=9.0)
    fig.text(
        0.035,
        0.045,
        wrap(
            "Original: 128 worlds per setting; validation: 512 fresh worlds per setting; registered: 512 shared labels per study. "
            "Open markers mark exact zero ties with tie counts; whiskers are ±1.96 paired SE. Studies use different units and are not pooled.",
            145,
        ),
        fontsize=8.2,
        color=MUTED,
        va="bottom",
        linespacing=1.3,
    )
    vals = {r[0]: r for r in rows}
    caption = (
        "Oriented paired mean gains across original historical mechanism and stress pairs (128 worlds per setting), independent validation (512 fresh worlds per setting) and prospective replication (512 shared labels per study). "
        f"Study I mechanism gains are {fmt(vals['Original · mechanism'][1][0], 3)} (original), {fmt(vals['Validation · mechanism'][1][0], 3)} (validation) and {fmt(vals['Registered · mechanism'][1][0], 3)} (registered); "
        f"Study II mechanism gains are {fmt(vals['Original · mechanism'][2][0], 3)}, {fmt(vals['Validation · mechanism'][2][0], 3)} and {fmt(vals['Registered · mechanism'][2][0], 3)}. "
        "Stress and restored rows are exact zero ties; positive values favor the proposed policy and panels use different units."
    )
    alt = (
        "Two stacked forest plots with rows for original mechanism, original stress, validation mechanism, validation stress, registered mechanism, registered stress and registered restored. "
        f"Study I gains: original mechanism {fmt(vals['Original · mechanism'][1][0], 3)} (SE {vals['Original · mechanism'][1][1]:.3f}), validation mechanism {fmt(vals['Validation · mechanism'][1][0], 3)} (SE {vals['Validation · mechanism'][1][1]:.3f}), registered mechanism {fmt(vals['Registered · mechanism'][1][0], 3)} (SE {vals['Registered · mechanism'][1][1]:.3f}), all stress and restored rows 0 with 512 ties where applicable. "
        f"Study II gains: original mechanism {fmt(vals['Original · mechanism'][2][0], 3)} (SE {vals['Original · mechanism'][2][1]:.3f}), validation mechanism {fmt(vals['Validation · mechanism'][2][0], 3)} (SE {vals['Validation · mechanism'][2][1]:.3f}), registered mechanism {fmt(vals['Registered · mechanism'][2][0], 3)} (SE {vals['Registered · mechanism'][2][1]:.3f}), stress and restored rows 0. Whiskers show 1.96 paired standard errors."
    )
    save_figure(fig, "paired.png", width, height)
    return caption, alt


# ---------------------------------------------------------------------------
# Registration, captions and manuscript wiring


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    draw_cover()
    panels, fill_pair, cost_pair, var_pair, cost_forecast = plate_payloads()
    for k, data in enumerate(panels, 1):
        draw_plate(k, data, fill_pair, cost_pair, var_pair, cost_forecast)
    plate_caps, plate_alts = plate_captions(panels, fill_pair, cost_pair)
    registry: list[dict] = []
    plate_headings = [d["panel"]["title"] for d in panels]
    for k, data in enumerate(panels, 1):
        label = f"fig:panel{k}"
        filename = f"panel-{k}.png"
        caption = plate_caps[k - 1]
        alt = plate_alts[k - 1]
        plate_md = (
            f"# {plate_headings[k - 1]}\n\n"
            f"![{caption}](figures/{filename}){{#{label} width=100% fig-alt=\"{alt}\"}}\n"
        )
        (PAPER / f"00{chr(96 + k)}_plate.md").write_text(plate_md)
        registry.append(
            dict(
                filename=filename,
                caption=caption,
                label=label,
                metadata={"alt_text": alt},
                generated_by="scripts/illustrate.py",
            )
        )

    design_caption, design_alt = draw_design()
    panel5_caption, panel5_alt = draw_panel5()
    panel6_caption, panel6_alt = draw_panel6()
    panel7_caption, panel7_alt = draw_panel7()
    paired_caption, paired_alt = draw_paired()
    sensitivity_caption, sensitivity_alt = draw_sensitivity()

    intext = [
        ("fig:design", "design.png", design_caption, design_alt, "02_methods.md", "96%"),
        ("fig:panel5", "panel-5.png", panel5_caption, panel5_alt, "03_results.md", "96%"),
        ("fig:panel6", "panel-6.png", panel6_caption, panel6_alt, "03_results.md", "96%"),
        ("fig:panel7", "panel-7.png", panel7_caption, panel7_alt, "03_results.md", "96%"),
        ("fig:paired", "paired.png", paired_caption, paired_alt, "03_results.md", "96%"),
        ("fig:sensitivity", "sensitivity.png", sensitivity_caption, sensitivity_alt, "04_discussion.md", "96%"),
    ]
    for label, filename, caption, alt, chapter_name, width in intext:
        registry.append(
            dict(
                filename=filename,
                caption=caption,
                label=label,
                metadata={"alt_text": alt},
                generated_by="scripts/illustrate.py",
            )
        )
        chapter = PAPER / chapter_name
        source = chapter.read_text()
        lines = source.splitlines()
        hits = [i for i, line in enumerate(lines) if f"{{#{label}" in line]
        if len(hits) != 1:
            raise ValueError(f"Expected one image line for {label} in {chapter_name}, found {len(hits)}")
        lines[hits[0]] = (
            f"![{caption}](figures/{filename}){{#{label} width={width} fig-alt=\"{alt}\"}}"
        )
        chapter.write_text("\n".join(lines).rstrip() + "\n")

    # Keep the registry in reading order.
    order = [
        "fig:panel1",
        "fig:panel2",
        "fig:panel3",
        "fig:panel4",
        "fig:design",
        "fig:paired",
        "fig:panel7",
        "fig:panel5",
        "fig:panel6",
        "fig:sensitivity",
    ]
    by_label = {row["label"]: row for row in registry}
    if set(by_label) != set(order):
        raise ValueError(("Registry mismatch", sorted(by_label), order))
    ordered = [by_label[label] for label in order]
    (FIG / "figure_registry.json").write_text(
        json.dumps(
            {
                "schema_version": "template-infrastructure-figure-registry-v1",
                "figures": ordered,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    out = ROOT / "output/figures"
    out.mkdir(exist_ok=True, parents=True)
    for path in FIG.glob("*.png"):
        shutil.copyfile(path, out / path.name)
    for path in FIG.glob("figure_registry.json"):
        shutil.copyfile(path, out / path.name)

    config = {
        "paper": {
            "title": RECORD["title"],
            "cover": {
                "image": "docs/manuscript/figures/cover.png",
                "alt": RECORD["alt"],
            },
            "frontmatter": [f"00{chr(96 + k)}_plate.md" for k in range(1, 5)],
        },
        "authors": [
            {
                "name": "Daniel Ari Friedman",
                "affiliation": "Active Inference Institute",
                "email": "daniel@activeinference.institute",
                "orcid": "0000-0001-6232-9096",
            }
        ],
        "publication": {
            "release_status": "published",
            "doi": RECORD["doi"],
        },
        "metadata": {"language": "en"},
        "manuscript_dir": "docs/manuscript",
        "rendering": {
            "section_breaks": False,
            "figure_height_fraction": 0.59,
            "front_matter_figure_height_fraction": 0.62,
            "cover_height_fraction": 0.53,
            "include_date": False,
        },
        "render": {
            "formats": {
                "pdf": True,
                "html": True,
                "slides": False,
                "docx": False,
                "epub": False,
            }
        },
    }
    (PAPER / "config.yaml").write_text(
        yaml.safe_dump(config, sort_keys=False, allow_unicode=True, width=1000)
    )


if __name__ == "__main__":
    main()
