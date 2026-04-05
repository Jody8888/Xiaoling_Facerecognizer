from __future__ import annotations

import tomllib
from pathlib import Path

from .schemas import AppConfig, NormalizationConfig, PipelineConfig, ThresholdConfig


def load_config(config_path: str | Path | None) -> AppConfig:
    if config_path is None:
        return AppConfig()

    path = Path(config_path)
    with path.open("rb") as handle:
        raw = tomllib.load(handle)

    pipeline_raw = raw.get("pipeline", {})
    thresholds_raw = raw.get("thresholds", {})
    normalization_raw = raw.get("normalization", {})
    io_raw = raw.get("io", {})

    return AppConfig(
        pipeline=PipelineConfig(
            window_size_sec=float(pipeline_raw.get("window_size_sec", 3.0)),
            window_step_sec=float(pipeline_raw.get("window_step_sec", 1.0)),
            min_valid_frame_ratio=float(pipeline_raw.get("min_valid_frame_ratio", 0.6)),
        ),
        thresholds=ThresholdConfig(
            ear_threshold=float(thresholds_raw.get("ear_threshold", 0.20)),
            au45_threshold=float(thresholds_raw.get("au45_threshold", 1.0)),
            mar_yawn_threshold=float(thresholds_raw.get("mar_yawn_threshold", 0.60)),
            min_blink_duration_sec=float(thresholds_raw.get("min_blink_duration_sec", 0.10)),
            max_blink_duration_sec=float(thresholds_raw.get("max_blink_duration_sec", 0.80)),
            min_yawn_duration_sec=float(thresholds_raw.get("min_yawn_duration_sec", 0.80)),
        ),
        normalization=NormalizationConfig(
            face_size_mode=str(normalization_raw.get("face_size_mode", "bbox_width")),
        ),
        default_output_csv=str(io_raw.get("default_output_csv", "outputs/features.csv")),
    )
