from __future__ import annotations


class FaceCropperNotImplementedError(NotImplementedError):
    """Raised when the face cropper backend is not implemented yet."""


def generate_face_tracks(*args, **kwargs):
    raise FaceCropperNotImplementedError(
        "单人人脸轨迹裁剪模块尚未接入。当前版本先支持从 OpenFace CSV 聚合特征。"
    )
