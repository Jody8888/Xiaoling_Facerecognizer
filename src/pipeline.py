from __future__ import annotations

from pathlib import Path

from .config import load_config
from .csv_writer import write_window_features
from .feature_engineering import build_track_features
from .openface_runner import (
    discover_openface_csvs,
    load_openface_rows,
    run_openface_multiface_video,
    split_multiface_rows,
)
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


def process_video_with_openface(
    video_path: str | Path,
    output_csv: str | Path,
    openface_executable: str | Path,
    work_dir: str | Path,
    config_path: str | Path | None = None,
    video_id: str | None = None,
    extra_openface_args: list[str] | None = None,
) -> list[WindowFeature]:
    config = load_config(config_path)
    video_path = Path(video_path)
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    resolved_video_id = video_id or video_path.stem
    openface_csv = run_openface_multiface_video(
        executable=openface_executable,
        video_path=video_path,
        output_dir=work_dir,
        extra_args=extra_openface_args,
    )

    rows = load_openface_rows(openface_csv)
    track_rows = split_multiface_rows(rows, video_id=resolved_video_id)

    all_windows: list[WindowFeature] = []
    for track, person_rows in track_rows:
        track_features = build_track_features(track, person_rows, config.thresholds)
        windows = aggregate_track_windows(track_features, config)
        all_windows.extend(windows)

    all_windows.sort(key=lambda row: (row.video_id, row.person_id, row.t_start_sec))
    write_window_features(output_csv, all_windows)
    return all_windows
