from __future__ import annotations

from pathlib import Path

from .config import load_config
from .csv_writer import write_window_features
from .feature_engineering import build_track_features
from .openface_runner import discover_openface_csvs, load_openface_rows
from .schemas import AppConfig, WindowFeature
from .window_aggregator import aggregate_track_windows


def aggregate_openface_directory(
    input_dir: str | Path,
    output_csv: str | Path,
    config_path: str | Path | None = None,
    video_id: str | None = None,
) -> list[WindowFeature]:
    config = load_config(config_path)
    tracks = discover_openface_csvs(input_dir, video_id=video_id)

    all_windows: list[WindowFeature] = []
    for track in tracks:
        rows = load_openface_rows(track.csv_path)
        track_features = build_track_features(track, rows, config.thresholds)
        windows = aggregate_track_windows(track_features, config)
        all_windows.extend(windows)

    all_windows.sort(key=lambda row: (row.video_id, row.person_id, row.t_start_sec))
    write_window_features(output_csv, all_windows)
    return all_windows


def default_output_path(config: AppConfig) -> str:
    return config.default_output_csv
