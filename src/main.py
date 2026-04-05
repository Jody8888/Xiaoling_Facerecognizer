from __future__ import annotations

import argparse
from pathlib import Path

from .config import load_config
from .pipeline import aggregate_openface_directory, process_video_with_openface


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Xiaoling Facerecognizer CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    aggregate_parser = subparsers.add_parser(
        "aggregate-openface",
        help="从单人 OpenFace CSV 批量生成最终特征 CSV",
    )
    aggregate_parser.add_argument(
        "--input-dir",
        required=True,
        help="OpenFace CSV 所在目录，一个人一个 CSV",
    )
    aggregate_parser.add_argument(
        "--output-csv",
        required=False,
        help="最终输出 CSV 路径",
    )
    aggregate_parser.add_argument(
        "--config",
        required=False,
        default="config/default.toml",
        help="配置文件路径",
    )
    aggregate_parser.add_argument(
        "--video-id",
        required=False,
        help="可选，强制指定输出中的 video_id",
    )

    video_parser = subparsers.add_parser(
        "process-video",
        help="输入原始视频，调用 OpenFace 后直接输出最终特征 CSV",
    )
    video_parser.add_argument(
        "--video",
        required=True,
        help="输入视频路径",
    )
    video_parser.add_argument(
        "--openface-bin",
        required=True,
        help="OpenFace 多人脸可执行文件路径，例如 FaceLandmarkVidMulti",
    )
    video_parser.add_argument(
        "--output-csv",
        required=False,
        help="最终输出 CSV 路径",
    )
    video_parser.add_argument(
        "--work-dir",
        required=False,
        default="tmp/openface_video",
        help="OpenFace 中间结果输出目录",
    )
    video_parser.add_argument(
        "--config",
        required=False,
        default="config/default.toml",
        help="配置文件路径",
    )
    video_parser.add_argument(
        "--video-id",
        required=False,
        help="可选，强制指定输出中的 video_id",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "aggregate-openface":
        config = load_config(args.config)
        output_csv = args.output_csv or config.default_output_csv
        aggregate_openface_directory(
            input_dir=Path(args.input_dir),
            output_csv=Path(output_csv),
            config_path=args.config,
            video_id=args.video_id,
        )
    elif args.command == "process-video":
        config = load_config(args.config)
        output_csv = args.output_csv or config.default_output_csv
        process_video_with_openface(
            video_path=Path(args.video),
            output_csv=Path(output_csv),
            openface_executable=Path(args.openface_bin),
            work_dir=Path(args.work_dir),
            config_path=args.config,
            video_id=args.video_id,
        )


if __name__ == "__main__":
    main()
