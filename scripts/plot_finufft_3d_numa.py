#!/usr/bin/env python3

import csv
from pathlib import Path
from typing import Dict, List, Tuple


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGS = RESULTS / "figs"
BOUND_CSV = RESULTS / "finufft_3d_bound_threads.csv"
DEFAULT_CSV = RESULTS / "finufft_3d_default_48_96.csv"

WIDTH = 880
HEIGHT = 540
MARGIN_LEFT = 80
MARGIN_RIGHT = 30
MARGIN_TOP = 50
MARGIN_BOTTOM = 70
PLOT_W = WIDTH - MARGIN_LEFT - MARGIN_RIGHT
PLOT_H = HEIGHT - MARGIN_TOP - MARGIN_BOTTOM

COLORS = {"1": "#d04a02", "2": "#1f77b4"}


def load_csv(path: Path) -> List[Dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def type_label(type_id: str) -> str:
    return "3D Type-{0}".format(type_id)


def x_pos(threads: int, thread_values: List[int]) -> float:
    idx = thread_values.index(threads)
    if len(thread_values) == 1:
        return MARGIN_LEFT + PLOT_W / 2.0
    return MARGIN_LEFT + idx * (PLOT_W / float(len(thread_values) - 1))


def y_pos(value: float, y_min: float, y_max: float) -> float:
    if y_max <= y_min:
        return MARGIN_TOP + PLOT_H / 2.0
    ratio = (value - y_min) / (y_max - y_min)
    return MARGIN_TOP + PLOT_H * (1.0 - ratio)


def base_svg(title: str) -> List[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="{0}" height="{1}" viewBox="0 0 {0} {1}">'.format(WIDTH, HEIGHT),
        '<rect width="100%" height="100%" fill="#fcfbf7"/>',
        '<text x="{0}" y="28" text-anchor="middle" font-size="22" font-family="sans-serif" fill="#202020">{1}</text>'.format(
            WIDTH / 2.0, escape(title)
        ),
    ]


def finish_svg(parts: List[str], out_path: Path) -> None:
    parts.append("</svg>")
    out_path.write_text("\n".join(parts))


def draw_axes(parts: List[str], y_min: float, y_max: float, y_label: str, thread_values: List[int], mark_48: bool = True) -> None:
    parts.append(
        '<line x1="{0}" y1="{1}" x2="{0}" y2="{2}" stroke="#333" stroke-width="1.5"/>'.format(
            MARGIN_LEFT, MARGIN_TOP, MARGIN_TOP + PLOT_H
        )
    )
    parts.append(
        '<line x1="{0}" y1="{1}" x2="{2}" y2="{1}" stroke="#333" stroke-width="1.5"/>'.format(
            MARGIN_LEFT, MARGIN_TOP + PLOT_H, MARGIN_LEFT + PLOT_W
        )
    )

    for i in range(5):
        frac = i / 4.0
        value = y_min + (y_max - y_min) * frac
        y = y_pos(value, y_min, y_max)
        parts.append(
            '<line x1="{0}" y1="{1}" x2="{2}" y2="{1}" stroke="#d8d3c8" stroke-width="1"/>'.format(
                MARGIN_LEFT, y, MARGIN_LEFT + PLOT_W
            )
        )
        parts.append(
            '<text x="{0}" y="{1}" text-anchor="end" font-size="12" font-family="sans-serif" fill="#444">{2:.0f}</text>'.format(
                MARGIN_LEFT - 8, y + 4, value
            )
        )

    for thread in thread_values:
        x = x_pos(thread, thread_values)
        parts.append(
            '<line x1="{0}" y1="{1}" x2="{0}" y2="{2}" stroke="#e8e2d7" stroke-width="1"/>'.format(
                x, MARGIN_TOP, MARGIN_TOP + PLOT_H
            )
        )
        parts.append(
            '<text x="{0}" y="{1}" text-anchor="middle" font-size="12" font-family="sans-serif" fill="#444">{2}</text>'.format(
                x, HEIGHT - 28, thread
            )
        )

    if mark_48 and 48 in thread_values:
        x = x_pos(48, thread_values)
        parts.append(
            '<line x1="{0}" y1="{1}" x2="{0}" y2="{2}" stroke="#666" stroke-dasharray="6 4" stroke-width="1.5"/>'.format(
                x, MARGIN_TOP, MARGIN_TOP + PLOT_H
            )
        )
        parts.append(
            '<text x="{0}" y="{1}" text-anchor="start" font-size="12" font-family="sans-serif" fill="#555">one socket</text>'.format(
                x + 6, MARGIN_TOP + 16
            )
        )

    parts.append(
        '<text x="{0}" y="{1}" text-anchor="middle" font-size="14" font-family="sans-serif" fill="#333">Threads</text>'.format(
            MARGIN_LEFT + PLOT_W / 2.0, HEIGHT - 8
        )
    )
    parts.append(
        '<text x="20" y="{0}" text-anchor="middle" font-size="14" font-family="sans-serif" fill="#333" transform="rotate(-90 20,{0})">{1}</text>'.format(
            MARGIN_TOP + PLOT_H / 2.0, escape(y_label)
        )
    )


def draw_legend(parts: List[str], labels: List[Tuple[str, str, str]]) -> None:
    x = WIDTH - 210
    y = 62
    for idx, (label, color, dash) in enumerate(labels):
        yy = y + idx * 22
        dash_attr = ' stroke-dasharray="{0}"'.format(dash) if dash else ""
        parts.append(
            '<line x1="{0}" y1="{1}" x2="{2}" y2="{1}" stroke="{3}" stroke-width="3"{4}/>'.format(
                x, yy, x + 24, color, dash_attr
            )
        )
        parts.append(
            '<text x="{0}" y="{1}" font-size="13" font-family="sans-serif" fill="#333">{2}</text>'.format(
                x + 32, yy + 4, escape(label)
            )
        )


def draw_series(parts: List[str], points: List[Tuple[int, float]], color: str, thread_values: List[int], y_min: float, y_max: float, dash: str = "") -> None:
    coords = []
    for thread, value in points:
        coords.append("{0:.1f},{1:.1f}".format(x_pos(thread, thread_values), y_pos(value, y_min, y_max)))
    dash_attr = ' stroke-dasharray="{0}"'.format(dash) if dash else ""
    parts.append(
        '<polyline fill="none" stroke="{0}" stroke-width="3"{1} points="{2}"/>'.format(
            color, dash_attr, " ".join(coords)
        )
    )
    for thread, value in points:
        x = x_pos(thread, thread_values)
        y = y_pos(value, y_min, y_max)
        parts.append('<circle cx="{0:.1f}" cy="{1:.1f}" r="4.5" fill="{2}"/>'.format(x, y, color))


def save_line_plot(rows: List[Dict[str, str]], value_key: str, ylabel: str, title: str, out_name: str) -> None:
    thread_values = [1, 2, 4, 8, 16, 24, 32, 48, 64, 96]
    y_values = [float(row[value_key]) for row in rows]
    y_min = 0.0
    y_max = max(y_values) * 1.08
    parts = base_svg(title)
    draw_axes(parts, y_min, y_max, ylabel, thread_values)

    labels = []
    for type_id in ("1", "2"):
        type_rows = [row for row in rows if row["type"] == type_id]
        points = [(int(row["threads"]), float(row[value_key])) for row in type_rows]
        draw_series(parts, points, COLORS[type_id], thread_values, y_min, y_max)
        labels.append((type_label(type_id), COLORS[type_id], ""))

    draw_legend(parts, labels)
    finish_svg(parts, FIGS / out_name)


def save_default_vs_bound(rows_bound: List[Dict[str, str]], rows_default: List[Dict[str, str]]) -> None:
    thread_values = [48, 96]
    y_values = [float(row["amortized_mean_ms"]) for row in rows_bound if row["threads"] in ("48", "96")]
    y_values.extend(float(row["amortized_mean_ms"]) for row in rows_default)
    y_min = 0.0
    y_max = max(y_values) * 1.1
    parts = base_svg("Default vs NUMA-aware placement at 48 and 96 threads")
    draw_axes(parts, y_min, y_max, "Amortized Mean Time (ms)", thread_values, mark_48=False)

    labels = []
    for type_id in ("1", "2"):
        bound = [row for row in rows_bound if row["type"] == type_id and row["threads"] in ("48", "96")]
        default = [row for row in rows_default if row["type"] == type_id]
        bound_points = [(int(row["threads"]), float(row["amortized_mean_ms"])) for row in bound]
        default_points = [(int(row["threads"]), float(row["amortized_mean_ms"])) for row in default]
        draw_series(parts, bound_points, COLORS[type_id], thread_values, y_min, y_max)
        draw_series(parts, default_points, COLORS[type_id], thread_values, y_min, y_max, dash="7 5")
        labels.append(("{0} bound".format(type_label(type_id)), COLORS[type_id], ""))
        labels.append(("{0} default".format(type_label(type_id)), COLORS[type_id], "7 5"))

    draw_legend(parts, labels)
    finish_svg(parts, FIGS / "finufft_3d_default_vs_bound_amortized.svg")


def main() -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    rows_bound = load_csv(BOUND_CSV)
    rows_default = load_csv(DEFAULT_CSV)
    save_line_plot(
        rows_bound,
        "execute_mean_ms",
        "Execute Mean Time (ms)",
        "FINUFFT 3D execute scaling on worker7024",
        "finufft_3d_execute_mean.svg",
    )
    save_line_plot(
        rows_bound,
        "setpts_mean_ms",
        "Setpts Mean Time (ms)",
        "FINUFFT 3D setpts scaling on worker7024",
        "finufft_3d_setpts_mean.svg",
    )
    save_line_plot(
        rows_bound,
        "amortized_mean_ms",
        "Amortized Mean Time (ms)",
        "FINUFFT 3D amortized scaling on worker7024",
        "finufft_3d_amortized_mean.svg",
    )
    save_default_vs_bound(rows_bound, rows_default)


if __name__ == "__main__":
    main()
