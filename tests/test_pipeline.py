from pathlib import Path

from analysis.pipeline import (
    FILTER_END,
    FILTER_START,
    iqr_assessment,
    load_dataset,
    run_pipeline,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_pipeline_outputs_exist():
    results = run_pipeline(PROJECT_ROOT)
    assert results["cleaning"]["final_rows"] >= 2
    assert results["analysis"]["correlation"]
    assert (PROJECT_ROOT / "outputs/static/static_01_sensor162_boxplot.png").exists()
    assert (PROJECT_ROOT / "outputs/static/static_02_correlation_heatmap.png").exists()
    assert (PROJECT_ROOT / "outputs/static/static_03_sensor163_histogram.png").exists()
    assert (PROJECT_ROOT / "outputs/animations/animation_01_chronological_windows.html").exists()
    assert (PROJECT_ROOT / "outputs/animations/animation_02_group_progression.html").exists()


def test_filter_period_definitions():
    assert str(FILTER_START) == "2008-07-19 11:55:00"
    assert str(FILTER_END) == "2008-08-31 23:59:59"


def test_iqr_assessment_handles_small_series():
    result = iqr_assessment([1.0])
    assert result["count"] == 1
    assert result["flagged_count"] == 0


def test_missing_columns_raise_value_error(tmp_path):
    data = tmp_path / "data.data"
    labels = tmp_path / "labels.data"
    data.write_text("1 2\n", encoding="utf-8")
    labels.write_text("-1 19/07/2008 11:55:00\n", encoding="utf-8")
    try:
        load_dataset(data, labels)
    except ValueError as exc:
        assert "Sensor" in str(exc)
    else:
        raise AssertionError("Missing required sensor columns did not raise ValueError")
