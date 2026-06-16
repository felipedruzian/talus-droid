#!/usr/bin/env python3
"""Generate Talus-Droid VO/floor figures from saved artifacts.

The script reads a JSON preset describing a test battery and writes a reproducible
set of PNG/PDF/SVG figures. It does not export to the monografia unless
`--export-monografia` is explicitly provided.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import shutil
from pathlib import Path
from typing import Any, Iterable, Mapping

import matplotlib.pyplot as plt
import numpy as np

from figure_style_unipampa import (
    FigureStyle,
    apply_style,
    figure_size,
    put_legend_outside,
    save_figure,
    style_from_mapping,
)


FIGURE_ORDER = (
    "trajectories",
    "quality_summary",
    "cmd_odom_ticks",
    "motor_forward_deadband",
    "motor_spin_deadband",
    "motor_deadband_overview",
    "static_drift",
    "optimization_timeline",
    "pipeline",
)


def repo_root() -> Path:
    path = Path(__file__).resolve()
    for parent in path.parents:
        if (parent / ".git").exists():
            return parent
    # scripts/analysis/figures/generate_vo_floor_figures.py -> repo root
    return path.parents[3]


def resolve_path(value: str | Path, base: Path) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return base / path


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def as_float(value: Any, default: float = math.nan) -> float:
    if value is None:
        return default
    text = str(value).strip()
    if text == "":
        return default
    try:
        return float(text)
    except ValueError:
        return default


def finite(values: Iterable[float]) -> list[float]:
    return [v for v in values if math.isfinite(v)]


def read_tum(path: Path) -> dict[str, np.ndarray]:
    rows: list[list[float]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        parts = raw.split()
        if len(parts) < 8:
            continue
        rows.append([float(p) for p in parts[:8]])
    if not rows:
        empty = np.array([], dtype=float)
        return {"t": empty, "x": empty, "y": empty, "z": empty, "yaw_deg": empty}
    arr = np.asarray(rows, dtype=float)
    t = arr[:, 0]
    x, y, z = arr[:, 1], arr[:, 2], arr[:, 3]
    qx, qy, qz, qw = arr[:, 4], arr[:, 5], arr[:, 6], arr[:, 7]
    yaw = np.degrees(np.arctan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz)))
    return {"t": t, "x": x, "y": y, "z": z, "yaw_deg": yaw}


def output_name(config: Mapping[str, Any], default: str) -> str:
    return str(config.get("output", default))


def enabled(config: Mapping[str, Any]) -> bool:
    return bool(config.get("enabled", True))


def plot_trajectories(config: Mapping[str, Any], artifact_dir: Path, output_dir: Path, style: FigureStyle) -> list[Path]:
    runs = list(config.get("runs", []))
    tum_dir = resolve_path(str(config.get("tum_dir", "tum_normalized")), artifact_dir)
    fig, ax = plt.subplots(figsize=figure_size(style, str(config.get("size", "wide"))), constrained_layout=True)
    for run in runs:
        data = read_tum(tum_dir / str(run["file"]))
        ax.plot(data["x"], data["y"], marker="o", markevery=max(1, len(data["x"]) // 8), label=str(run.get("label", run["file"])))
    ax.set_xlabel("x relativo estimado (m)")
    ax.set_ylabel("y relativo estimado (m)")
    ax.axhline(0, color="0.4", linewidth=0.8, alpha=0.4)
    ax.axvline(0, color="0.4", linewidth=0.8, alpha=0.4)
    if bool(config.get("axis_equal", False)):
        ax.set_aspect("equal", adjustable="box")
    put_legend_outside(ax)
    return save_figure(fig, output_dir / output_name(config, "talus_vo_trajectories_xy_normalized"), style)


def plot_quality_summary(config: Mapping[str, Any], artifact_dir: Path, output_dir: Path, style: FigureStyle) -> list[Path]:
    rows = read_csv_rows(resolve_path(str(config.get("csv", "quality_summary.csv")), artifact_dir))
    labels = [r["run"] for r in rows]
    x = np.arange(len(labels))
    quality = [as_float(r.get("quality_median")) for r in rows]
    nodes = [as_float(r.get("db_Node")) for r in rows]
    failures = [as_float(r.get("registration_failed"), 0.0) for r in rows]

    fig, ax1 = plt.subplots(figsize=figure_size(style, str(config.get("size", "wide"))), constrained_layout=True)
    bars = ax1.bar(x, quality, label="Mediana da qualidade VO", color="#4c78a8")
    ax1.set_ylabel("qualidade RTAB-Map (mediana)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylim(bottom=0)

    ax2 = ax1.twinx()
    ax2.plot(x, nodes, marker="o", color="#f58518", label="Nós no DB")
    ax2.set_ylabel("nós no banco RTAB-Map")
    ax2.set_ylim(bottom=0)

    max_quality = max(finite(quality) or [0])
    for rect, fail in zip(bars, failures):
        if math.isfinite(fail) and fail > 0:
            ax1.annotate(
                f"falhas={int(fail)}",
                xy=(rect.get_x() + rect.get_width() / 2, rect.get_height()),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=style.annotation_font_size,
            )
    if max_quality > 0:
        ax1.set_ylim(top=max_quality * 1.2)

    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
    return save_figure(fig, output_dir / output_name(config, "talus_vo_quality_summary"), style)


def plot_deadband_grouped(
    config: Mapping[str, Any],
    artifact_dir: Path,
    output_dir: Path,
    style: FigureStyle,
    *,
    default_csv: str,
    default_output: str,
    x_key: str,
    x_label: str,
) -> list[Path]:
    rows = read_csv_rows(resolve_path(str(config.get("csv", default_csv)), artifact_dir))
    labels = [f"{r['run']}\n{as_float(r.get(x_key)):.2g}" for r in rows]
    x = np.arange(len(labels))
    width = 0.36
    left = [as_float(r.get("L"), 0.0) for r in rows]
    right = [as_float(r.get("R"), 0.0) for r in rows]

    fig, ax = plt.subplots(figsize=figure_size(style, str(config.get("size", "standard"))), constrained_layout=True)
    ax.bar(x - width / 2, left, width=width, label="Hall esquerdo", color="#4c78a8")
    ax.bar(x + width / 2, right, width=width, label="Hall direito", color="#f58518")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel(x_label)
    ax.set_ylabel("contagem bruta de ticks")
    ax.set_ylim(bottom=0)
    baseline = str(config.get("baseline_run", ""))
    if baseline:
        for idx, row in enumerate(rows):
            if row.get("run") == baseline:
                ax.axvspan(idx - 0.5, idx + 0.5, color="#54a24b", alpha=0.12, label="baseline adotado")
                break
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=False)
    return save_figure(fig, output_dir / output_name(config, default_output), style)


def _plot_deadband_panel(
    ax,
    rows: list[dict[str, str]],
    *,
    command_key: str,
    command_label: str,
    panel_label: str,
    baseline_run: str = "",
):
    labels = [f"{r['run']}\n{as_float(r.get(command_key)):.2g}" for r in rows]
    x = np.arange(len(labels))
    width = 0.36
    left = [as_float(r.get("L"), 0.0) for r in rows]
    right = [as_float(r.get("R"), 0.0) for r in rows]

    ax.bar(x - width / 2, left, width=width, label="Hall esquerdo", color="#4c78a8")
    ax.bar(x + width / 2, right, width=width, label="Hall direito", color="#f58518")
    if baseline_run:
        for idx, row in enumerate(rows):
            if row.get("run") == baseline_run:
                ax.axvspan(idx - 0.5, idx + 0.5, color="#54a24b", alpha=0.12, label="baseline adotado")
                break
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel(command_label)
    ax.set_ylim(bottom=0)
    ax.text(0.02, 0.96, panel_label, transform=ax.transAxes, ha="left", va="top", fontweight="bold")


def plot_motor_deadband_overview(config: Mapping[str, Any], artifact_dir: Path, output_dir: Path, style: FigureStyle) -> list[Path]:
    """Plot a two-panel overview of distinct forward and spin deadband tests.

    The forward battery controls linear.x (v151-v155). The spin battery controls
    angular.z (v170-v175). The non-controlled component is intentionally not
    plotted as a response metric because it was zero/absent context, not an
    independent sweep.
    """

    forward_cfg = config.get("forward", {}) if isinstance(config.get("forward"), Mapping) else {}
    spin_cfg = config.get("spin", {}) if isinstance(config.get("spin"), Mapping) else {}
    forward_rows = read_csv_rows(resolve_path(str(forward_cfg.get("csv", "motor_deadband_v151_v155.csv")), artifact_dir))
    spin_rows = read_csv_rows(resolve_path(str(spin_cfg.get("csv", "spin_deadband_v170_v175.csv")), artifact_dir))

    fig, axes = plt.subplots(1, 2, figsize=figure_size(style, str(config.get("size", "wide"))), sharey=True, constrained_layout=True)
    _plot_deadband_panel(
        axes[0],
        forward_rows,
        command_key="linear_x",
        command_label="ensaio e comando linear.x",
        panel_label="(a) Avanço linear v151-v155",
        baseline_run=str(forward_cfg.get("baseline_run", "v154")),
    )
    _plot_deadband_panel(
        axes[1],
        spin_rows,
        command_key="angular_z",
        command_label="ensaio e comando angular.z",
        panel_label="(b) Giro parado v170-v175",
        baseline_run=str(spin_cfg.get("baseline_run", "v175")),
    )
    axes[0].set_ylabel("contagem bruta de ticks")
    axes[1].tick_params(labelleft=False)

    handles, labels = axes[0].get_legend_handles_labels()
    # Preserve a single clean legend for the two panels; baseline label may be
    # duplicated if both panels contain a highlighted run. The legend stays
    # inside the right panel, which has enough unused upper area in this battery.
    dedup: dict[str, Any] = {}
    for handle, label in zip(handles + axes[1].get_legend_handles_labels()[0], labels + axes[1].get_legend_handles_labels()[1]):
        dedup.setdefault(label, handle)
    axes[1].legend(dedup.values(), dedup.keys(), loc="upper right", frameon=False)
    return save_figure(fig, output_dir / output_name(config, "talus_motor_deadband_overview_v151_v155_v170_v175"), style)


def plot_static_drift(config: Mapping[str, Any], artifact_dir: Path, output_dir: Path, style: FigureStyle) -> list[Path]:
    runs = list(config.get("runs", []))
    tum_dir = resolve_path(str(config.get("tum_dir", "tum_normalized")), artifact_dir)
    fig, ax = plt.subplots(figsize=figure_size(style, str(config.get("size", "wide"))), constrained_layout=True)
    for run in runs:
        data = read_tum(tum_dir / str(run["file"]))
        if len(data["t"]) == 0:
            continue
        t = data["t"] - data["t"][0]
        dx = data["x"] - data["x"][0]
        dy = data["y"] - data["y"][0]
        drift_cm = np.sqrt(dx * dx + dy * dy) * 100.0
        ax.plot(t, drift_cm, marker="o", markevery=max(1, len(t) // 8), label=str(run.get("label", run["file"])))
    ax.set_xlabel("tempo desde a primeira odometria válida (s)")
    ax.set_ylabel("drift XY relativo (cm)")
    ax.set_ylim(bottom=0)
    put_legend_outside(ax)
    return save_figure(fig, output_dir / output_name(config, "talus_static_drift_v156_v166"), style)


def read_timeseries(path: Path) -> dict[str, list[Any]]:
    rows = read_csv_rows(path)
    result: dict[str, list[Any]] = {}
    for row in rows:
        for key, value in row.items():
            result.setdefault(key, []).append(value)
    return result


def col_float(data: Mapping[str, list[Any]], key: str) -> np.ndarray:
    return np.asarray([as_float(v) for v in data.get(key, [])], dtype=float)


def plot_cmd_odom_ticks(config: Mapping[str, Any], artifact_dir: Path, output_dir: Path, style: FigureStyle) -> list[Path]:
    runs = list(config.get("runs", []))
    fig, axes = plt.subplots(3, 1, figsize=figure_size(style, str(config.get("size", "tall"))), sharex=False, constrained_layout=True)
    for run in runs:
        path = resolve_path(str(run["csv"]), artifact_dir)
        label = str(run.get("label", path.stem))
        data = read_timeseries(path)
        t = col_float(data, "t")
        axes[0].plot(t, col_float(data, "cmd_linear_x"), label=label)
        if "x" in data:
            axes[1].plot(t, col_float(data, "x"), label=f"{label} x")
            axes[1].plot(t, col_float(data, "y"), linestyle="--", label=f"{label} y")
        if "left_ticks" in data:
            axes[2].plot(t, col_float(data, "left_ticks"), label=f"{label} L")
        if "right_ticks" in data:
            axes[2].plot(t, col_float(data, "right_ticks"), linestyle="--", label=f"{label} R")
    axes[0].set_ylabel("cmd linear.x")
    axes[1].set_ylabel("/rtabmap/odom (m)")
    axes[2].set_ylabel("ticks Hall")
    axes[2].set_xlabel("tempo local do CSV (s)")
    for ax in axes:
        ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False)
    return save_figure(fig, output_dir / output_name(config, "talus_cmd_odom_ticks_timeseries"), style)


def plot_optimization_timeline(config: Mapping[str, Any], artifact_dir: Path, output_dir: Path, style: FigureStyle) -> list[Path]:
    rows = read_csv_rows(resolve_path(str(config.get("csv", "vo_optimization_timeline_metrics.csv")), artifact_dir))
    v = [as_float(r.get("v")) for r in rows]
    labels = [str(r.get("label_csv", int(vv) if math.isfinite(vv) else "")) for r, vv in zip(rows, v)]
    quality = [as_float(r.get("quality_median")) for r in rows]
    nodes = [as_float(r.get("db_Node")) for r in rows]
    failures = [as_float(r.get("registration_failed"), 0.0) for r in rows]

    fig, ax1 = plt.subplots(figsize=figure_size(style, str(config.get("size", "wide"))), constrained_layout=True)
    ax1.plot(v, quality, marker="o", label="Mediana da qualidade VO", color="#4c78a8")
    ax1.set_xlabel("ensaio vNN")
    ax1.set_ylabel("qualidade RTAB-Map (mediana)")
    ax1.set_ylim(bottom=0)
    ax2 = ax1.twinx()
    ax2.plot(v, nodes, marker="s", label="Nós no DB", color="#f58518")
    ax2.set_ylabel("nós no banco RTAB-Map")
    ax2.set_ylim(bottom=0)
    for x, y, fail in zip(v, quality, failures):
        if math.isfinite(fail) and fail > 0 and math.isfinite(y):
            ax1.annotate(str(int(fail)), xy=(x, y), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=style.annotation_font_size)
    if bool(config.get("label_points", False)):
        for x, y, label in zip(v, quality, labels):
            if math.isfinite(x) and math.isfinite(y):
                ax1.annotate(label, xy=(x, y), xytext=(4, 4), textcoords="offset points", fontsize=style.annotation_font_size)
    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
    return save_figure(fig, output_dir / output_name(config, "talus_vo_optimization_timeline"), style)


def draw_box(
    ax,
    xy: tuple[float, float],
    text: str,
    *,
    width: float = 1.55,
    height: float = 0.52,
    color: str = "#e8f1fb",
    fontsize: float = 8.5,
    linestyle: str = "-",
):
    import matplotlib.patches as patches

    x, y = xy
    box = patches.FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.04,rounding_size=0.04",
        linewidth=1.0,
        linestyle=linestyle,
        edgecolor="#2f3b52",
        facecolor=color,
    )
    ax.add_patch(box)
    ax.text(x + width / 2, y + height / 2, text, ha="center", va="center", fontsize=fontsize)
    return (x + width, y + height / 2), (x, y + height / 2)


def draw_arrow(ax, start: tuple[float, float], end: tuple[float, float], text: str | None = None):
    ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "linewidth": 1.0, "color": "#2f3b52"})
    if text:
        mx = (start[0] + end[0]) / 2
        my = (start[1] + end[1]) / 2
        ax.text(mx, my + 0.08, text, ha="center", va="bottom", fontsize=8.0, color="#2f3b52")


def plot_pipeline(config: Mapping[str, Any], _artifact_dir: Path, output_dir: Path, style: FigureStyle) -> list[Path]:
    fig, ax = plt.subplots(figsize=figure_size(style, str(config.get("size", "diagram"))), constrained_layout=True)
    ax.set_axis_off()
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.2)

    ax.text(0.25, 4.85, "Percepção e mapeamento RGB-D", fontsize=8.8, fontweight="bold", color="#1f3a5f")
    ax.text(0.25, 1.85, "Atuação e diagnóstico de movimento", fontsize=8.8, fontweight="bold", color="#245032")

    kinect_r, _ = draw_box(ax, (0.25, 4.0), "Kinect v1\nRGB-D bruto local", width=1.6)
    imu_r, _ = draw_box(ax, (0.25, 3.15), "IMU\nsem magnetômetro", width=1.6, color="#fff4df")
    tf_r, _ = draw_box(ax, (0.25, 2.3), "TF estático\nbase/câmera/IMU", width=1.6, color="#f0f0f0")

    sync_r, sync_l = draw_box(ax, (2.45, 3.35), "Raspberry Pi\nROS 2 Jazzy\nsincronização 0,025 s", width=1.65, height=0.82)
    odom_r, odom_l = draw_box(ax, (4.75, 3.35), "RTAB-Map\nrgbd_odometry\n/rtabmap/odom", width=1.7, height=0.82)
    map_r, map_l = draw_box(ax, (7.05, 3.35), "RTAB-Map\nmapa/grafo\nrtabmap.db", width=1.55, height=0.82)
    _, rel_l = draw_box(ax, (8.9, 3.35), "trajetória\nrelativa\n+ nós DB", width=1.25, height=0.82, color="#e8f1fb")

    script_r, _ = draw_box(ax, (0.25, 0.85), "Scripts de ensaio\npulsos curtos", width=1.6, color="#e5f5e0")
    cmd_r, cmd_l = draw_box(ax, (2.45, 0.85), "/cmd_vel\nmalha aberta", width=1.65, color="#e5f5e0")
    motor_r, motor_l = draw_box(ax, (4.75, 0.85), "Arduino Nano\nponte H + motores", width=1.7, color="#e5f5e0")
    ticks_r, ticks_l = draw_box(ax, (7.05, 0.85), "Ticks Hall\nlog diagnóstico", width=1.55, color="#e5f5e0")
    draw_box(ax, (8.9, 0.85), "Odom. rodas\nnão usada", width=1.25, color="#f7d7d7", linestyle="--")

    draw_arrow(ax, kinect_r, (2.45, 3.95))
    draw_arrow(ax, imu_r, (2.45, 3.75))
    draw_arrow(ax, tf_r, (2.45, 3.55))
    draw_arrow(ax, sync_r, odom_l)
    draw_arrow(ax, odom_r, map_l)
    draw_arrow(ax, map_r, rel_l)
    draw_arrow(ax, script_r, cmd_l)
    draw_arrow(ax, cmd_r, motor_l)
    draw_arrow(ax, motor_r, ticks_l)
    return save_figure(fig, output_dir / output_name(config, "talus_pipeline_ros_rtabmap_openloop"), style)


def generate(config: Mapping[str, Any], output_dir: Path, selected: set[str]) -> list[Path]:
    root = repo_root()
    artifact_dir = resolve_path(str(config["artifact_dir"]), root)
    style = style_from_mapping(config.get("style") if isinstance(config.get("style"), Mapping) else None)
    apply_style(style)
    output_dir.mkdir(parents=True, exist_ok=True)

    figure_configs = config.get("figures", {})
    if not isinstance(figure_configs, Mapping):
        raise ValueError("preset key 'figures' must be an object")

    generated: list[Path] = []
    dispatch = {
        "trajectories": lambda c: plot_trajectories(c, artifact_dir, output_dir, style),
        "quality_summary": lambda c: plot_quality_summary(c, artifact_dir, output_dir, style),
        "cmd_odom_ticks": lambda c: plot_cmd_odom_ticks(c, artifact_dir, output_dir, style),
        "motor_forward_deadband": lambda c: plot_deadband_grouped(
            c,
            artifact_dir,
            output_dir,
            style,
            default_csv="motor_deadband_v151_v155.csv",
            default_output="talus_motor_forward_deadband_v151_v155",
            x_key="linear_x",
            x_label="ensaio e comando linear.x",
        ),
        "motor_spin_deadband": lambda c: plot_deadband_grouped(
            c,
            artifact_dir,
            output_dir,
            style,
            default_csv="spin_deadband_v170_v175.csv",
            default_output="talus_motor_spin_deadband_v170_v175",
            x_key="angular_z",
            x_label="ensaio e comando angular.z",
        ),
        "motor_deadband_overview": lambda c: plot_motor_deadband_overview(c, artifact_dir, output_dir, style),
        "static_drift": lambda c: plot_static_drift(c, artifact_dir, output_dir, style),
        "optimization_timeline": lambda c: plot_optimization_timeline(c, artifact_dir, output_dir, style),
        "pipeline": lambda c: plot_pipeline(c, artifact_dir, output_dir, style),
    }

    for name in FIGURE_ORDER:
        if selected and name not in selected:
            continue
        fig_config = figure_configs.get(name, {})
        if not isinstance(fig_config, Mapping) or not enabled(fig_config):
            continue
        generated.extend(dispatch[name](fig_config))
        plt.close("all")
    return generated


def export_to_monografia(paths: Iterable[Path], target_dir: Path, *, overwrite: bool, formats: set[str]) -> list[Path]:
    target_dir.mkdir(parents=True, exist_ok=True)
    copied: list[Path] = []
    for source in paths:
        if source.suffix.lower().lstrip(".") not in formats:
            continue
        dest = target_dir / source.name
        if dest.exists() and not overwrite:
            raise FileExistsError(f"Refusing to overwrite {dest}; pass --overwrite")
        shutil.copy2(source, dest)
        copied.append(dest)
    return copied


def main() -> int:
    root = repo_root()
    parser = argparse.ArgumentParser(description="Generate Talus-Droid VO/floor figures from a JSON preset.")
    parser.add_argument("--preset", type=Path, help="JSON preset path, relative to repo root or absolute. Required unless --list-figures is used.")
    parser.add_argument("--output-dir", type=Path, help="Output directory. Defaults to preset output_dir.")
    parser.add_argument("--figures", nargs="+", default=["all"], help=f"Figure names or 'all'. Options: {', '.join(FIGURE_ORDER)}")
    parser.add_argument("--list-figures", action="store_true", help="List supported figure keys and exit.")
    parser.add_argument("--export-monografia", type=Path, help="Explicitly copy generated figures to tcc-monografia/figuras.")
    parser.add_argument("--export-formats", nargs="+", default=["png"], help="Formats to copy when exporting to monografia.")
    parser.add_argument("--overwrite", action="store_true", help="Allow overwriting files during monografia export.")
    args = parser.parse_args()

    if args.list_figures:
        print("\n".join(FIGURE_ORDER))
        return 0

    if args.preset is None:
        parser.error("--preset is required unless --list-figures is used")

    preset_path = resolve_path(args.preset, root)
    config = read_json(preset_path)
    output_dir = args.output_dir or resolve_path(str(config.get("output_dir", "artifacts/figures/generated")), root)
    if not output_dir.is_absolute():
        output_dir = root / output_dir
    requested = set() if "all" in args.figures else set(args.figures)
    invalid = requested.difference(FIGURE_ORDER)
    if invalid:
        raise ValueError(f"Unknown figure key(s): {', '.join(sorted(invalid))}")

    generated = generate(config, output_dir, requested)
    print(f"Generated {len(generated)} file(s) in {output_dir}")
    for path in generated:
        print(path)

    if args.export_monografia:
        copied = export_to_monografia(
            generated,
            args.export_monografia,
            overwrite=args.overwrite,
            formats={fmt.lower().lstrip(".") for fmt in args.export_formats},
        )
        print(f"Exported {len(copied)} file(s) to {args.export_monografia}")
        for path in copied:
            print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
