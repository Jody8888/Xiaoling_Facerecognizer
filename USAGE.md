# 使用文档

## 1. 当前支持的能力

当前版本已经支持以下流程：

1. 你先对“每个人的人脸轨迹”分别运行 OpenFace
2. 得到“一个人对应一个 OpenFace CSV”
3. 使用本项目对这些 CSV 做二次处理
4. 输出最终特征 CSV

当前版本还 **不包含** 以下能力：

- 从原始多人视频自动检测所有人脸
- 自动为多人分配稳定 `person_id`
- 自动裁剪每个人的人脸轨迹
- 自动批量调用 OpenFace 处理原始视频

也就是说，**当前输入不是原始视频，而是 OpenFace 输出的单人 CSV 文件目录**。

## 2. 输入格式

### 2.1 输入方式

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

### 2.2 OpenFace CSV 必要字段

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

### 2.3 输入示例

示例文件位于：

- [examples/openface_csv/demo_video_p001.csv](/Users/jody/Documents/Projects/Xiaoling_Facerecognizer/examples/openface_csv/demo_video_p001.csv)

## 3. 如何运行

### 3.1 基本命令

在项目根目录执行：

```bash
python3 -m src.main aggregate-openface \
  --input-dir examples/openface_csv \
  --output-csv outputs/features.csv
```

含义：

- `--input-dir`：输入 CSV 目录
- `--output-csv`：最终输出 CSV 路径

### 3.2 指定配置文件

默认配置文件是：

- [config/default.toml](/Users/jody/Documents/Projects/Xiaoling_Facerecognizer/config/default.toml)

如果要显式指定配置文件：

```bash
python3 -m src.main aggregate-openface \
  --input-dir /path/to/openface_outputs \
  --output-csv /path/to/features.csv \
  --config config/default.toml
```

### 3.3 强制指定 video_id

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

### 8.1 当前不是端到端视频版本

当前不能直接输入原始多人视频就完成全部处理。  
你需要先准备好每个人的 OpenFace CSV。

### 8.2 多人同屏时的推荐流程

建议实际使用时按这个顺序：

1. 先做人脸检测与多人跟踪
2. 为每个人生成单人人脸轨迹
3. 对每条轨迹分别运行 OpenFace
4. 把这些单人 CSV 输入本工具

### 8.3 person_id 的稳定性

当前程序不会自己重新识别人物身份。  
它只会读取你给出的单人 CSV，并从文件名解析 `person_id`。

所以：

- `person_id` 是否稳定，取决于前面的多人脸跟踪是否稳定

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

## 10. 建议的使用方式

如果你当前的目标是尽快得到可分析结果，建议这样使用：

1. 准备每个人对应的 OpenFace CSV
2. 按 `视频ID_人物ID.csv` 命名
3. 运行本工具生成最终特征 CSV
4. 先人工检查 `action_amplitude`、`perclos`、`blink_rate`、`mar_mean` 是否合理
5. 再进入标注和训练阶段

