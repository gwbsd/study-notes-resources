# OpenVLA: An Open-Source Vision-Language-Action Model

## 基本信息

- 作者：Moo Jin Kim∗,1 Karl Pertsch∗,1,2 Siddharth Karamcheti∗,1,3 Ted Xiao4 Ashwin Balakrishna3 Suraj Nair3 Rafael Rafailov1 Ethan Foster1 Pannag Sanketi4 Quan Vuong5,† Thomas Kollar3 Benjamin Burchfiel3 Russ Tedrake3,6 Dorsa Sadigh1 Sergey Levine2 Percy Liang1 Chelsea Finn1
- 年份：2024
- 分类：具身智能

## 一句话总结

OpenVLA是斯坦福、伯克利等机构联合研发的7B 参数开源视觉 - 语言 - 动作（VLA）机器人模型，以Prismatic-7B为骨干（融合 Llama 2、DINOv2 与 SigLIP 双视觉编码器），基于970k 条 Open X-Embodiment 真实机器人演示数据训练，在 29 项机器人操控任务中以 7 倍更少参数超越闭源 RT-2-X 模型 16.5% 绝对成功率，支持LoRA 参数高效微调与4 比特量化推理，可快速适配新机器人场景，模型权重、训练代码与微调脚本全开源。

## 研究内容

核心痛点
闭源壁垒：当时性能最强的 VLA（RT-2-X 等）全链路闭源，无公开权重、架构与训练细节，社区无法复现、二次开发与迭代
落地门槛极高：现有 VLA 未探索高效适配方案，新场景 / 新机器人的微调依赖大算力集群，消费级硬件完全无法支撑
开源方案性能短板：已有的开源通用机器人策略（Octo 等）非端到端 VLA 架构，泛化性、语言对齐与 grounding 能力远弱于闭源大模型
核心研究目的
打造全开源、高性能 7B 端到端 VLA，以 7 倍更小的参数量实现对闭源 SOTA RT-2-X 的性能超越
探索并验证 VLA 的参数高效微调 + 低比特量化方案，实现消费级 GPU 上的快速适配与无损推理部署
开源完整的训练、微调、部署工具链，为机器人 VLA 领域提供可复用、标准化的开源基础底座

## 研究方法

架构选型：以 Prismatic-7B（Llama 2 7B + DINOv2+SigLIP 双视觉编码器）为骨干，采用端到端 VLM 微调范式，直接将视觉 - 语言模型适配为机器人动作生成器，无额外复杂模块拼接。
动作建模：将机器人连续动作分维度离散为 256 个 token，替换 Llama 词表低频 token，以仅针对动作 token 的 next-token 预测交叉熵损失完成训练。
大规模预训练：从 Open X-Embodiment 数据集清洗筛选出970k 条多机器人、多任务真实轨迹，平衡数据多样性权重，全参数（含视觉编码器）27 轮微调，锁定 224×224 分辨率、2e-5 固定学习率的最优训练配置。
高效适配方案验证：系统消融分层微调、LoRA 等参数高效微调策略，验证 **LoRA (r=32)** 仅训练 1.4% 参数即可匹配全量微调性能；测试 int8/int4 量化推理，明确 4bit 量化可实现显存减半且性能无损。
全维度闭环验证：搭建零样本跨机器人泛化、小样本新场景适配、核心模块消融三大验证体系，对标闭源 SOTA（RT-2-X）、开源通用策略（Octo）、从头训练 SOTA（Diffusion Policy），覆盖真实与仿真多场景。

## Q&A

问题 1：OpenVLA 的核心架构与训练数据设计亮点是什么？
答案：架构上采用DINOv2+SigLIP 融合视觉编码器+Llama 2 7B的 Prismatic-7B 骨干，将机器人动作离散为 256 个 token 融入语言模型；训练数据选用970k 条清洗后的 Open X-Embodiment 真实机器人轨迹，覆盖多机器人 / 任务 / 场景，剔除无效全零动作，保障数据多样性与质量。
问题 2：OpenVLA 相比同类机器人 VLA 模型的核心性能优势体现在哪里？
答案：1. 参数量仅7B，29 项任务中超越 55B 闭源 RT-2-X 16.5% 绝对成功率；2. 小样本微调平均成功率68.2%，领先 Diffusion Policy 20.4%；3. 支持消费级 GPU 高效微调，LoRA 仅训 1.4% 参数即可匹配全量微调性能。
问题 3：OpenVLA 如何降低机器人落地的硬件与算力门槛？
答案：微调端采用LoRA 参数高效微调，仅训练 1.4% 参数，单 A100 即可快速完成微调；推理端采用4 比特量化，显存降至 7GB 且性能无损，RTX 4090 等消费级 GPU 可流畅运行，同时提供远程推理服务，机器人无需搭载高配 GPU。

## 个人思考

对端到端的理解加深了，如果语言理解和动作执行分开的话，梯度无法从动作执行端回传到语言理解端；用离散的动作token替换不常用的文本token，虽然概率比较小，但是不是还是会存在造成语言上识别不准的问题（当年 OpenVLA 不新增专属动作token，是因为 2024 年初词表扩容的工具链兼容性较差；现在 HuggingFace 等生态已完美支持词表扩容，仅需给新增 token 初始化 embedding，微调时学习即可，完全不破坏预训练权重。）
