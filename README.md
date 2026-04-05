# Xiaoling Facerecognizer

基于 OpenFace 的多人脸疲劳 / 动作幅度特征提取工具。

当前版本优先完成以下能力：

- 解析每个人的人脸轨迹对应的 OpenFace CSV
- 计算疲劳相关与动作幅度相关特征
- 按时间窗聚合
- 输出最终特征 CSV

## 当前实现范围

第一版将系统拆成两条路径：

1. 已有单人 OpenFace CSV 时，直接生成最终特征 CSV
2. 预留完整视频处理接口，用于后续接入多人脸跟踪与 OpenFace 批处理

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

后续将继续补充：

- 多人脸检测与跟踪
- 自动裁剪单人轨迹
- 自动调用 OpenFace
- 端到端视频输入
