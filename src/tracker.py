from __future__ import annotations


class TrackerNotImplementedError(NotImplementedError):
    """Raised when the tracking backend is not implemented yet."""


def track_faces_in_video(*args, **kwargs):
    raise TrackerNotImplementedError(
        "多人脸跟踪模块尚未接入。当前版本先支持从 OpenFace CSV 聚合特征。"
    )
