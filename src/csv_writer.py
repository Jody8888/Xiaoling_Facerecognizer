from __future__ import annotations

import csv
from pathlib import Path

from .schemas import WindowFeature


CSV_COLUMNS = [
    "video_id",
    "person_id",
    "window_index",
    "t_start_sec",
    "t_end_sec",
    "t_center_sec",
    "valid_frame_ratio",
    "action_amplitude",
    "perclos",
    "blink_rate",
    "blink_duration_mean",
    "au45_mean",
    "mar_mean",
    "yawn_count",
    "head_pose_var",
    "pose_rx_mean",
    "confidence_mean",
]


def write_window_features(output_csv: str | Path, rows: list[WindowFeature]) -> None:
    path = Path(output_csv)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "video_id": row.video_id,
                    "person_id": row.person_id,
                    "window_index": row.window_index,
                    "t_start_sec": _fmt(row.t_start_sec),
                    "t_end_sec": _fmt(row.t_end_sec),
                    "t_center_sec": _fmt(row.t_center_sec),
                    "valid_frame_ratio": _fmt(row.valid_frame_ratio),
                    "action_amplitude": _fmt(row.action_amplitude),
                    "perclos": _fmt(row.perclos),
                    "blink_rate": _fmt(row.blink_rate),
                    "blink_duration_mean": _fmt(row.blink_duration_mean),
                    "au45_mean": _fmt(row.au45_mean),
                    "mar_mean": _fmt(row.mar_mean),
                    "yawn_count": row.yawn_count,
                    "head_pose_var": _fmt(row.head_pose_var),
                    "pose_rx_mean": _fmt(row.pose_rx_mean),
                    "confidence_mean": _fmt(row.confidence_mean),
                }
            )


def _fmt(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value:.6f}"
