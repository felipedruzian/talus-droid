#!/usr/bin/env python3
"""Matplotlib style helpers for Talus-Droid thesis figures.

The UNIPAMPA/SisBi 2025 manual follows ABNT-style presentation rules where the
figure identification and source live outside the image. In practice, generated
PNG/PDF/SVG assets should therefore avoid embedded titles, source footers and
methodological notes. Captions, notes and source text belong in LaTeX or in the
figure README.

This module is intentionally small and dependency-light so it can run on both
`talus` and `aiquitude` with the default Python scientific stack.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Iterable, Mapping, Sequence


@dataclass(frozen=True)
class FigureStyle:
    """Adjustable style profile for monografia-ready figures."""

    # ABNT/UNIPAMPA allow Arial or Times New Roman in the document. For figures,
    # keep this configurable because host font availability varies.
    font_family: str = "serif"
    font_size: float = 10.0
    axis_label_size: float = 10.0
    tick_label_size: float = 9.0
    legend_font_size: float = 8.5
    annotation_font_size: float = 8.5
    line_width: float = 1.8
    marker_size: float = 4.0
    grid: bool = True
    grid_alpha: float = 0.25
    dpi: int = 300
    formats: tuple[str, ...] = ("png", "pdf", "svg")
    transparent: bool = False
    # Figure dimensions in inches. They are tuned for A4/ABNT text width after
    # LaTeX scaling, not for slide decks.
    figsize: dict[str, tuple[float, float]] = field(
        default_factory=lambda: {
            "wide": (7.2, 4.0),
            "standard": (6.4, 4.2),
            "compact": (5.8, 3.6),
            "tall": (6.4, 5.6),
            "diagram": (7.4, 4.4),
        }
    )
    # Policy flags used by generation scripts and by reviewers.
    internal_title: bool = False
    source_inside_image: bool = False
    notes_inside_image: bool = False


COLOR_CYCLE = (
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#8c564b",
    "#e377c2",
    "#7f7f7f",
    "#bcbd22",
    "#17becf",
)


def style_from_mapping(config: Mapping[str, object] | None = None) -> FigureStyle:
    """Build a FigureStyle from a partial mapping.

    Unknown keys are ignored on purpose so presets can include comments/metadata
    without breaking older versions of the style helper.
    """

    style = FigureStyle()
    if not config:
        return style

    updates: dict[str, object] = {}
    valid = set(asdict(style).keys())
    for key, value in config.items():
        if key not in valid:
            continue
        if key == "formats" and isinstance(value, Sequence) and not isinstance(value, str):
            updates[key] = tuple(str(v).lower().lstrip(".") for v in value)
        elif key == "figsize" and isinstance(value, Mapping):
            parsed: dict[str, tuple[float, float]] = dict(style.figsize)
            for name, pair in value.items():
                if isinstance(pair, Sequence) and not isinstance(pair, str) and len(pair) == 2:
                    parsed[str(name)] = (float(pair[0]), float(pair[1]))
            updates[key] = parsed
        else:
            updates[key] = value
    return replace(style, **updates)


def apply_style(style: FigureStyle) -> None:
    """Apply the style to Matplotlib rcParams."""

    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.family": style.font_family,
            "font.size": style.font_size,
            "axes.labelsize": style.axis_label_size,
            "xtick.labelsize": style.tick_label_size,
            "ytick.labelsize": style.tick_label_size,
            "legend.fontsize": style.legend_font_size,
            "axes.grid": style.grid,
            "grid.alpha": style.grid_alpha,
            "lines.linewidth": style.line_width,
            "lines.markersize": style.marker_size,
            "axes.prop_cycle": plt.cycler(color=COLOR_CYCLE),
            "figure.dpi": style.dpi,
            "savefig.dpi": style.dpi,
            "savefig.bbox": "tight",
            "savefig.transparent": style.transparent,
        }
    )


def figure_size(style: FigureStyle, kind: str = "standard") -> tuple[float, float]:
    """Return a named figure size."""

    return tuple(style.figsize.get(kind, style.figsize["standard"]))  # type: ignore[return-value]


def save_figure(
    fig,
    output_base: Path,
    style: FigureStyle,
    formats: Iterable[str] | None = None,
) -> list[Path]:
    """Save a Matplotlib figure in one or more formats.

    `output_base` should be the path without extension.
    """

    output_base.parent.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for fmt in formats or style.formats:
        fmt = fmt.lower().lstrip(".")
        path = output_base.with_suffix(f".{fmt}")
        fig.savefig(path, dpi=style.dpi, bbox_inches="tight", transparent=style.transparent)
        written.append(path)
    return written


def put_legend_outside(ax, *, loc: str = "center left", anchor: tuple[float, float] = (1.02, 0.5)):
    """Place legend outside the data area."""

    handles, labels = ax.get_legend_handles_labels()
    if handles:
        return ax.legend(handles, labels, loc=loc, bbox_to_anchor=anchor, frameon=False)
    return None


def _json_ready(value):
    if isinstance(value, tuple):
        return list(value)
    if isinstance(value, dict):
        return {k: _json_ready(v) for k, v in value.items()}
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description="Print or write the Talus-Droid UNIPAMPA/ABNT figure style template.")
    parser.add_argument("--print-config", action="store_true", help="Print the default style JSON to stdout.")
    parser.add_argument("--write-template", type=Path, help="Write the default style JSON to a file.")
    args = parser.parse_args()

    payload = json.dumps(_json_ready(asdict(FigureStyle())), ensure_ascii=False, indent=2)
    if args.write_template:
        args.write_template.parent.mkdir(parents=True, exist_ok=True)
        args.write_template.write_text(payload + "\n", encoding="utf-8")
    if args.print_config or not args.write_template:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
