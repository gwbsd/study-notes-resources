# Native-RUA: Learning to Use Robots Beyond Action Policies

## 基本情况

Zidong Wang、Bolun Wang 等，Riemann Dynamics、CUHK、SJTU、THU、NTU。arXiv 2612.28879v1，2026-12-17。
指令、多视角 RGB、机器人状态及历史反馈 → Qwen3.5-9B 生成 Python 子目标 → 受监控执行 → 新画面和执行结果。
官方代码见 [README](code/README.md)，列有 CPT 权重，三个基准分别对应不同权重，另有 CPT 和 SFT 数据。真机为定性演示。

## 导读地图

|站|主题|原文 paper.tex|代码（相对 code/）|
|---|---|---|---|
|①|首页及图 1，决策接口|18–92|README.md|
|②|图 2a，定位与执行|227–353|src/nativerua/robot/proxy.py|
|③|图 2b、式 3–4，数字损失和 RL|362–404、1564–1703|projects/sft/wasserstein_number_loss.py、projects/rl/rl_loss.py|
|④|图 2b、表 8，轨迹筛选与样本|354–361、1007–1069|projects/sft/chat_dataset.py|
|⑤|图 2a、式 1–2，观测与反馈|1417–1563|src/nativerua/robot/perception/spots.py|
|⑥|图 2 红蓝积木，多轮执行|233–353|src/nativerua/adapters/robotwin/proxy.py|

## ① 动机

![首页](figures/fig-00.png)

抓住充电器之后，插座移位。抓持状态与插座位置是两条独立信息。新画面用于重新定位插座，执行反馈用于判断是否仍然抓稳。

![图 1](figures/fig-01.png)

图 1 对比动作块、外部技能调用与生成程序。程序可以把测得的目标坐标保存为变量，用偏移表达接近路径，用条件判断决定能否继续。举例（示意），插座横坐标从 30 cm 移到 33 cm，正上方 5 cm 的接近点也平移 3 cm。

空间上，模型辨认像素并规划相对动作，标定几何计算三维位置。时间上，底层控制器持续执行，子目标完成或异常时再询问模型。局限见第 6 节，依赖标定，快速动态任务受生成延迟限制。

## 问答

## ② 架构

![图 2](figures/fig-02.png)

图 2a 的四栏展示同一个 VLM 与运行环境如何交互。图 2b 是训练过程。模型没有单独生成连续动作的 Action Expert。每次调用生成一段 Python 或结束任务，典型任务 2–10 轮（§3.1）。

- 视觉编码器 ViT（415.9M 参数，冻结）将图像分成 16×16 像素块，空间合并层将相邻 2×2 块合成一个视觉 token。RoboDojo 每张 640×480 图有 300 个视觉 token。合并层和 32 层语言主干更新（表 9、10）。
- 图中头部视角红块像素为 (404,262)。配对腕部像素后，to_world 用标定几何求机器人基座坐标系中的 p。模型生成抓取偏移与抬升偏移，运行时计算目标点并执行。
- close 后检查 holding，确认后才抬升。意外卡住或滑落会中止余下代码。新图像、执行结果和机器人状态进入下一轮，沙箱变量跨轮保留，发生移动的物体需重测。
- 代码入口见 code/src/nativerua/robot/proxy.py 第 43、222 行及 adapters/robotwin/proxy.py 第 19、44 行。通用接口也支持深度，图中使用 pair 双视角定位，RoboTwin 评测配置关闭深度。

## ③ 训练与损失

表 9 和附录 E、F。三个阶段均冻结视觉编码器，更新空间合并层和语言主干。以 LIBERO 为例：

1. CPT 用跨基准机器人代码和 12.7 万条带推理的视觉问答训练 1 epoch。表 6 去掉 CPT 后均值仍为 75.2%，不能据此断言 CPT 提高均值。
2. SFT 使用 6,410 条轨迹、29,189 个监督回合，global batch 48，表 9 记为 3 → 2 epochs。式 3 简写为 L = CE代码 + 0.60 CE推理 + 0.25 W₁，限定有效监督位置。最终成功轨迹中，抓空轮保留上下文且屏蔽监督，学习下一轮纠错。语法错误轮提前删除。
   - 目标 5，给 5 概率 0.6，剩余 0.4 给 4 或 9，交叉熵相同，按论文单位数字误差分别为 0.4、1.6。
   - [官方数字损失](code/projects/sft/wasserstein_number_loss.py#L175) 还按数位加权并惩罚可识别的符号翻转，超出论文式 3。表 6 去掉数字损失后 75.2% → 72.9%。
3. 同一初态采样 8 次，过滤全成或全败组。优势 A = 成败奖励 − 组平均奖励。失败轨迹首轮等免罚，限制负向更新。式 4 最大化裁剪后的策略收益，扣除 KL 和 SFT 损失。筛选成功、简短、无执行异常的新轨迹并入监督池再训练。LIBERO 共 14 轮，每轮约 90 步，batch 48。
   
![图 8](figures/fig-08.png)

左图多轮 74.6% → 84.4%。右图独立受控实验三基准均值依次为无保护 55.4%、SFT 75.2%、带保护 83.9%。两组设置应分别解读。

## ④ 数据构造与真实样本

[官方数据集](https://huggingface.co/datasets/Good-Fellow/NativeRUA-Dataset) 的 LIBERO 子目录中，分别抽取 demo2code.tar 的 with_reasoning/all.jsonl 与 libero_vgrid_dr_sft_v2_rebuilt.tar 的 all.jsonl 前 7 行，每份对应一个完整 episode。仅提取后者两张关键图，其余图片引用需要原包。

- [Visual Grid](examples/visual-grid.jsonl) 把两罐放进篮子。7 轮起始仿真步分别是 0、0、25、173、228、267、393。第 2 轮外部相机点 (74,146)，第 3 轮腕部点 (129,134)。先用 0.055 m 平面估计接近点，再尝试双视角定位。每行由 prompt、tools 和 completion 等构成，监督当前轮。
- [Demo2Code](examples/demo2code.jsonl) 打开炉子并放上摩卡壶。公开文件中有固定坐标。代码 projects/d2c/demo2code/libero 下 baseline.py 回放动作、compile.py 按夹爪分段并递归保留关键位姿、replay.py 重放验证、quality.py 根据观测要求重切。[数据说明](examples/demo2code-README.md) 写明推理由 DeepSeek 补写并独立审核。[索引](examples/episode-index.jsonl) 共 2,000 条、11,440 轮。
- 论文表 9 的 6,410 条、29,189 轮与 [Visual Grid 统计](examples/dataset_stats.json) 训练和验证合计相同。训练 5,849 条、26,623 轮，验证 561 条、2,566 轮。不能由此推定所有文件均用于同一阶段。

![外部相机](examples/images/99db0e5f4743318dd922.jpg)
![腕部相机](examples/images/cd7c2e0930ccbe62a11b.jpg)

## ⑤ 输入输出信息流

以 [Visual Grid 真实记录](examples/visual-grid.jsonl) 第 3 行为例，8 条 prompt 消息中有 4 张图（起始双视角、外部网格、腕部网格），2 次历史 Python 调用及回执。状态作为文字，tools 为 python 和 finish。按表 9、10，一张 256×256 RGB → 16×16 个 patch → 8×8 个视觉 token。四图共 256 个视觉 token，进入隐藏宽度 4096 的语言主干，另有文本及特殊标记。

训练时前缀标签为 -100，监督本轮回答。在线推理时自回归生成工具调用，core/agent/loop.py:202 调度，core/runtime/worker.py:268 在持久命名空间中执行。记录中第 3 轮从 25 步到 173 步，下一轮看到 HOLD= True 及新图。仅凭此结果无法判断重抓分支是否执行。

七轮 prompt 的图片数 2、3、4、6、8、6、8，历史代码调用数 0 至 6，历史推理字段均为空。第 6 轮删除了部分旧图，保留起始双视角。附录 C 区分模型上下文、Python 变量和按状态版本归档的证据。以上图片数来自公开 SFT 样本，非实测服务端缓存。

## ⑥ 七轮样本的信息流走读

样本是 LIBERO 任务，把两只罐子放进篮子。轨迹记录了七个模型调用。每个 Python cell 在同一个持久 sandbox 运行，状态图像和执行回执进入后续 prompt。

|轮|步数（进入 → 返回）|动作|
|---|---:|---|
|1|0 → 0|定义 safe_goto、tri_xy_z，查看外部相机|
|2|0 → 25|标出汤罐 (74,146)，移近并看腕部|
|3|25 → 173|双视角定位，抓汤罐，检查 holding，移向篮子|
|4|173 → 228|测篮子位置，放汤罐|
|5|228 → 267|标出番茄酱 (150,146)，移近并观察|
|6|267 → 393|抓罐、检查 holding，移向篮子|
|7|393 → 未记录|放罐并请求 all 视图|

轮 3 设 rim_off=(0,0)、use_yaw=73，并定义/更新 gx,gy,gz。成功抓住后测篮子粗略坐标、移到上方。轮 4 用篮子在外部视角 (233,155)、腕部 (158,145) 再测，目标偏移 (-0.028,-0.025) m，下降后松夹爪并抬起。模型调用间 Python namespace 可保留变量。轮 6 使用 use_yaw=65 覆写角度，重算汤罐位置，流程类似。

真实记录从轮 7 的输出开始，因此最后一次放置后的仿真状态、奖励与成功标志未包含。不能把该片段当成已验证成功的完整 episode，也无法断定轮 3/6 的条件式重抓是否触发；样本只显示最终 HOLD=True。轮间步数差是仿真推进量，模型推理期间环境暂停，不能直接据此算墙钟耗时。

关联代码：src/nativerua/core/agent/loop.py 调度工具调用，core/runtime/worker.py 在持久 self.ns 执行 Python，机器人 adapter 执行具体动作。

## ⑦ 实验、真机与局限

- RoboDojo（42 双臂任务）：51.3% SR / 59.8 Score，全五维；去掉 Open 为 52.9% / 61.7。论文比较的是后训练模型与 6,300 个 episode，不能和零样本 agent 条目混作同一协议。
- RoboTwin 2.0（50 双臂任务，clean-only 训练）：70.8% clean，55.6% zero-shot randomized，63.2% 平均。纯 RGB、无深度、无外部分割和抓取器。部分 RGB-D 外部工具框架在随机场景更高。
- LIBERO 系列：标准 LIBERO 95.8%，LIBERO-PRO 74.2%，LIBERO-Plus 83.3%，三者平均 84.4%。仅用标准 LIBERO 训练，PRO/Plus 评测零样本。
- 推理：单张 RTX 5090 上 BF16 未缓存 4.96 s/调用、91.8 tok/s；缓存加 draft 1.43 s；FP8 0.88 s；混合 FP4/FP8 0.75 s、1,009.7 tok/s。加速后的成功率是 1,200 个 held-out episode 的服务变体测量，不等同于主表成功率。
- 真机：Tianji Marvin M6，14 DoF，三路 RGB，关闭硬件深度和外部分割。四类定性演示是画猫、按颜色遮盖/揭开积木、给笔盖帽、与人下井字棋。论文没有给大规模真机成功率。
- 消融：第 5、6 章支持三点：多视角三维 grounding、物体相对轨迹、事件边界执行/记忆。恢复样本中 mask 异常轮比全部监督更好，LIBERO Long +5.0，Plus-Noise +15.0。
- 局限：高速动态接球受自回归延迟限制；布料等形变物体不适合刚性关键点；密集视频任务受滑动窗口影响；在线 RL 仍主要在有自动 reset/evaluator 的仿真中完成；三个基准 Stage 2–3 仍分别训练，尚未成为跨机器人统一权重；运行依赖相机标定和可控的安全执行接口。
