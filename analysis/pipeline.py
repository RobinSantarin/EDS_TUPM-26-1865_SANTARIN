from pathlib import Path
import json
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype
import plotly.graph_objects as go


SENSOR_1 = "Sensor_162"
SENSOR_2 = "Sensor_163"
FILTER_START = pd.Timestamp("2008-07-19 11:55:00")
FILTER_END = pd.Timestamp("2008-08-31 23:59:59")


def load_dataset(raw_data_path, labels_path):
    data_path = Path(raw_data_path)
    labels_path = Path(labels_path)
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {data_path}")
    if not labels_path.exists():
        raise FileNotFoundError(f"Label file not found: {labels_path}")

    data = pd.read_csv(
        data_path,
        sep=r"\s+",
        header=None,
        na_values=["NaN"],
    )
    data.columns = [f"Sensor_{i + 1:03d}" for i in range(data.shape[1])]

    labels = pd.read_csv(
        labels_path,
        sep=r"\s+",
        header=None,
        names=["quality", "timestamp"],
    )
    labels["timestamp"] = pd.to_datetime(
        labels["timestamp"],
        format="%d/%m/%Y %H:%M:%S",
        errors="coerce",
    )
    labels["quality"] = pd.to_numeric(labels["quality"], errors="coerce")
    labels["quality_group"] = labels["quality"].map(
        {-1: "Pass", 1: "Fail"}
    )

    combined = pd.concat([labels, data], axis=1)
    if combined.shape[0] < 2:
        raise ValueError("The dataset contains insufficient observations.")
    for column in (SENSOR_1, SENSOR_2):
        if column not in combined.columns:
            raise ValueError(f"Required column missing: {column}")
    return combined


def standardize(df):
    result = df.copy()
    conversion_failures = {}
    for column in (SENSOR_1, SENSOR_2, "quality"):
        original_missing = result[column].isna().sum()
        result[column] = pd.to_numeric(result[column], errors="coerce")
        conversion_failures[column] = int(
            result[column].isna().sum() - original_missing
        )
    return result, conversion_failures


def filter_period(df):
    before = len(df)
    mask = df["timestamp"].between(FILTER_START, FILTER_END, inclusive="both")
    filtered = df.loc[mask].copy()
    filtered["observation_id"] = np.arange(1, len(filtered) + 1)
    return filtered, before, len(filtered)


def clean_data(df):
    result = df.copy()
    original_missing = {
        column: int(result[column].isna().sum())
        for column in (SENSOR_1, SENSOR_2)
    }
    before_duplicates = len(result)
    result = result.drop_duplicates()
    duplicates_removed = before_duplicates - len(result)

    invalid_values = {}
    for column in (SENSOR_1, SENSOR_2):
        if not is_numeric_dtype(result[column]):
            raise ValueError(f"{column} is not numerical.")
        invalid = ((result[column] == np.inf) | (result[column] == -np.inf)).sum()
        invalid_values[column] = int(invalid)
        result.loc[:, column] = result[column].replace([np.inf, -np.inf], np.nan)

    missing_imputed = {}
    for column in (SENSOR_1, SENSOR_2):
        median = result[column].median()
        missing_imputed[column] = int(result[column].isna().sum())
        if pd.isna(median):
            raise ValueError(f"{column} has no valid observations.")
        result[column] = result[column].fillna(median)

    return result, {
        "original_missing": original_missing,
        "duplicates_removed": duplicates_removed,
        "invalid_values": invalid_values,
        "missing_imputed": missing_imputed,
        "final_rows": len(result),
    }


def iqr_assessment(series):
    values = np.asarray(pd.Series(series).dropna(), dtype=float)
    if values.size < 4:
        return {
            "count": int(values.size),
            "q1": None,
            "q3": None,
            "iqr": None,
            "lower": None,
            "upper": None,
            "flagged_count": 0,
            "flagged_percentage": 0.0,
            "flags": [],
        }
    q1 = float(np.percentile(values, 25))
    q3 = float(np.percentile(values, 75))
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    flags = (values < lower) | (values > upper)
    return {
        "count": int(values.size),
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower": lower,
        "upper": upper,
        "flagged_count": int(flags.sum()),
        "flagged_percentage": float(100 * flags.mean()),
        "flags": flags.tolist(),
    }


def analyze_data(df):
    if len(df) < 2:
        raise ValueError("Insufficient observations for analysis.")

    statistics = {}
    for column in (SENSOR_1, SENSOR_2):
        values = df[column].dropna().to_numpy(dtype=float)
        if values.size < 2:
            raise ValueError(f"Insufficient observations for {column}.")
        values_series = pd.Series(values)
        q1 = float(np.percentile(values, 25))
        q3 = float(np.percentile(values, 75))
        iqr = iqr_assessment(values)
        statistics[column] = {
            "count": int(values.size),
            "mean": float(np.mean(values)),
            "median": float(np.median(values)),
            "std_sample": float(np.std(values, ddof=1)),
            "variance_sample": float(np.var(values, ddof=1)),
            "skewness": float(values_series.skew()),
            "range": float(np.ptp(values)),
            "q1": q1,
            "q3": q3,
            "iqr": iqr["iqr"],
            "outliers": iqr,
        }

    correlation = float(df[[SENSOR_1, SENSOR_2]].corr(method="pearson").iloc[0, 1])
    if not np.isfinite(correlation):
        raise ValueError("Pearson correlation is undefined for constant or insufficient data.")

    groups = {}
    for label in ("Pass", "Fail"):
        group = df[df["quality_group"] == label]
        record = {}
        for column in (SENSOR_1, SENSOR_2):
            values = group[column].dropna().to_numpy(dtype=float)
            if values.size >= 2:
                assessment = iqr_assessment(values)
                record[column] = {
                    "count": int(values.size),
                    "mean": float(np.mean(values)),
                    "median": float(np.median(values)),
                    "std_sample": float(np.std(values, ddof=1)),
                    "variance_sample": float(np.var(values, ddof=1)),
                    "outlier_count": assessment["flagged_count"],
                }
            else:
                record[column] = {
                    "count": int(values.size),
                    "mean": None,
                    "median": None,
                    "std_sample": None,
                    "variance_sample": None,
                    "outlier_count": 0,
                }
        groups[label] = record

    return {
        "statistics": statistics,
        "correlation": correlation,
        "correlation_method": "Pearson",
        "groups": groups,
    }


def generate_visualizations(df, output_static, output_animation):
    output_static = Path(output_static)
    output_animation = Path(output_animation)
    output_static.mkdir(parents=True, exist_ok=True)
    output_animation.mkdir(parents=True, exist_ok=True)

    plot_df = df[
        [SENSOR_1, SENSOR_2, "quality", "quality_group", "timestamp", "observation_id"]
    ].copy()

    fig, ax = plt.subplots(figsize=(9, 5))
    data_to_plot = [
        plot_df.loc[plot_df["quality_group"] == label, SENSOR_1].dropna()
        for label in ("Pass", "Fail")
    ]
    ax.boxplot(data_to_plot, tick_labels=["Pass", "Fail"], patch_artist=True)
    ax.set_title("Sensor_162 Distribution by Quality Group")
    ax.set_xlabel("Quality group")
    ax.set_ylabel("Sensor_162 (reported sensor value)")
    ax.grid(axis="y", alpha=0.25)
    boxplot_path = output_static / "static_01_sensor162_boxplot.png"
    fig.tight_layout()
    fig.savefig(boxplot_path, dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 6))
    corr = plot_df[[SENSOR_1, SENSOR_2]].corr(method="pearson")
    image = ax.imshow(corr.to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks([0, 1], [SENSOR_1, SENSOR_2])
    ax.set_yticks([0, 1], [SENSOR_1, SENSOR_2])
    for row in range(2):
        for col in range(2):
            ax.text(col, row, f"{corr.iloc[row, col]:.3f}", ha="center", va="center")
    ax.set_title("Selected Sensor Correlation")
    fig.colorbar(image, ax=ax, label="Pearson coefficient")
    heatmap_path = output_static / "static_02_correlation_heatmap.png"
    fig.tight_layout()
    fig.savefig(heatmap_path, dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    for label, color in (("Pass", "#2f855a"), ("Fail", "#c53030")):
        values = plot_df.loc[plot_df["quality_group"] == label, SENSOR_2].dropna()
        ax.hist(values, bins=30, alpha=0.58, color=color, label=label)
    ax.set_title("Sensor_163 Distribution by Quality Group")
    ax.set_xlabel("Sensor_163 (reported sensor value)")
    ax.set_ylabel("Observation count")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    histogram_path = output_static / "static_03_sensor163_histogram.png"
    fig.tight_layout()
    fig.savefig(histogram_path, dpi=160)
    plt.close(fig)

    ordered = plot_df.sort_values("timestamp").reset_index(drop=True)
    frame_count = min(40, len(ordered))
    frame_sizes = np.linspace(10, len(ordered), frame_count, dtype=int)
    frames = []
    for frame_size in frame_sizes:
        portion = ordered.iloc[:frame_size]
        frames.append(go.Frame(
            data=[go.Scatter(
                x=portion["timestamp"],
                y=portion[SENSOR_2],
                mode="markers",
                marker={
                    "size": 7,
                    "color": portion["quality"].map({-1: "#2f855a", 1: "#c53030"}),
                },
                text=portion["quality_group"],
            )],
            name=str(frame_size),
        ))

    first = ordered.iloc[:10]
    fig = go.Figure(
        data=[go.Scatter(
            x=first["timestamp"],
            y=first[SENSOR_2],
            mode="markers",
            marker={
                "size": 7,
                "color": first["quality"].map({-1: "#2f855a", 1: "#c53030"}),
            },
        )],
        layout=go.Layout(
            title="Animation 1: Chronological Sensor_163 Reveals",
            xaxis_title="Test timestamp",
            yaxis_title="Sensor_163 (reported sensor value)",
            yaxis={"range": [ordered[SENSOR_2].min(), ordered[SENSOR_2].max()]},
            updatemenus=[{
                "type": "buttons",
                "buttons": [
                    {"label": "Play", "method": "animate", "args": [None, {"frame": {"duration": 120, "redraw": True}, "fromcurrent": True}]},
                    {"label": "Pause", "method": "animate", "args": [[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}]},
                ],
            }],
        ),
        frames=frames,
    )
    animation_1 = output_animation / "animation_01_chronological_windows.html"
    fig.write_html(animation_1, include_plotlyjs="cdn", full_html=True)

    group_frames = []
    for index, label in enumerate(("Pass", "Fail")):
        portion = plot_df[plot_df["quality_group"] == label].iloc[
            : min(150, len(plot_df[plot_df["quality_group"] == label]))
        ]
        group_frames.append(go.Frame(
            data=[go.Box(
                y=portion[SENSOR_1],
                name=label,
            )],
            name=label,
        ))
    fig2 = go.Figure(
        data=[go.Box(y=plot_df[plot_df["quality_group"] == "Pass"][SENSOR_1], name="Pass")],
        layout=go.Layout(
            title="Animation 2: Pass/Fail Group Progression",
            yaxis_title="Sensor_162 (reported sensor value)",
            updatemenus=[{
                "type": "buttons",
                "buttons": [
                    {"label": "Play", "method": "animate", "args": [None, {"frame": {"duration": 700, "redraw": True}, "fromcurrent": True}]},
                    {"label": "Pause", "method": "animate", "args": [[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}]},
                ],
            }],
        ),
        frames=group_frames,
    )
    animation_2 = output_animation / "animation_02_group_progression.html"
    fig2.write_html(animation_2, include_plotlyjs="cdn", full_html=True)

    return {
        "boxplot": str(boxplot_path),
        "heatmap": str(heatmap_path),
        "histogram": str(histogram_path),
        "animation_1": str(animation_1),
        "animation_2": str(animation_2),
    }


def run_pipeline(project_root):
    root = Path(project_root)
    started = time.perf_counter()
    raw_data = root / "data" / "raw" / "secom.data"
    labels = root / "data" / "raw" / "secom_labels.data"
    processed = root / "data" / "processed"
    static_dir = root / "outputs" / "static"
    animation_dir = root / "outputs" / "animations"
    table_dir = root / "outputs" / "tables"
    processed.mkdir(parents=True, exist_ok=True)
    table_dir.mkdir(parents=True, exist_ok=True)

    df = load_dataset(raw_data, labels)
    df, conversion_failures = standardize(df)
    df, original_rows, retained_rows = filter_period(df)
    df, cleaning = clean_data(df)
    if len(df) < 2:
        raise ValueError("The filtered dataset is insufficient for analysis.")
    analysis = analyze_data(df)
    visualizations = generate_visualizations(df, static_dir, animation_dir)

    cleaned_path = processed / "secom_filtered_cleaned.csv"
    df.to_csv(cleaned_path, index=False)

    cleaning_summary = {
        "source": "UCI SECOM",
        "source_url": "https://archive.ics.uci.edu/dataset/179/secom",
        "license": "CC BY 4.0",
        "filter_start": str(FILTER_START),
        "filter_end": str(FILTER_END),
        "original_rows": original_rows,
        "retained_before_cleaning": retained_rows,
        "conversion_failures": conversion_failures,
        "cleaning": cleaning,
        "selected_variables": [SENSOR_1, SENSOR_2],
        "units": "Not provided by the source; no physical units inferred",
        "comparison_groups": ["Pass (-1)", "Fail (+1)"],
        "analysis": analysis,
        "visualizations": visualizations,
        "elapsed_seconds": time.perf_counter() - started,
    }
    results_path = table_dir / "analysis_results.json"
    cleaning_path = table_dir / "cleaning_summary.json"
    results_path.write_text(json.dumps(cleaning_summary, indent=2), encoding="utf-8")
    cleaning_path.write_text(json.dumps(cleaning, indent=2), encoding="utf-8")
    return cleaning_summary
