# VLSA: Vision-Language-Action Models with Plug-and-Play Safety Constraint Layer

## 基本信息

- 作者：Songqiao Hu∗ Tsinghua University hsq23@mails.tsinghua.edu.cn Zeyi Liu∗ Tsinghua University liuzy21@mails.tsinghua.edu.cn Shuang Liu TetraBOT & Tsinghua University liushuang@tetraelc.com Jun Cen DAMO Academy, Alibaba Group cenjun.cen@alibaba-inc.com Zihan Meng TetraBOT mengzihan@tetraelc.com Xiao He† Tsinghua University hexiao@tsinghua.edu.cn
- 年份：2025
- 期刊/会议：暂无
- 分类：具身智能

## 一句话总结

本文提出Vision-Language-Safe Action（VLSA）架构AEGIS，为现有Vision-Language-Action（VLA）模型添加即插即用的安全约束（SC）层，通过控制障碍函数（CBF）构建二次规划求解器实现理论级安全保障；团队构建SafeLIBERO安全关键基准用于评测，实验显示 AEGIS 相较基线避障率提升 59.16%、任务成功率提升 17.25%，无需重训即可兼容现有 VLA 模型，同时维持高效推理与任务执行能力。

## 研究内容

核心痛点
现有 VLA 模型无物理安全硬约束，传统 RL 安全方案需重训、仅为软约束无理论保障，经典运动规划会覆盖 VLA 语义意图；CBF 本身又存在感知 - 语义鸿沟，无法直接对接 VLA 的原始视觉输入。
核心研究目的
提出即插即用、无需重训的安全约束层，将 VLA 的语义理解与 CBF 的硬安全约束打通，在保留原 VLA 指令跟随能力的同时，为机器人操作提供理论级碰撞避免保障，并构建首个 VLA 安全专用评测基准 SafeLIBERO。

## 研究方法

在标准 VLA 输出后加即插即用安全约束层，先通过VLM+GroundingDINO+RGB-D 点云融合完成语义到物理的障碍感知，再将末端执行器与障碍拟合为最小体积包围椭球，基于旋转支撑超平面构造 CBF 并转化为凸 QP 问题，最小化调整原 VLA 动作以满足理论级安全约束。

## Q&A

问题 1：AEGIS 模型为 VLA 模型提供安全保障的核心技术原理是什么？答案：核心是基于控制障碍函数（CBF）搭建即插即用安全约束（SC）层，先通过视觉 - 语言模块识别定位高危障碍并生成精准 3D 点云，将机器人末端执行器与障碍建模为椭球，再通过 CBF-QP 求解器最小幅度调整 VLA 原始动作，严格满足安全约束，实现理论级前向不变性，从物理层面确保无碰撞。
问题 2：SafeLIBERO 基准的设计目的与核心构成是什么？答案：设计目的是解决原 LIBERO 数据集无碰撞风险、无法评估模型安全能力的缺陷；核心构成包含4 大任务套件、32 个操作场景、1600 个实验回合，按障碍干扰强度分为 Level I/II，覆盖空间推理、目标操作、物体操作、长程规划四类典型机器人任务。
问题 3：AEGIS 相比传统 VLA 安全增强方法的核心优势有哪些？答案：①即插即用无需重训，兼容所有现有 VLA 模型，大幅降低计算与部署成本；②硬安全约束 + 理论保障，通过 CBF 实现确定性碰撞避免，而非传统的软奖励惩罚；③性能双提升，避障率提升 59.16% 的同时任务成功率提升 17.25%；④超低推理时延，SC 层仅耗时 0.356ms，满足机器人实时控制要求。
