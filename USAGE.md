# 使用文档

## 1. 当前支持的能力

当前版本已经支持以下流程：

1. 输入原始视频
2. 调用 OpenFace 的多人脸视频程序
3. 按人物拆分结果
4. 计算每个人的疲劳 / 动作幅度特征
5. 输出最终特征 CSV

同时也支持另一条兼容路径：

1. 已经有 OpenFace 单人 CSV
2. 直接聚合生成最终特征 CSV

需要注意：

- 当前视频模式依赖 OpenFace 多人脸输出中的 `face_id`
- 在 11 人同屏、遮挡、交叉运动明显的场景下，`person_id` 稳定性仍可能受影响
- 更强的外部跟踪器版本暂未接入

## 2. 输入格式

当前支持两种输入模式：

1. 原始视频输入
2. OpenFace CSV 目录输入

### 2.1 原始视频输入方式

使用命令：

```bash
python3 -m src.main process-video \
  --video /path/to/input.mp4 \
  --openface-bin /path/to/FaceLandmarkVidMulti \
  --output-csv /path/to/features.csv
```

参数说明：

- `--video`：原始输入视频
- `--openface-bin`：OpenFace 多人脸程序路径，通常是 `FaceLandmarkVidMulti`
- `--output-csv`：最终输出特征 CSV 路径
- `--work-dir`：OpenFace 中间结果目录，可选
- `--config`：配置文件路径，可选
- `--video-id`：可选，强制指定输出中的 `video_id`

当前视频模式对 OpenFace 的要求：

- 需要 OpenFace 已经安装完成
- 需要可直接从命令行执行 `FaceLandmarkVidMulti`
- OpenFace 输出 CSV 中需要包含 `face_id`、关键点、AU、头姿、时间戳等字段

### 2.2 OpenFace CSV 输入方式

程序输入是一个目录：

- 目录中包含若干个 `.csv` 文件
- 每个 `.csv` 文件对应一个人
- 每个 `.csv` 文件是 OpenFace 对单人人脸轨迹运行后的结果

例如：

```text
openface_outputs/
  demo_video_p001.csv
  demo_video_p002.csv
  demo_video_p003.csv
```

推荐命名规则：

- `视频ID_人物ID.csv`

例如：

- `demo_video_p001.csv`
- `demo_video_p002.csv`
- `demo_video_p003.csv`

这样程序会自动解析：

- `video_id = demo_video`
- `person_id = p001 / p002 / p003`

如果文件名中没有明确的 `person_id`，程序会默认使用：

- `p001`

如果你希望强制指定 `video_id`，可以在命令行中通过 `--video-id` 传入。

### 2.3 OpenFace CSV 必要字段

输入 CSV 至少应包含以下字段：

- `timestamp`
- `confidence`
- `success`
- `pose_Rx`
- `pose_Ry`
- `pose_Rz`
- `AU25_r`
- `AU26_r`
- `AU45_r`
- `x_0` 到 `x_67`
- `y_0` 到 `y_67`

说明：

- `x_0 ~ x_67` 和 `y_0 ~ y_67` 用于计算眼睛开合、嘴巴张开、动作幅度
- `pose_Rx / pose_Ry / pose_Rz` 用于计算头姿波动
- `AU45_r` 用于眼部闭合辅助特征
- `AU25_r / AU26_r` 用于辅助识别打哈欠

### 2.4 输入示例

示例文件位于：

- [examples/openface_csv/demo_video_p001.csv](/Users/jody/Documents/Projects/Xiaoling_Facerecognizer/examples/openface_csv/demo_video_p001.csv)

## 3. 如何运行

### 3.1 方式一：输入原始视频

在项目根目录执行：

```bash
python3 -m src.main process-video \
  --video /path/to/input.mp4 \
  --openface-bin /path/to/FaceLandmarkVidMulti \
  --output-csv outputs/features.csv
```

### 3.2 方式二：输入 OpenFace CSV 目录

在项目根目录执行：

```bash
python3 -m src.main aggregate-openface \
  --input-dir examples/openface_csv \
  --output-csv outputs/features.csv
```

含义：

- `process-video`：输入原始视频直接处理
- `aggregate-openface`：输入已有 OpenFace CSV 目录进行聚合

### 3.3 指定配置文件

默认配置文件是：

- [config/default.toml](/Users/jody/Documents/Projects/Xiaoling_Facerecognizer/config/default.toml)

如果要显式指定配置文件：

```bash
python3 -m src.main aggregate-openface \
  --input-dir /path/to/openface_outputs \
  --output-csv /path/to/features.csv \
  --config config/default.toml
```

### 3.4 强制指定 video_id

如果输入 CSV 的文件名不方便解析 `video_id`，可以手动传入：

```bash
python3 -m src.main aggregate-openface \
  --input-dir /path/to/openface_outputs \
  --output-csv /path/to/features.csv \
  --video-id demo_video
```

## 4. 输出格式

### 4.1 输出文件

程序输出一个 CSV 文件，例如：

- `outputs/features.csv`

输出粒度为：

- 每个人
- 每个时间窗
- 一行

默认时间窗配置：

- 窗口长度：`3.0 秒`
- 窗口步长：`1.0 秒`

### 4.2 输出字段说明

最终输出 CSV 包含以下字段：

- `video_id`：视频标识
- `person_id`：人物编号
- `window_index`：时间窗编号
- `t_start_sec`：时间窗起始时间（相对视频开始，秒）
- `t_end_sec`：时间窗结束时间（秒）
- `t_center_sec`：时间窗中心时间（秒）
- `valid_frame_ratio`：当前窗口中有效帧占比
- `action_amplitude`：动作幅度
- `perclos`：闭眼比例
- `blink_rate`：眨眼频率（次/秒）
- `blink_duration_mean`：平均眨眼持续时间（秒）
- `au45_mean`：`AU45_r` 的窗口平均值
- `mar_mean`：嘴部张开程度均值
- `yawn_count`：打哈欠次数
- `head_pose_var`：头姿波动量
- `pose_rx_mean`：平均低头程度
- `confidence_mean`：OpenFace 置信度均值

### 4.3 输出字段含义解释

#### `action_amplitude`

表示该时间窗内人脸关键点整体运动幅度，已经按人脸大小做了归一化。

可用于判断：

- 动作是否积极
- 是否存在偷懒
- 动作完成度是否偏低

#### `perclos`

表示该时间窗内眼睛闭合帧的比例。

可用于判断：

- 疲劳
- 困倦
- 走神

#### `blink_rate`

表示单位时间内的眨眼次数。

#### `blink_duration_mean`

表示平均每次眨眼持续多久。

疲劳时通常会出现：

- 闭眼更多
- 眨眼更慢
- 闭眼持续时间更长

#### `mar_mean`

表示嘴部张开程度平均值。

可辅助判断：

- 嘴巴松弛
- 打哈欠

#### `yawn_count`

表示当前窗口中检测到的打哈欠次数。

#### `head_pose_var`

表示头姿的变化程度：

- 包括低头、偏头、歪头的波动

## 5. 输出示例

示例输出位于：

- [outputs/features.csv](/Users/jody/Documents/Projects/Xiaoling_Facerecognizer/outputs/features.csv)

表头示例：

```csv
video_id,person_id,window_index,t_start_sec,t_end_sec,t_center_sec,valid_frame_ratio,action_amplitude,perclos,blink_rate,blink_duration_mean,au45_mean,mar_mean,yawn_count,head_pose_var,pose_rx_mean,confidence_mean
```

示例数据：

```csv
demo_video,p001,0,0.000000,3.000000,1.500000,1.000000,0.012500,0.000000,0.000000,,0.250000,0.699726,0,0.000044,0.003333,0.976667
```

## 6. 配置文件说明

默认配置文件：

- [config/default.toml](/Users/jody/Documents/Projects/Xiaoling_Facerecognizer/config/default.toml)

当前配置项包括：

### `pipeline`

- `window_size_sec`：时间窗大小
- `window_step_sec`：时间窗步长
- `min_valid_frame_ratio`：最小有效帧比例

### `thresholds`

- `ear_threshold`：眼睛闭合阈值
- `au45_threshold`：AU45 辅助阈值
- `mar_yawn_threshold`：嘴巴张开阈值
- `min_blink_duration_sec`：最小眨眼时长
- `max_blink_duration_sec`：最大眨眼时长
- `min_yawn_duration_sec`：最小打哈欠持续时间

## 7. 当前实现中的判断逻辑

### 7.1 眨眼判定

当前版本通过 `EAR` 判断眨眼：

- 当 `EAR < ear_threshold` 时视为闭眼
- 连续闭眼达到一定时长并恢复后，计为一次眨眼

### 7.2 打哈欠判定

当前版本通过以下条件组合判断打哈欠：

- `MAR >= mar_yawn_threshold`
- 并且持续时间大于 `min_yawn_duration_sec`
- 同时参考 `AU25_r` 和 `AU26_r`

### 7.3 动作幅度计算

当前版本基于 68 个面部关键点计算：

- 相邻帧关键点位移
- 再除以人脸宽度做归一化
- 在时间窗内求平均

## 8. 注意事项

### 8.1 当前已经支持视频直输，但依赖 OpenFace

当前可以直接输入原始视频，但前提是：

- 本机已经安装 OpenFace
- 你可以提供 `FaceLandmarkVidMulti` 可执行文件路径

### 8.2 多人同屏时的推荐流程

当前程序的视频模式内部逻辑是：

1. 调 OpenFace 多人脸程序
2. 根据 OpenFace 输出的 `face_id` 分人
3. 对每个人聚合生成特征

因此它能直接跑通，但不一定是多人复杂场景下最稳的版本。

如果你后续追求更高稳定性，建议升级为：

1. 先做人脸检测与外部跟踪
2. 为每个人生成单人人脸轨迹
3. 对每条轨迹分别运行 OpenFace
4. 再进入当前聚合模块

### 8.3 person_id 的稳定性

当前 `process-video` 模式下，`person_id` 来源于 OpenFace 输出的 `face_id`。

也就是说：

所以：

- `person_id` 是否稳定，取决于 OpenFace 多人脸跟踪是否稳定

## 9. 常见问题

### 9.1 如果没有 `timestamp` 字段怎么办？

当前代码会退回使用 `frame` 字段作为时间值。  
但这只是兜底逻辑，不建议依赖。

更推荐：

- 输入 CSV 中包含 OpenFace 生成的 `timestamp`

### 9.2 如果 OpenFace 某些帧失败怎么办？

失败帧不会直接删除，而是：

- 保留在时间线上
- 通过 `success` 和 `confidence` 参与质量控制

如果一个时间窗的有效帧比例太低：

- `valid_frame_ratio` 会变小
- 部分特征会留空

### 9.3 如果一个目录里有多个 CSV 会怎样？

程序会：

- 逐个读取
- 分别按 `person_id` 处理
- 最终合并到一个输出 CSV 里

### 9.4 如果直接输入视频，输出里的人物编号是怎么来的？

当前规则是：

- 读取 OpenFace 多人脸结果中的 `face_id`
- 映射成 `p001`、`p002`、`p003` 这样的 `person_id`

例如：

- `face_id = 0` -> `p001`
- `face_id = 1` -> `p002`

## 10. 建议的使用方式

如果你当前的目标是尽快得到可分析结果，建议这样使用：

1. 优先尝试直接用 `process-video` 输入原始视频
2. 检查输出中的 `person_id` 是否稳定
3. 检查 `action_amplitude`、`perclos`、`blink_rate`、`mar_mean` 是否合理
4. 如果多人场景下 `person_id` 不稳定，再切换到“先分轨、后聚合”的更强方案

如果你已经有单人 OpenFace CSV，则建议：

1. 按 `视频ID_人物ID.csv` 命名
2. 运行 `aggregate-openface`
4. 先人工检查 `action_amplitude`、`perclos`、`blink_rate`、`mar_mean` 是否合理
5. 再进入标注和训练阶段
