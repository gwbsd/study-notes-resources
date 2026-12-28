# FailSafe: Reasoning and Recovery from Failures in Vision-Language-Action Models

## 基本信息

- 作者：Zijun Lin1,2 Jiafei Duan3,4 Haoquan Fang3,4 Dieter Fox3,4 Ranjay Krishna3,4 Cheston Tan2 Bihan Wen11Nanyang Technological University 2Centre for Frontier AI Research, A*STAR 3Allen Institute for AI 4University of Washington
- 年份：2025
- 期刊/会议：暂无
- 分类：具身智能

## 一句话总结

FailSafe是针对视觉 - 语言 - 动作（VLA）机器人模型执行易故障、现有方案无法自主恢复的问题提出的自动化故障生成与恢复 pipeline，可在任意支持运动规划的模拟器中规模化生成多样化故障场景 + 7-DoF 可直接执行恢复动作数据；基于LLaVa-OV-7B微调得到FailSafe-VLM，能精准检测故障并输出恢复动作，为π₀-FAST、OpenVLA、OpenVLA-OFT三类 SOTA VLA 模型带来最高 **22.6%** 的平均任务成功率提升，且具备跨空间配置、相机视角、物体类别、机器人本体的强泛化能力。

## 研究内容

核心痛点
VLA 模型仅训练干净真值轨迹，真实执行必出故障但完全无自主恢复能力
现有故障方案仅输出文本解释，无机器人可直接执行的量化恢复动作
缺乏跨模拟器 / 任务的规模化故障 - 恢复数据生成框架
核心研究目的
提出FailSafe：首个能自动生成故障场景 + 7-DoF 可执行恢复动作的一体化规模化 pipeline
微调得到FailSafe-VLM，作为 VLA 的实时外部故障助手
解决 VLA 故障恢复难题，同时实现跨空间 / 视角 / 物体 / 机器人本体的强泛化

## 研究方法

故障注入：在模拟器真值轨迹任意步骤，随机注入平移 / 旋转 / 无操作三类基础故障，生成失效轨迹。
动作生成：匹配故障位姿与正确位姿，计算7-DoF 差值，限窗口防碰撞，生成多候选恢复动作。
数据校验：重放轨迹验证恢复有效性，仅保留成功样本，构建131k 故障 - 动作对 + 56k 真值的 FailSafe 数据集。
模型微调：全参数微调LLaVa-OV-7B，联合 RoboPoint VQA 增强泛化，得到 FailSafe-VLM。
协同部署：FailSafe-VLM每 10 步接管 VLA，检测故障并执行恢复，交还 VLA 继续任务。
泛化测试：验证跨空间配置、相机视角、新物体、新机器人本体的故障恢复能力。

## Q&A

问题 1：FailSafe 系统相比传统机器人故障处理方案的核心创新是什么？答案：核心创新是首次实现规模化自动生成「故障推理文本 + 7-DoF 可直接执行恢复动作」的一体化 pipeline，区别于仅生成文本故障说明的传统方案，恢复动作可直接控制机器人执行修复；且系统可无缝适配任意支持运动规划的模拟器与操作任务，具备极强的可扩展性。
问题 2：FailSafe-VLM 在故障推理任务中，量化性能领先主流 VLM 的具体表现是什么？答案：在 ManiSkill 测试集上，FailSafe-VLM 的故障二分类检测成功率达 0.9094、故障类型精准率 0.8368、恢复动作余弦相似度 0.6522，三项指标均远超 Qwen2.5-VL、Gemini-2.5-flash、GPT-4o，其中故障类型精准率是 GPT-4o 的 4 倍以上。
问题 3：FailSafe 如何与 VLA 模型协同工作，其泛化能力通过哪些实验验证？答案：协同方式：FailSafe-VLM 每 10 步接管机械臂检测故障，输出恢复动作修正轨迹后交还 VLA 模型控制，为三类 SOTA VLA 模型带来最高 **22.6%** 的平均任务成功率提升。泛化验证：①跨新物体（球体、充电器）平均提升 17.4%；②跨新机器人本体（xArm 6）叠方块任务成功率提升 20%，验证了跨场景、跨硬件的强泛化性。

## 个人思考

这个真实轨迹与故障轨迹对比，计算；故障检测恢复模块和传统的VLA模块协同工作很有启发

## 备注

项目链接：github.com/Jimntu/FailSafe_code
