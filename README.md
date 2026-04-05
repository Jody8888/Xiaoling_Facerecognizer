# Xiaoling Facerecognizer

基于 OpenFace 的多人脸疲劳 / 动作幅度特征提取工具。

当前版本优先完成以下能力：

- 输入原始视频，调用 OpenFace 后直接生成每个人的最终特征 CSV
- 解析每个人的人脸轨迹对应的 OpenFace CSV
- 计算疲劳相关与动作幅度相关特征
- 按时间窗聚合
- 输出最终特征 CSV

## 当前实现范围

当前版本支持两条路径：

1. 输入原始视频，调用 OpenFace 的多人脸程序后直接生成最终特征 CSV
2. 已有单人 OpenFace CSV 时，直接生成最终特征 CSV

## 目录

- `config/default.toml`：默认配置
- `src/main.py`：命令行入口
- `src/pipeline.py`：主流程
- `src/openface_runner.py`：OpenFace 调用与 CSV 发现
- `src/feature_engineering.py`：帧级特征计算
- `src/window_aggregator.py`：时间窗聚合
- `src/csv_writer.py`：CSV 写出

## 快速使用

前提：

- 已经得到每个人对应的 OpenFace CSV 文件
- 每个 CSV 是单人轨迹结果

执行：

```bash
python3 -m src.main process-video \
  --video /path/to/input.mp4 \
  --openface-bin /path/to/FaceLandmarkVidMulti \
  --output-csv /path/to/features.csv
```

或在已经有 OpenFace 单人 CSV 时执行：

```bash
python3 -m src.main aggregate-openface \
  --input-dir /path/to/openface_outputs \
  --output-csv /path/to/features.csv
```

如果文件名中无法解析出 `person_id`，可以使用：

```bash
python3 -m src.main aggregate-openface \
  --input-dir /path/to/openface_outputs \
  --output-csv /path/to/features.csv \
  --video-id demo_video
```

## OpenFace CSV 命名建议

建议一个人对应一个 CSV，文件名中包含人物编号，例如：

- `demo_video_p001.csv`
- `demo_video_p002.csv`
- `demo_video_p003.csv`

默认会优先从文件名中解析 `person_id`。

## 后续扩展

限制说明：

- `process-video` 当前依赖 OpenFace 多人脸输出中的 `face_id` 来区分人物
- 如果同屏人数多、遮挡多，`face_id` 稳定性可能不足
- 更强的外部跟踪器版本后续再补
