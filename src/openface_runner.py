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


def load_openface_rows(csv_path: str | Path) -> list[dict[str, str]]:
    path = Path(csv_path)
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader)
