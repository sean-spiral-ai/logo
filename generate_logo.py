#!/usr/bin/env python3
"""Generate the Spiral AI logo as PNG, PDF, and SVG files."""

import argparse
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon


def make_arm(
    cx,
    cy,
    a,
    b,
    start_t,
    end_t,
    thick_start,
    thick_end,
    phase,
    n=3000,
    inner_trim_pct=0.0,
):
    t = np.linspace(start_t, end_t, n)
    r = a * np.exp(b * t)
    frac = (t - start_t) / (end_t - start_t)
    thick = thick_start + frac * (thick_end - thick_start)
    cos_t = np.cos(t + phase)
    sin_t = np.sin(t + phase)
    e1x = cx + r * cos_t - sin_t * thick
    e1y = cy + r * sin_t + cos_t * thick
    e2x = cx + r * cos_t + sin_t * thick
    e2y = cy + r * sin_t - cos_t * thick
    # Quick hack: trim points from the inner edge tail so it does not run as far.
    if inner_trim_pct > 0:
        trim_n = int(n * (inner_trim_pct / 100.0))
        if trim_n >= n:
            trim_n = n - 1

        r1 = np.hypot(e1x - cx, e1y - cy).mean()
        r2 = np.hypot(e2x - cx, e2y - cy).mean()
        if r1 <= r2:
            e1x = e1x[:-trim_n] if trim_n > 0 else e1x
            e1y = e1y[:-trim_n] if trim_n > 0 else e1y
        else:
            e2x = e2x[:-trim_n] if trim_n > 0 else e2x
            e2y = e2y[:-trim_n] if trim_n > 0 else e2y

    xs = np.concatenate([e1x, e2x[::-1]])
    ys = np.concatenate([e1y, e2y[::-1]])
    return np.column_stack([xs, ys])


def draw_logo(ax, inner_trim_pct=0.0, end_t=2.2 * np.pi, samples=3000):
    cx, cy = 100, 100
    a, b = 7, 0.22

    start_t = 0.4
    thick_start = 0.15
    thick_end = 14
    rotation = -90

    color_a = "#2980b9"
    color_b = "#0f2847"

    ax.set_facecolor("white")

    angle = np.radians(rotation)
    cos_a, sin_a = np.cos(angle), np.sin(angle)

    for phase, color in [(np.pi, color_b), (0, color_a)]:
        verts = make_arm(
            cx,
            cy,
            a,
            b,
            start_t,
            end_t,
            thick_start,
            thick_end,
            phase,
            n=samples,
            inner_trim_pct=inner_trim_pct,
        )
        centered = verts - [cx, cy]
        rotated = np.column_stack(
            [
                centered[:, 0] * cos_a - centered[:, 1] * sin_a,
                centered[:, 0] * sin_a + centered[:, 1] * cos_a,
            ]
        )
        rotated[:, 0] *= -1
        rotated += [cx, cy]
        poly = Polygon(rotated, closed=True, facecolor=color, edgecolor="none", antialiased=True)
        ax.add_patch(poly)

    ax.set_xlim(30, 170)
    ax.set_ylim(30, 170)
    ax.set_aspect("equal")
    ax.axis("off")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--inner-trim-pct",
        type=float,
        default=6.0,
        help="Trim this percent of samples from the inner arm edge tail (0-99).",
    )
    parser.add_argument(
        "--end-t",
        type=float,
        default=2.6,
        help="Spiral end angle as a multiple of pi (e.g. 2.2 means 2.2*pi).",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=3000,
        help="Samples per arm edge (higher is smoother but slower).",
    )
    args = parser.parse_args()

    inner_trim_pct = max(0.0, min(99.0, args.inner_trim_pct))
    end_t = max(0.001, float(args.end_t) * np.pi)
    samples = max(200, int(args.samples))

    fig, ax = plt.subplots(figsize=(8, 8), facecolor="white")
    draw_logo(ax, inner_trim_pct=inner_trim_pct, end_t=end_t, samples=samples)
    fig.savefig("spiral-ai-logo.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig("spiral-ai-logo.pdf", bbox_inches="tight", facecolor="white")
    fig.savefig("spiral-ai-logo.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Done: spiral-ai-logo.png, spiral-ai-logo.pdf, spiral-ai-logo.svg")


if __name__ == "__main__":
    main()
