# CognitiveDrone: A VLA Model and Evaluation Benchmark for Real-Time Cognitive Task Solving and Reasoning in UAVs

## 基本信息

- 作者：Artem Lykov∗ , Valerii Serpiva∗ , Muhammad Haris Khan, Oleg Sautenkov, Artyom Myshlyaev, Grik Tadevosyan, Yasheerah Yaqoot, and Dzmitry Tsetserukou
- 年份：2025年3月提交
- 期刊/会议：IROS 2025（IEEE/RSJ International Conference on Intelligent Robots and Systems）审稿阶段
- 分类：无人机

## 一句话总结

本文提出了为无人机实时认知任务解决与推理设计的CognitiveDrone新型VLA（视觉 - 语言 - 动作）模型，以及其增强版CognitiveDrone-R1（整合VLM推理模块），同时构建了首个无人机认知任务开源评估基准CognitiveDroneBench；该 VLA 模型基于8062 条分属人类识别、符号理解、推理三大类的模拟飞行轨迹训练，在 CognitiveDroneBench 测试中，竞速导向的 RaceVLA 整体成功率为31.3%，基础 CognitiveDrone 达59.6%，CognitiveDrone-R1 提升至77.2%，研究填补了无人机认知领域标准化基准与数据集的空白，并开源了完整的模型、数据集及基准代码资源。

## 研究内容

核心痛点
评估体系空白：无人机 VLA 领域没有专属、开源、标准化的认知能力评测基准，现有方案仅覆盖竞速 / 基础导航，无法衡量推理、人类识别、符号理解等高级认知能力，领域内无统一公平的模型对比标尺。
模型能力缺陷：现有无人机 VLA 模型（如 RaceVLA）仅优化了飞行动态控制，核心缺失认知推理能力，面对需要逻辑判断、跨模态语义匹配的复杂任务，决策准确率近乎随机，无法落地认知类飞行任务。
核心研究目的
打造无人机认知任务专用 VLA 模型 CognitiveDrone，并通过增设 VLM 推理模块推出增强版 CognitiveDrone-R1，解决无人机 VLA “会飞不会想” 的核心问题。
构建首个无人机认知 VLA 开源评测基准 CognitiveDroneBench，填补领域标准化评估的空白，建立统一的认知能力评测体系。
开源全链路资源（数据集、代码、模型权重、仿真环境），验证 “高频控制 VLA + 低频推理 VLM” 双模块架构的性能增益，推动认知无人机领域的技术迭代。

## 研究方法

数据集构建：基于 Gazebo+ArduPilot 高保真仿真环境，采集 8062 条分属人类识别、符号理解、推理三大类的无人机飞行轨迹，构建含第一人称视觉、文本指令、4D 飞控数据的 RLDS 格式认知任务数据集。
模型设计与训练：以 OpenVLA-7B 为基座适配无人机控制，通过 LoRA 低秩适配微调得到基础 CognitiveDrone 模型，输出 10Hz 高频 4D 飞控指令；在此基础上新增 Qwen2.5-VL 推理模块，打造双模块架构的 CognitiveDrone-R1，先以 2Hz 完成任务指令消歧简化，再驱动高频飞控执行。
标准化评测搭建：自研开源 CognitiveDroneBench 基准，搭建带认知关卡的飞行赛道，以正确穿越目标门的成功率为核心量化指标，建立无人机认知能力的统一评测体系。
对照验证：以竞速导向的 RaceVLA 为基线，在统一基准下完成盲测对比，量化不同模型在各认知任务维度的性能差异，验证推理模块的实际增益。

## Q&A

问题 1（模型架构层面）：CognitiveDrone-R1 相比基础 CognitiveDrone，在架构和功能上做了哪些核心改进？
答案：在架构上，CognitiveDrone-R1 在基础版 7B 参数 OpenVLA 模型的基础上，新增了基于Qwen2.5VL的 7B 参数 VLM 推理模块，系统总内存需求从 10GB 增至 20GB；在功能上，基础版仅以 10Hz 高频生成 4D 控制指令，对复杂认知任务的指令解析能力较弱，而 R1 版的 VLM 推理模块以 2Hz 低频运行，可专门处理并简化复杂的文本 + 视觉任务指令，消除指令歧义，为 VLA 模型提供清晰的行动指引，提升模型在认知任务中的决策准确性。
问题 2（实验评估层面）：三款测试模型在 CognitiveDroneBench 上的性能表现呈现出怎样的核心差异，背后的原因是什么？
答案：核心差异为 RaceVLA 整体成功率仅 31.3%，基础 CognitiveDrone 提升至 59.6%，CognitiveDrone-R1 进一步达 77.2%，且 R1 版在人类识别、符号理解任务中提升幅度远高于推理任务；背后原因是 RaceVLA 为竞速导向模型，仅优化了无人机飞行动力学与基础导航能力，缺乏认知任务处理设计；基础 CognitiveDrone 针对无人机三大认知任务训练，适配了认知指令的处理与决策；CognitiveDrone-R1 新增的 VLM 推理模块专门解决复杂指令的解析问题，对人类识别、符号理解这类需精准匹配视觉与文本信息的任务提升更显著，而推理任务本身是基础版的优势项，因此提升幅度相对较小。
问题 3（研究价值层面）：CognitiveDrone 相关研究为无人机认知领域填补了哪些关键空白，带来了哪些研究价值？
答案：一是填补了标准化评估基准的空白，提出了首个专为无人机认知 VLA 系统设计的开源基准 CognitiveDroneBench，解决了现有框架仅能评估竞速 / 基础导航、无法客观对比认知无人机系统的问题；二是填补了专用数据集的空白，构建了含 8062 条轨迹、分三大认知类别的无人机 VLA 训练数据集，且按 RLDS 格式整理适配现有模型；三是填补了专用 VLA 模型的空白，设计了首个针对无人机复杂认知任务的 VLA 模型，验证了推理模块与 VLA 模型结合的有效性，为无人机认知系统的设计提供了可参考的架构范式；同时，研究开源了所有相关资源，为后续无人机认知领域的研究提供了完整的实验基础与技术支撑。

## 个人思考

他所用到的仿真环境（Gazebo+ArduPilot ）可以留意一下；如果有相关工作可以用他的标准化评估基准试一试
