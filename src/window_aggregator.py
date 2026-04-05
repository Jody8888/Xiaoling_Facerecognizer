from __future__ import annotations

from statistics import fmean, pvariance

from .feature_engineering import Event, TrackFeatureSet
from .schemas import AppConfig, WindowFeature


def aggregate_track_windows(
    track_features: TrackFeatureSet,
    config: AppConfig,
) -> list[WindowFeature]:
    frames = sorted(track_features.frames, key=lambda item: item.timestamp_sec)
    if not frames:
        return []

    start_time = frames[0].timestamp_sec
    end_time = frames[-1].timestamp_sec
    window_size = config.pipeline.window_size_sec
    step_size = config.pipeline.window_step_sec

    windows: list[WindowFeature] = []
    window_index = 0
    current_start = start_time

    while current_start <= end_time:
        current_end = current_start + window_size
        window_frames = [frame for frame in frames if current_start <= frame.timestamp_sec < current_end]
        if not window_frames:
            current_start += step_size
            window_index += 1
            continue

        valid_frames = [frame for frame in window_frames if frame.success == 1]
        valid_frame_ratio = len(valid_frames) / len(window_frames)
        reliable = valid_frame_ratio >= config.pipeline.min_valid_frame_ratio

        windows.append(
            WindowFeature(
                video_id=window_frames[0].video_id,
                person_id=window_frames[0].person_id,
                window_index=window_index,
                t_start_sec=current_start,
                t_end_sec=current_end,
                t_center_sec=(current_start + current_end) / 2.0,
                valid_frame_ratio=valid_frame_ratio,
                action_amplitude=_mean_or_none(frame.frame_motion_norm for frame in valid_frames) if reliable else None,
                perclos=_compute_perclos(valid_frames, config.thresholds.ear_threshold) if reliable else None,
                blink_rate=_compute_blink_rate(
                    track_features.blinks,
                    current_start,
                    current_end,
                ) if reliable else None,
                blink_duration_mean=_compute_blink_duration_mean(
                    track_features.blinks,
                    current_start,
                    current_end,
                ) if reliable else None,
                au45_mean=_mean_or_none(frame.au45_r for frame in valid_frames) if reliable else None,
                mar_mean=_mean_or_none(frame.mar for frame in valid_frames) if reliable else None,
                yawn_count=_count_events(track_features.yawns, current_start, current_end) if reliable else 0,
                head_pose_var=_compute_head_pose_var(valid_frames) if reliable else None,
                pose_rx_mean=_mean_or_none(frame.pose_rx for frame in valid_frames) if reliable else None,
                confidence_mean=_mean_or_none(frame.confidence for frame in valid_frames) if reliable else None,
            )
        )

        current_start += step_size
        window_index += 1

    return windows


def _compute_perclos(valid_frames, ear_threshold: float) -> float | None:
    ear_values = [frame.ear for frame in valid_frames if frame.ear is not None]
    if not ear_values:
        return None
    closed_count = sum(1 for frame in valid_frames if frame.ear is not None and frame.ear < ear_threshold)
    return closed_count / len(ear_values) if ear_values else None


def _compute_blink_rate(events: list[Event], start_sec: float, end_sec: float) -> float | None:
    duration = end_sec - start_sec
    if duration <= 0:
        return None
    count = _count_events(events, start_sec, end_sec)
    return count / duration


def _compute_blink_duration_mean(events: list[Event], start_sec: float, end_sec: float) -> float | None:
    selected = [event.duration_sec for event in events if start_sec <= event.start_sec < end_sec]
    return fmean(selected) if selected else None


def _count_events(events: list[Event], start_sec: float, end_sec: float) -> int:
    return sum(1 for event in events if start_sec <= event.start_sec < end_sec)


def _compute_head_pose_var(valid_frames) -> float | None:
    pose_rx = [frame.pose_rx for frame in valid_frames if frame.pose_rx is not None]
    pose_ry = [frame.pose_ry for frame in valid_frames if frame.pose_ry is not None]
    pose_rz = [frame.pose_rz for frame in valid_frames if frame.pose_rz is not None]
    if not pose_rx or not pose_ry or not pose_rz:
        return None
    return pvariance(pose_rx) + pvariance(pose_ry) + pvariance(pose_rz)


def _mean_or_none(values) -> float | None:
    filtered = [value for value in values if value is not None]
    return fmean(filtered) if filtered else None
