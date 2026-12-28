# 精读笔记 · Fast-RUA: Post-Training a Real-Time Robot-Use Agent

## 基本情况

清华、港科大（广州）、北大、上海交大、RobotEra。arXiv 2612.06021，2026-12-03 首发，12-09 更新至 v3。

Qwen3.8-27B 根据指令、相机图像和执行历史生成 Python 工具调用。官方发布了训练与推理代码、模型权重、动作和 VQA 监督数据。code/ 为官方 main 源码快照，未运行。

## 导读地图

原文行号对应 paper.tex，代码相对 code/，H 代表 harness/src/rua_harness。

|站|问题|图表|行号|代码入口|
|---|---|---|---|---|
|① 动机|怎样缩短每轮决策时间|图 1|51–82|README.md|
|② 架构|模型和执行环境如何分工|图 2、3|112–133|H/robot/proxy.py、H/vision/rgbd.py|
|③ 训练|模仿短回复，再从成败学习|式 2、3|135–162|sft/batched_sft.py:70、rl/|
|④ 数据|示范拆成决策轮，与 VQA 混合|图 3|196–207|sft/data.py:93、sft/cotrain.py|
|⑤ 信息流|跨轮保留变量和反馈|图 2、式 1|118–133|examples/eval/eval_libero.sh、H/benches/robolab/daemon.py:50|
|⑥ 例子|把马克笔放进杯子|图 6E|283–287|H/real/franka/host.py:258|
|⑦ 实验|区分训练曲线、未见仿真和真机|图 4–6、表 1–2|209–297|README.md|

## ① 动机

![](figures/fig-01.png)

每轮都重新推导三维位置，生成数千个 token，会让多轮操作累积大量等待。引言引用 PEAR 的结果，测试时直接降低推理强度，LIBERO 成功率从 74.4% 降至 21.9%。

以把马克笔放进杯子为例，模型选目标和时机，find 定位候选区域，measure 估计空间位置与尺寸，控制器执行移动和抓取。用短示范教模型安排调用，再在仿真中按任务成败强化。第 4.2 节计时从提交观测到收到完整调用，不含动作执行。

RoboLab-120 上带工具的基础模型、SFT、SFT 加 RL 分别为 20.0%、42.1%、50.8%。真机另用增加了 RoboLab 仿真示范的版本，表 2 为 35/50。汉诺塔和白板写字仅作展示。

## 原文核对

图 3 的 9 − 2 = 7 和变量 seven 一致，§3.1 末段写成 6，按图解读。

## ② 架构

![](figures/fig-02.png)

图 2 横向是同一 Qwen3.8-27B 的多次调用。指令、工具说明、初始画面和历史反馈进入上下文，每轮输出一段可含多条调用的 Python，执行后追加文本、错误或请求的新视图。模型上下文保留调用历史，独立的 Python 会话保留变量，任务结束后重建。轮长可变，无固定动作块或决策 Hz。

![](figures/fig-03.png)

图 3 左侧 RoboDojo 示例在第 1 轮用 head 图像中的 (380,272) 测量数字 7，存为 seven，第 3 轮按已有估计重测。右侧真机用外部和腕部 RGB-D 相机。深度与标定用于把区域转换为基座坐标系的米制位置。真机 find 首个参数为相机，按文字查询可写 robot.find(text="marker")，也可直接 robot.measure("marker")。
 
|模块|来源和作用|训练情况|
|---|---|---|
|视觉与语言模型|Qwen3.8-27B，理解画面、生成代码|SFT 冻结 visual，其余模型参与训练，见 sft/train.py:318–325。RL 更新策略，视觉冻结情况待核|
|感知|SAM3 分割，几何工具估计位置和尺寸|独立工具，H/vision/rgbd.py:302|
|执行|Python 会话、Franka 控制接口|外部程序，H/real/franka/host.py:164–259|

## ③ 训练

![](figures/fig-03.png)

§3.2、§4.1。GPT-6 Astra 在 RoboDojo、LIBERO-PRO、RoboTwin 2.0 和 RoboCasa 中生成短回复，按仿真终局筛出 2,793 条成功示范，306 种任务设置，33,932 个决策样本。输入历史，监督当前轮空 thinking 块后的短说明和代码。VQA 用原始 Qwen 开启 thinking 的回答，维持通用能力。

式（2）L = 0.5 L机器人 + 0.5 L视觉问答。每项各自取目标 token 的平均负对数概率。例如两项为 0.6、1.2，合计 0.9。sft/train.py:46–65、325。默认 batch 64，2 epochs，学习率 1e-5，视觉冻结。

§3.3。同一初态采 8 条，只保留有成功和失败的组。式（3）Aᵢₜ = mᵢₜ (Rᵢ − 组均值)/(样本标准差 + 1e−6)。R 为整条轨迹的 0/1 结果，m 只选模型生成部分。2 成 6 败，均值 0.25，样本标准差约 0.463，成功 +1.62、失败 −0.54。同一条内各轮共享分数，无法单独定位失误。3rdparty/verl/src/verl/trainer/ppo/core_algos.py:312–331。src/fast_rua/configs/training.yaml 用组过滤、REINFORCE、score centering，学习率 1e-6。veRL actor 默认不冻结视觉，论文未确认实跑参数。

![](figures/fig-05.png)

图 5 的 30 次更新对应 LIBERO 训练曲线 88.76%，约 650 GPU 小时，未含 SFT。公开配置 rl/configs/libero_qwen27b.yaml 默认每次 128 组 × 8 条，替换无效组另算。1000 是脚本设置的总步数，与图示实验 30 次更新需分开读。

## ④ 数据

[官方 ModelScope 数据](https://www.modelscope.cn/datasets/haodong123/Fast-RUA-SFT-Action)中取前四条 [JSONL](sample/train.jsonl)，对应[原始索引](sample/train.index.jsonl)。RoboDojo 双臂叠积木 ep00001，四个引用的 JPEG 已按文件名校验 SHA-256。

![](sample/initial.jpg)

左至右为 head、left_wrist、right_wrist，原图各 640×480。任务卡包含初始抓取点、夹爪开度、操作建议与失败处理。深度不存为训练图片。

![](sample/points.png)

黄圈为按 t000 代码添加的原图像素标记。首轮直接调用 python，紫块 (449,295) 经 measure 得到中心 (0.244,−0.227,0.781) m，单视角 ±10 mm。t001 两次 dry_run，再移动右臂并请求拼图。t002 新增一张三视图拼图，复测后紫块高度坐标变成 0.783 m，双视角 ±2 mm。t003 有简短计划。

|决策|图数|总 token|监督 token|
|---|---|---|---|
|t000|3|11449|96|
|t001|3|12172|168|
|t002|4|13572|169|
|t003|4|14172|114|

sft/data.py:93–129 按消息顺序读 RGB，最后一轮 assistant 答案及结束符保留为标签，其余置 −100。第③站中短说明为可选项。公开训练集 33,932 轮，验证集 255 轮，38,783 张不同 RGB 图像。

## 问答

**第④站：学生只见过这类场景和数据，能泛化吗？**

§4.1 同任务换布局，SFT 在 RoboDojo General Pickup 未见布局上 36/40。§4.2 跨基准更能检验迁移，RoboLab-120 未用于这组模型的机器人后训练，带工具基座 20.0%，SFT 42.1%，再做 LIBERO RL 50.8%。可复用的是测量、按相对位置规划、根据反馈重试等行为，这是可能的机制，未证明模型学到了哪条规则。统一工具和提示有贡献。§4.4 真机版另加相似配置的 RoboLab 仿真数据，不能当成完全没见过该配置的证据。

## ⑤ 输入输出信息流

![](figures/fig-02.png)

依据 sample/config.json 与 sample/processor_config.json 推算，三张 640×480 RGB 图 → 每张 30×40 个 16×16 patch → 每 2×2 合并 → 3×300 个视觉位置，每个 5120 维。首轮 SFT 索引为 11449 个位置，含 96 个监督 token。在线生成时没有预填专家答案。

![](sample/initial.jpg)
![](sample/after.jpg)

叠积木首轮测量无运动，第二轮两次 dry_run 后右臂用 8 步到 (0.350,-0.180,0.950) m，返回一张三视图拼图。第三轮复用 purple 变量，更新估计。代码入口为 harness/src/rua_harness/runtime/episode.py:329–360。conversation.py:69–124 管理消息和图像预算，serving/serve_vllm.sh:57 开启前缀缓存。缓存可复用未变前缀的计算，Python 会话维持对象，工具输出向模型传递信息。

## ⑥ 例子走一遍 · RoboDojo ep00001

[11 轮原始示范代码、反馈和 12 张图](sample/轨迹.md) · [样本](sample/episode.jsonl) · [索引](sample/episode.index.jsonl)。这是教师示范，未运行学生。图为按时间顺序截取的六个观察画面。

![](sample/stack.jpg)

t000–002 右臂移开，复测与可达性检查。t003 选紫色为底座，木块悬停复测。t004 抓木，夹持宽约 35 mm 落在 (25,45) mm 内，才抬升。t005 以实测抓取点离桌面 21.8 mm 计算释放高度 800.3 + 21.8 + 4 = 826.1 mm。t006–007 复测白块，投影检查堆顶。t008–009 抓白块，将堆顶估为 800.3 + 33.5 = 833.8 mm，释放时实际 z=861 mm。第 104 个仿真步后看到三层塔。t010 调用 home()，未提供其返回值，episode_success=true。

工具参数见 code/harness/src/rua_harness/robot/proxy.py:41–77。模型跨轮写程序、Python 在轮内按反馈分支、控制器分步执行，三个层次的更新频率不同。
