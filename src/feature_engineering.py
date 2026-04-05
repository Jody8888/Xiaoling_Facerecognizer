from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import fmean

from .schemas import FrameFeature, OpenFaceTrackInput, ThresholdConfig


LEFT_EYE = [36, 37, 38, 39, 40, 41]
RIGHT_EYE = [42, 43, 44, 45, 46, 47]
MOUTH_INNER = [60, 61, 62, 63, 64, 65, 66, 67]
FACE_POINTS = list(range(68))


@dataclass(slots=True)
class Event:
    start_sec: float
    end_sec: float

    @property
    def duration_sec(self) -> float:
        return max(0.0, self.end_sec - self.start_sec)


@dataclass(slots=True)
class TrackFeatureSet:
    frames: list[FrameFeature]
    blinks: list[Event]
    yawns: list[Event]


def build_track_features(
    track: OpenFaceTrackInput,
    rows: list[dict[str, str]],
    thresholds: ThresholdConfig,
) -> TrackFeatureSet:
    frames: list[FrameFeature] = []
    previous_landmarks: list[tuple[float, float]] | None = None

    for row in rows:
        timestamp_sec = _to_float(row.get("timestamp"), default=None)
        if timestamp_sec is None:
            frame = _to_float(row.get("frame"), default=0.0)
            timestamp_sec = frame

        success = int(_to_float(row.get("success"), default=0.0) or 0)
        confidence = _to_float(row.get("confidence"), default=0.0) or 0.0
        landmarks = _extract_landmarks(row)
        face_size = _compute_face_size(landmarks)

        ear = _compute_ear(landmarks) if landmarks else None
        mar = _compute_mar(landmarks) if landmarks else None
        frame_motion_norm = _compute_frame_motion(previous_landmarks, landmarks, face_size)

        frames.append(
            FrameFeature(
                video_id=track.video_id,
                person_id=track.person_id,
                timestamp_sec=timestamp_sec,
                success=success,
                confidence=confidence,
                ear=ear,
                mar=mar,
                au45_r=_to_float(row.get("AU45_r"), default=None),
                au25_r=_to_float(row.get("AU25_r"), default=None),
                au26_r=_to_float(row.get("AU26_r"), default=None),
                pose_rx=_to_float(row.get("pose_Rx"), default=None),
                pose_ry=_to_float(row.get("pose_Ry"), default=None),
                pose_rz=_to_float(row.get("pose_Rz"), default=None),
                frame_motion_norm=frame_motion_norm,
            )
        )
        previous_landmarks = landmarks or previous_landmarks

    blinks = detect_blinks(frames, thresholds)
    yawns = detect_yawns(frames, thresholds)
    return TrackFeatureSet(frames=frames, blinks=blinks, yawns=yawns)


def detect_blinks(frames: list[FrameFeature], thresholds: ThresholdConfig) -> list[Event]:
    events: list[Event] = []
    start_sec: float | None = None

    for frame in frames:
        closed = (
            frame.success == 1
            and frame.ear is not None
            and frame.ear < thresholds.ear_threshold
        )

        if closed and start_sec is None:
            start_sec = frame.timestamp_sec
        elif not closed and start_sec is not None:
            event = Event(start_sec=start_sec, end_sec=frame.timestamp_sec)
            if thresholds.min_blink_duration_sec <= event.duration_sec <= thresholds.max_blink_duration_sec:
                events.append(event)
            start_sec = None

    if start_sec is not None and frames:
        event = Event(start_sec=start_sec, end_sec=frames[-1].timestamp_sec)
        if thresholds.min_blink_duration_sec <= event.duration_sec <= thresholds.max_blink_duration_sec:
            events.append(event)

    return events


def detect_yawns(frames: list[FrameFeature], thresholds: ThresholdConfig) -> list[Event]:
    events: list[Event] = []
    start_sec: float | None = None

    for frame in frames:
        mouth_open = (
            frame.success == 1
            and frame.mar is not None
            and frame.mar >= thresholds.mar_yawn_threshold
            and (frame.au25_r is None or frame.au25_r > 0.5)
            and (frame.au26_r is None or frame.au26_r > 0.5)
        )

        if mouth_open and start_sec is None:
            start_sec = frame.timestamp_sec
        elif not mouth_open and start_sec is not None:
            event = Event(start_sec=start_sec, end_sec=frame.timestamp_sec)
            if event.duration_sec >= thresholds.min_yawn_duration_sec:
                events.append(event)
            start_sec = None

    if start_sec is not None and frames:
        event = Event(start_sec=start_sec, end_sec=frames[-1].timestamp_sec)
        if event.duration_sec >= thresholds.min_yawn_duration_sec:
            events.append(event)

    return events


def _extract_landmarks(row: dict[str, str]) -> list[tuple[float, float]] | None:
    landmarks: list[tuple[float, float]] = []
    for index in FACE_POINTS:
        x = _to_float(row.get(f"x_{index}"), default=None)
        y = _to_float(row.get(f"y_{index}"), default=None)
        if x is None or y is None:
            return None
        landmarks.append((x, y))
    return landmarks


def _compute_face_size(landmarks: list[tuple[float, float]] | None) -> float | None:
    if not landmarks:
        return None
    xs = [point[0] for point in landmarks]
    width = max(xs) - min(xs)
    return width if width > 1e-6 else None


def _compute_frame_motion(
    previous_landmarks: list[tuple[float, float]] | None,
    current_landmarks: list[tuple[float, float]] | None,
    face_size: float | None,
) -> float | None:
    if not previous_landmarks or not current_landmarks or not face_size:
        return None

    displacements = [
        math.dist(prev, curr) / face_size
        for prev, curr in zip(previous_landmarks, current_landmarks)
    ]
    return fmean(displacements) if displacements else None


def _compute_ear(landmarks: list[tuple[float, float]]) -> float | None:
    left = _eye_aspect_ratio(landmarks, LEFT_EYE)
    right = _eye_aspect_ratio(landmarks, RIGHT_EYE)
    if left is None or right is None:
        return None
    return (left + right) / 2.0


def _compute_mar(landmarks: list[tuple[float, float]]) -> float | None:
    mouth = [landmarks[index] for index in MOUTH_INNER]
    vertical_1 = math.dist(mouth[1], mouth[7])
    vertical_2 = math.dist(mouth[2], mouth[6])
    vertical_3 = math.dist(mouth[3], mouth[5])
    horizontal = math.dist(mouth[0], mouth[4])
    if horizontal <= 1e-6:
        return None
    return (vertical_1 + vertical_2 + vertical_3) / (3.0 * horizontal)


def _eye_aspect_ratio(landmarks: list[tuple[float, float]], indices: list[int]) -> float | None:
    points = [landmarks[index] for index in indices]
    horizontal = math.dist(points[0], points[3])
    if horizontal <= 1e-6:
        return None
    vertical_1 = math.dist(points[1], points[5])
    vertical_2 = math.dist(points[2], points[4])
    return (vertical_1 + vertical_2) / (2.0 * horizontal)


def _to_float(value: str | None, default: float | None) -> float | None:
    if value is None or value == "":
        return default
    try:
        return float(value)
    except ValueError:
        return default
