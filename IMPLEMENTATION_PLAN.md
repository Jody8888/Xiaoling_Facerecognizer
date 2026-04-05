# Xiaoling Facerecognizer 实现方案

## 目标

输入一段视频，检测并跟踪其中每一张人脸，为每个人提取一组小规模的疲劳 / 动作认真程度相关特征，并最终输出一个 CSV 文件。

CSV 需要包含：

- 相对时间戳
- 人员标识
- 动作幅度
- 基于 OpenFace 输出得到的疲劳相关特征

本方案只负责“特征提取与导出”，不负责最终分类。

## 输出 CSV 结构

输出粒度建议为：

- 每个人
- 每个时间窗
- 一行记录

推荐输出文件：

- `outputs/features.csv`

字段定义如下：

- `video_id`：视频文件名或视频唯一标识
- `person_id`：该视频内部稳定的人脸跟踪编号
- `window_index`：时间窗序号
- `t_start_sec`：时间窗起始相对时间（秒）
- `t_end_sec`：时间窗结束相对时间（秒）
- `t_center_sec`：时间窗中心相对时间（秒）
- `valid_frame_ratio`：当前时间窗内有效 OpenFace 帧占比
- `action_amplitude`：该时间窗内整体动作幅度
- `perclos`：闭眼比例
- `blink_rate`：眨眼频率
- `blink_duration_mean`：平均眨眼持续时间（秒）
- `au45_mean`：`AU45_r` 平均值
- `mar_mean`：嘴部张开程度平均值
- `yawn_count`：打哈欠次数
- `head_pose_var`：头姿波动量
- `pose_rx_mean`：平均低头程度
- `confidence_mean`：OpenFace 平均置信度

如果只需要最小版本，可以先保留以下字段：

- `video_id`
- `person_id`
- `t_center_sec`
- `action_amplitude`
- `perclos`
- `blink_rate`
- `blink_duration_mean`
- `au45_mean`
- `mar_mean`
- `yawn_count`
- `head_pose_var`

## 核心特征定义

### 1. 动作幅度 `action_amplitude`

这是最重要的“做体操是否认真 / 是否偷懒”特征。

定义方式：

- 使用 2D 面部关键点，或者从中选取一组稳定关键点
- 计算相邻帧之间关键点位移
- 再按人脸大小做归一化
- 最后在时间窗内取平均

公式：

`action_amplitude = mean_t( mean_i( ||p_i(t) - p_i(t-1)|| / face_size(t) ) )`

其中：

- `p_i(t)` 表示第 `t` 帧第 `i` 个关键点的位置
- `face_size(t)` 可取双眼间距，或者人脸框宽度

含义：

- 高：动作积极，较可能是认真完成动作
- 低：动作弱，较可能存在偷懒

### 2. `PERCLOS`

定义：

- 一个时间窗内，眼睛处于闭合状态的有效帧比例

闭眼判断方式可以采用：

- `EAR < ear_threshold`
- 或 `AU45_r > au45_threshold`

建议第一版采用：

- `EAR` 作为主要闭眼判据
- `AU45_r` 作为辅助参考

### 3. 眨眼频率 `blink_rate`

定义：

- 时间窗内每秒发生的眨眼次数

眨眼事件定义：

- `EAR` 下降到阈值以下
- 持续至少 `min_blink_frames`
- 然后再次回到阈值以上

### 4. 平均眨眼持续时间 `blink_duration_mean`

定义：

- 当前时间窗内所有眨眼事件的平均持续时长（秒）

### 5. `AU45` 平均值 `au45_mean`

定义：

- 当前时间窗内 OpenFace 输出 `AU45_r` 的平均值

含义：

- 值越高，通常说明闭眼 / 困倦倾向越明显

### 6. 嘴部张开均值 `mar_mean`

定义：

- 由嘴部关键点计算得到的嘴部张开程度平均值

含义：

- 值偏高时，可能对应打哈欠或嘴部松弛

### 7. 打哈欠次数 `yawn_count`

定义：

- 当 `MAR` 连续高于阈值达到一定持续时间时，记为一次打哈欠
- 可选地再结合 `AU25_r` 和 `AU26_r` 同时超过阈值作为确认条件

### 8. 头姿波动量 `head_pose_var`

定义：

- `var(pose_Rx) + var(pose_Ry) + var(pose_Rz)`

含义：

- 反映头部姿态变化和稳定性

## 推荐处理流程

### 阶段 1：视频解码

输入：

- 一段视频

输出：

- 带时间戳的逐帧图像

要求：

- 尽量保留原始帧率
- 记录每帧对应的精确相对时间

### 阶段 2：多人脸检测与跟踪

目标：

- 为每张人脸分配一个稳定的 `person_id`

重要说明：

- 不要直接依赖 OpenFace 自带的 `face_id` 作为多人场景下的稳定身份标识

推荐方式：

- 先用外部人脸检测器 + 多目标跟踪器
- 把每个人的人脸轨迹切分出来
- 再对每条单人轨迹分别运行 OpenFace

建议工具：

- 检测器：RetinaFace、YOLO-face、SCRFD、MediaPipe Face Detector
- 跟踪器：ByteTrack、DeepSORT、OC-SORT

最低实现版本：

- 每隔 N 帧做人脸检测
- 中间帧使用 IoU 关联跟踪

更稳的工程实现：

- 检测器 + ByteTrack

本阶段输出：

- `person_id`
- 人脸框
- 帧时间戳

### 阶段 3：按人裁剪人脸轨迹

对每个 `person_id`：

- 生成临时的单人裁剪视频或图像序列
- 保留裁剪帧与原视频时间戳的映射关系

裁剪规则建议：

- 人脸框向外扩展 20% 到 30%
- 裁剪后统一缩放到固定尺寸，例如 `256x256` 或 `320x320`
- 保证头部、眼部、嘴部区域完整保留

### 阶段 4：对每个人单独运行 OpenFace

推荐方式：

- 不直接对原始多人视频做最终特征提取
- 而是对每个人的单人轨迹分别调用 OpenFace

推荐使用：

- `FeatureExtraction`

需要的输出包括：

- 面部关键点
- 眼部关键点
- 头姿
- `AU45`、`AU25`、`AU26`
- `confidence` 和 `success`

不建议把以下方式作为主生产流程：

- `FaceLandmarkVidMulti`

原因：

- 多人场景下 AU 稳定性较弱
- 跨帧身份一致性不够稳

### 阶段 5：派生特征计算

从 OpenFace 原始 CSV 中继续计算：

- `EAR`
- `MAR`
- 眨眼事件
- 打哈欠事件
- 归一化后的面部运动幅度

建议先生成一个帧级中间表，字段包括：

- `timestamp_sec`
- `person_id`
- `success`
- `confidence`
- `EAR`
- `MAR`
- `AU45_r`
- `AU25_r`
- `AU26_r`
- `pose_Rx`
- `pose_Ry`
- `pose_Rz`
- `frame_motion_norm`

### 阶段 6：时间窗聚合

将帧级信号聚合为固定时间窗特征。

推荐默认设置：

- 时间窗大小：`3.0 秒`
- 窗口步长：`1.0 秒`

这样可以兼顾：

- 疲劳行为的时间上下文
- 输出时间戳的精细度

### 阶段 7：CSV 导出

最终导出：

- 每个人
- 每个时间窗
- 一行结果

建议排序方式：

- 按 `video_id`、`person_id`、`t_start_sec` 排序

## 推荐项目结构

```text
Xiaoling_Facerecognizer/
  README.md
  IMPLEMENTATION_PLAN.md
  config/
    default.yaml
  src/
    main.py
    pipeline.py
    video_reader.py
    tracker.py
    face_cropper.py
    openface_runner.py
    feature_engineering.py
    window_aggregator.py
    csv_writer.py
    schemas.py
  outputs/
  tmp/
```

## 各模块职责

### `video_reader.py`

- 读取视频帧
- 输出每帧相对时间

### `tracker.py`

- 检测人脸
- 分配稳定 `person_id`
- 输出逐帧人脸框

### `face_cropper.py`

- 生成单人人脸裁剪序列或裁剪视频
- 维护时间戳映射关系

### `openface_runner.py`

- 调用 OpenFace
- 收集原始 OpenFace CSV

### `feature_engineering.py`

- 计算 `EAR`、`MAR`
- 识别眨眼和打哈欠事件
- 计算归一化动作幅度

### `window_aggregator.py`

- 将帧级特征聚合成时间窗级特征

### `csv_writer.py`

- 写出最终 CSV

## 实现细节

### 相对时间戳

统一使用原视频时间作为唯一时间参考。

每个时间窗输出：

- `t_start_sec`
- `t_end_sec`
- `t_center_sec`

这样更方便后续标注和训练。

### 人员编号 `person_id`

`person_id` 只要求在同一段视频内稳定，不要求跨视频一致。

推荐格式：

- `p001`
- `p002`
- `p003`

### 缺失帧处理

如果某一帧 OpenFace 失败：

- 该帧仍保留在时间线上
- 标记为无效帧
- 聚合统计时不纳入均值计算

如果某个时间窗有效帧太少：

- 仍然输出该行
- 输出 `valid_frame_ratio`
- 必要时对不可靠特征置空

建议阈值：

- 当 `valid_frame_ratio < 0.6` 时，标记为低质量窗口

### 动作幅度归一化

为了避免人脸远近不同带来的偏差：

- 关键点位移必须除以人脸大小

可选归一化量：

- 双眼间距
- 人脸框宽度

这一步对于多人同屏非常重要。

## 默认阈值建议

以下参数建议做成配置项，后续根据你的数据调优：

- `ear_threshold = 0.20`
- `au45_threshold = 1.0`
- `mar_yawn_threshold = 0.60`
- `min_blink_duration_sec = 0.10`
- `max_blink_duration_sec = 0.80`
- `min_yawn_duration_sec = 0.80`
- `window_size_sec = 3.0`
- `window_step_sec = 1.0`

## 性能与稳定性策略

对于一段视频中存在 11 张人脸的情况，更稳妥的处理方式是：

1. 在原始视频上先做人脸检测与跟踪
2. 按 `person_id` 切分出单人人脸轨迹
3. 对每条轨迹分别运行 OpenFace
4. 汇总并输出最终特征 CSV

这种方式虽然比直接单次跑完整多人视频更慢，但稳定性和可控性更好。

可选优化手段：

- 跟踪阶段先缩小原视频尺寸
- OpenFace 只运行在人脸裁剪视频上
- 多条人脸轨迹并行处理

## 第一阶段交付建议

第一版建议先实现以下能力：

- 输入：一段视频
- 输出：一个 CSV
- 支持多人脸
- 至少输出以下字段：
  - `video_id`
  - `person_id`
  - `t_center_sec`
  - `action_amplitude`
  - `perclos`
  - `blink_rate`
  - `blink_duration_mean`
  - `au45_mean`
  - `mar_mean`
  - `yawn_count`
  - `head_pose_var`

这已经足够支撑你后续做标签标注和训练。

## 实际落地建议

如果你希望工程风险最低，建议严格按以下顺序推进：

1. 先搭建稳定的多人脸跟踪模块
2. 先人工检查 `person_id` 是否稳定
3. 再对每条单人轨迹运行 OpenFace
4. 先生成帧级中间特征表
5. 最后再聚合为时间窗级 CSV

在以下内容没有确认之前，不建议急着开始训练分类器：

- 人脸轨迹是否稳定
- OpenFace 成功率是否足够
- `EAR`、`MAR`、`action_amplitude` 曲线是否符合预期

