from __future__ import annotations

from pathlib import Path

from .face_cropper import generate_face_tracks
from .openface_runner import run_openface_feature_extraction
from .tracker import track_faces_in_video
from .video_reader import validate_video_path


def process_video_end_to_end(
    video_path: str | Path,
    openface_executable: str | Path,
    tmp_dir: str | Path,
) -> None:
    validate_video_path(video_path)
    track_faces_in_video(video_path=video_path, tmp_dir=tmp_dir)
    generate_face_tracks(video_path=video_path, tmp_dir=tmp_dir)
    run_openface_feature_extraction(
        executable=openface_executable,
        input_path=video_path,
        output_dir=tmp_dir,
    )
