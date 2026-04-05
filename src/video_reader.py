from __future__ import annotations

from pathlib import Path


def validate_video_path(video_path: str | Path) -> Path:
    path = Path(video_path)
    if not path.exists():
        raise FileNotFoundError(f"视频不存在: {path}")
    return path
