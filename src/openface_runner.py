from __future__ import annotations

import csv
import subprocess
from pathlib import Path

from .schemas import OpenFaceTrackInput


def discover_openface_csvs(input_dir: str | Path, video_id: str | None = None) -> list[OpenFaceTrackInput]:
    directory = Path(input_dir)
    tracks: list[OpenFaceTrackInput] = []

    for csv_path in sorted(directory.glob("*.csv")):
        stem = csv_path.stem
        person_id = _extract_person_id(stem)
        resolved_video_id = video_id or _extract_video_id(stem, person_id)
        tracks.append(
            OpenFaceTrackInput(
                video_id=resolved_video_id,
                person_id=person_id,
                csv_path=csv_path,
            )
        )

    return tracks


def _extract_person_id(stem: str) -> str:
    parts = stem.split("_")
    for part in reversed(parts):
        if part.lower().startswith("p") and part[1:].isdigit():
            return part.lower()
    return "p001"


def _extract_video_id(stem: str, person_id: str) -> str:
    suffix = f"_{person_id}"
    if stem.endswith(suffix):
        return stem[: -len(suffix)] or "video"
    return stem


def run_openface_feature_extraction(
    executable: str | Path,
    input_path: str | Path,
    output_dir: str | Path,
    extra_args: list[str] | None = None,
) -> subprocess.CompletedProcess[str]:
    command = [
        str(executable),
        "-f",
        str(input_path),
        "-out_dir",
        str(output_dir),
    ]
    if extra_args:
        command.extend(extra_args)

    return subprocess.run(command, check=True, text=True, capture_output=True)


def run_openface_multiface_video(
    executable: str | Path,
    video_path: str | Path,
    output_dir: str | Path,
    extra_args: list[str] | None = None,
) -> Path:
    command = [
        str(executable),
        "-f",
        str(video_path),
        "-out_dir",
        str(output_dir),
    ]
    if extra_args:
        command.extend(extra_args)

    subprocess.run(command, check=True, text=True, capture_output=True)
    return find_openface_output_csv(video_path, output_dir)


def find_openface_output_csv(video_path: str | Path, output_dir: str | Path) -> Path:
    video_stem = Path(video_path).stem
    directory = Path(output_dir)

    preferred = directory / f"{video_stem}.csv"
    if preferred.exists():
        return preferred

    csv_files = sorted(directory.glob("*.csv"), key=lambda path: path.stat().st_mtime, reverse=True)
    if not csv_files:
        raise FileNotFoundError(f"未在输出目录中找到 OpenFace CSV: {directory}")
    return csv_files[0]


def load_openface_rows(csv_path: str | Path) -> list[dict[str, str]]:
    path = Path(csv_path)
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def split_multiface_rows(
    rows: list[dict[str, str]],
    video_id: str,
) -> list[tuple[OpenFaceTrackInput, list[dict[str, str]]]]:
    grouped: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        face_id = row.get("face_id", "").strip()
        if face_id == "":
            face_id = "0"
        person_id = f"p{int(float(face_id)) + 1:03d}" if face_id.replace(".", "", 1).isdigit() else f"p_{face_id}"
        grouped.setdefault(person_id, []).append(row)

    tracks: list[tuple[OpenFaceTrackInput, list[dict[str, str]]]] = []
    for person_id, person_rows in sorted(grouped.items()):
        track = OpenFaceTrackInput(video_id=video_id, person_id=person_id, csv_path=Path(f"{video_id}_{person_id}.csv"))
        tracks.append((track, person_rows))

    return tracks
