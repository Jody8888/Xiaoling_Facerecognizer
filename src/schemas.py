from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class ThresholdConfig:
    ear_threshold: float = 0.20
    au45_threshold: float = 1.0
    mar_yawn_threshold: float = 0.60
    min_blink_duration_sec: float = 0.10
    max_blink_duration_sec: float = 0.80
    min_yawn_duration_sec: float = 0.80


@dataclass(slots=True)
class PipelineConfig:
    window_size_sec: float = 3.0
    window_step_sec: float = 1.0
    min_valid_frame_ratio: float = 0.6


@dataclass(slots=True)
class NormalizationConfig:
    face_size_mode: str = "bbox_width"


@dataclass(slots=True)
class AppConfig:
    pipeline: PipelineConfig = field(default_factory=PipelineConfig)
    thresholds: ThresholdConfig = field(default_factory=ThresholdConfig)
    normalization: NormalizationConfig = field(default_factory=NormalizationConfig)
    default_output_csv: str = "outputs/features.csv"


@dataclass(slots=True)
class OpenFaceTrackInput:
    video_id: str
    person_id: str
    csv_path: Path


@dataclass(slots=True)
class FrameFeature:
    video_id: str
    person_id: str
    timestamp_sec: float
    success: int
    confidence: float
    ear: float | None
    mar: float | None
    au45_r: float | None
    au25_r: float | None
    au26_r: float | None
    pose_rx: float | None
    pose_ry: float | None
    pose_rz: float | None
    frame_motion_norm: float | None


@dataclass(slots=True)
class WindowFeature:
    video_id: str
    person_id: str
    window_index: int
    t_start_sec: float
    t_end_sec: float
    t_center_sec: float
    valid_frame_ratio: float
    action_amplitude: float | None
    perclos: float | None
    blink_rate: float | None
    blink_duration_mean: float | None
    au45_mean: float | None
    mar_mean: float | None
    yawn_count: int
    head_pose_var: float | None
    pose_rx_mean: float | None
    confidence_mean: float | None
