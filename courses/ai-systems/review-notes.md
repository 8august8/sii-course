# 人工智能系统：逐讲复习要点

> 依据 2026 年秋季学期课堂录像转写稿提炼，按讲次汇总主题与核心要点。
> 要点是课堂内容的压缩整理，不是官方考纲；自动转写可能存在识别误差，完整内容请对照课件与课堂回放。

## 第 1 讲 · 课程导学、评分规则与深度学习基础概览（09-17）

- 课程导学：成绩构成（考勤/小作业/期末，如 10+40+50）、课程定位——AI 系统是模型、数据与算力之间的桥梁，只有懂底层（CUDA、GPU、RDMA、NVLink）才能 debug 和做性能优化。
- 深度学习基础回顾：ML 框架（PyTorch/TF/JAX）与算子库（cuDNN、FlashAttention 等）、计算图与自动求导、CPU/GPU 异构；扩展效率（加一倍卡通常只能得到 70–80% 吞吐）。
- 序列模型演进：CNN → RNN（必须逐步循环、训练难并行）→ Transformer 的自注意力 QKV、Softmax、多头；自回归解码导致推理逐 token 生成。
- Transformer 推理基础：prefill 与 decode 两阶段、KV Cache；位置编码与时间信息；注意力变体一瞥（MHA→MQA→GQA→MLA→DSA 稀疏注意力）以及量化 — 这些会在后续课展开。
- 课程主线剧透：算子 / GPU 编程 → 编译器与图优化 → Attention 与 KV Cache → FlashAttention / PagedAttention → 集合通信与分布式训练 → 推理系统（continuous batching、PD 分离）。

## 第 2 讲 · 自动求导、反向模式与计算图梯度（09-24）

- 求导的三条路线：数值微分（有限差分，精度与截断误差问题）、符号微分（表达式膨胀、复杂度爆炸）、自动微分（对计算图应用链式法则，数值精确且高效）。
- 计算图：把前向表达式转成 DAG（节点=运算、边=数据依赖），正向求值并保存中间变量，反向按拓扑逆序用链式法则累计梯度。
- 前向模式 vs 反向模式：前向模式一次算一个输入方向的导数（JVP），反向模式一次算所有输入的梯度（VJP），代价约等于一次前向（乘常数）；深度学习用反向模式（反向传播）。
- 工程实现：统一执行图 / 动态图（PyTorch autograd 正向建图、反向遍历）、x\*x 与 x² 的区别、内存管理与张量生命周期、原地操作的风险。
- 内存优化：反向需要的中间激活的保存与重计算（gradient checkpointing）、显存分配器与内存复用是训练框架的核心工程问题。

## 第 3 讲 · 硬件加速、存储层级与矩阵乘法优化（10-08）

- AI 系统的三层：算子库 / 图与编译器 / memory manager（内存分配、复用与生命周期管理）——这是优化训练推理性能的三条主线。
- 深度学习的计算特点：张量/高维矩阵为主、天然并行、强局部性；CPU 上的多核并行、SIMD 向量化、OpenMP 多线程与 Python 的开销。
- 存储层级与缓存：寄存器、L1/L2/L3 Cache、DRAM；数据布局（row-major/col-major）与访存局部性直接决定实际性能。
- 矩阵乘法优化：循环顺序（loop order）、分块（tiling/blocking）提升缓存命中、向量化与寄存器分块；CPU 上也可做出接近峰值性能的 GEMM。
- 工程实践：先热身（排除 JIT/首次编译开销）再测速；用 roofline 视角判断是计算受限还是访存受限；Strassen 等算法在 AI 场景的适用性。

## 第 4 讲 · GPU 架构与 CUDA 编程基础（10-15）

- GPU 架构：SM（流多处理器）、warp（32 线程 SIMT）、线程层次（grid/block/thread）、寄存器、shared memory、L1/L2 Cache、HBM 显存；显存容量（如 H200 141G、H100 80G、4090 24G/48G 魔改）。
- GPU 编程模型（CUDA / Triton）：kernel 在主机端启动、线程并行执行；host↔device 内存拷贝（H2D/D2H）与显存隔离；同步（device synchronize）与异步执行、流（stream）。
- 性能关键：全局内存合并访存（coalescing）、shared memory 分块复用、寄存器压力与占用率（occupancy）；计算受限 vs 带宽受限。
- Tensor Core 与矩阵乘法：用 Tensor Core（mma 指令）的吞吐远高于普通 CUDA core；warp-level 的矩阵计算与数据排布。
- 编程实践与调试：最小可运行示例、错误检查、同步开销、调试模式（强制同步）；为后续算子作业（CSA、FlashAttention）打基础。

## 第 5 讲 · GPU 访存 / Warp 优化与 CSA 作业讲解（10-22）

- GPU 性能优化要点：warp 内 SIMT（Single Instruction Multiple Thread）、warp divergence（分支发散）；warp 间独立调度；减少分支与寄存器溢出。
- 访存优化：逻辑形状（logical shape）与物理存储（physical layout）的区别；合并访存、对齐、swizzle / shared memory bank conflict；并行规约（parallel reduction）的树形写法。
- 作业 1（CSA，Compressed/Context Sparse Attention 类算子）讲解：实现前向与反向；先推链式求导公式，再在给定文件里补齐 numpy/pytorch 实现。
- 分阶段评分：阶段一/二公开测试用例（占 40%）+ 隐藏用例，鼓励逐阶段优化；要求保存关键中间量、反向重算少存的量以省显存。
- 提交要求：三个文件、飞书链接提交、截止 11 月 15 日（约三周）；建议先保证正确性再追求性能。

## 第 6 讲 · NPU 编程架构与随堂测验讲评（10-29）

- NPU 架构（华为昇腾）：AI Core 内 Cube（矩阵）与 Vector（向量）单元、Unified Buffer（片上缓存）、Unified Bus 互联；AIC/AIV 分离的架构特点。
- NPU 编程模型：算子按块（tile）搬入 UB、计算后必须写回（不能像 CPU 那样把中间结果留在寄存器）；流水线（搬运/计算并行）与双缓冲。
- 与 GPU（CUDA）对比：NPU/TPU 的编程可控性与可观测性更高，容易做极致性能算子；但生态与工具链仍在追赶。
- 华为 CANN / Ascend C 编程、算子开发流程；昇腾与 CUDA 的生态、算子库差异。
- 随堂测验讲评：本讲后半为选择题小测讲解（并行切分粒度、调度开销、线程与 warp 的关系等），作为期中考核的练习。

## 第 7 讲 · 昇腾芯片架构与 AI 算子编译优化（11-05）

- 昇腾 920B 芯片架构回顾与流水线分析：给定架构图与计算任务（矩阵乘法），要求能画出 copy-in / compute / copy-out 的流水线时序并算时间。
- 算子开发生态：tilelang 等不同后端工具链（对 920/950 的支持差异）、多后端方案的取舍；算子库与图编译的分工。
- 机器学习编译（MLC）：通过编译手段做模型级优化与算子级优化；TVM 等图编译器与算子编译器两类；多后端、多芯片适配的动机。
- 编译的收益：完整的计算图与张量生命周期 ⇒ 可以做全局内存规划（比 PyTorch 原地分配更省显存）、算子融合、tile 级依赖调度。
- 前沿：AI 生成/优化 kernel（如 AI 写 Triton 算子）的正确性已较高，编译器与 AI 的结合；下周进入 attention 与推理系统。

## 第 8 讲 · Attention 机制、KV Cache 与变体压缩（11-12）

- Attention 的推理视角：为什么只 Cache K/V 不 Cache Q——自回归生成时 Q 只是当前 token，K/V 是历史所有 token 的表示，可复用。
- 变长序列处理：训练时固定 seqlen + padding 的浪费；packing（多序列拼接到一条）与变长 attention、attention mask 的写法。
- KV Cache 的显存开销与压缩：MHA → MQA（多查询，共享 K/V 头）→ GQA（分组查询）→ MLA（低秩压缩潜向量、可吸收到权重中）。
- 稀疏/压缩注意力：DeepSeek Sparse Attention（DSA，选择性地读部分 KV）、CSA（Compressed Sparse Attention）——存储的 KV 量与读取的 KV 量成为两个独立维度。
- Recursive Attention 等新结构；KV Cache 的数学推导（为后续 FlashAttention、PagedAttention 做铺垫）。

## 第 9 讲 · FlashAttention / PagedAttention 与分布式通信（11-19）

- FlashAttention：IO-aware 的精确注意力——把 Q/K/V 分块（tiling）搬进片上 SRAM，用 online softmax 增量更新，避免把 N×N 注意力矩阵写回 HBM；反向用重计算。
- FlashAttention 2/3/4：在 Hopper（H100/H200）上的 warp 分工、TMA、异步流水、FP8 等优化；softmax 中的 exp 会成为瓶颈。
- PagedAttention（vLLM）：KV Cache 按页（block）管理，像虚拟内存分页一样消除显存碎片、支持前缀共享与 copy-on-write，大幅提升推理吞吐。
- FlashMLA / FlashDSA：针对 MLA 与稀疏注意力的高效 kernel 实现；不同 GPU 架构（Hopper/Blackwell）适配。
- 分布式通信开篇：GPU 间带宽、时延与传输时间（α-β 模型：大消息看带宽、小消息看延迟），引出集合通信。

## 第 10 讲 · 集合通信原语、分布式训练切分与作业说明（11-26）

- 集合通信原语：Broadcast、Reduce、AllReduce、Gather、Scatter、AllGather、ReduceScatter、AlltoAll；ring 与 tree 两种典型实现及其通信量/步数。
- 通信性能模型：T = α + β·S（α 为启动延迟/固定开销，β 为单位字节传输时间），带宽与延迟的权衡；节点内（NVLink）与节点间（InfiniBand/RoCE）拓扑差异。
- 分布式训练切分：数据并行（DP）、ZeRO-1/2/3 与 FSDP（切分优化器状态/梯度/参数）、张量并行（TP）、流水线并行（PP）、序列并行（SP）、专家并行（EP）概览。
- 作业 2 讲解：实现五个集合通信原语（如 Broadcast、AllReduce 等）；要求在给定 α、β 与拓扑下优化通信时间。
- 实现技巧：节点内优先用节点内链路、跨节点减少跳数、大消息切分再做流水/双缓冲以重叠通信与计算。

## 第 11 讲 · 流水线并行、Zero Bubble、TP 切分与序列并行（12-03）

- 流水线并行（PP）基础：把模型按层切到多个 stage，micro-batch 流水执行；GPipe（先全前向再全后向，bubble 大）与 1F1B（交替前向/反向）调度。
- 进一步优化：interleaved 1F1B（虚拟 stage、往返切分）、Zero Bubble（拆分反向为 B、W 两部分消除气泡）；bubble 比例与 micro-batch 数、显存的关系。
- 张量并行（TP）：Megatron 的列并行与行并行 Linear；前向 AllGather / 反向 ReduceScatter、前向恒等 / 反向 AllReduce 的通信模式（考试重点）。
- 序列并行（SP）：Ring Attention（沿序列维切分、KV 块环形传递）与 DeepSpeed Ulysses（AlltoAll 切头）；二者通信量/适用场景（跨机 vs 机内）对比。
- 复习与考试提示：DP/ZeRO/FSDP、TP、PP、SP、EP 的显存与通信权衡；反向算子的通信如何写，是分布式部分的常见考点。

## 第 12 讲 · MoE 的 EP 并行与大规模推理（12-10）

- MoE 的专家并行（EP）：专家分布在不同卡上，token 通过 AlltoAll 路由到对应专家、算完再 AlltoAll 返回；负载均衡与通信开销。
- 大模型推理指标：TTFT（首 token 延迟）、TPOT（每 token 延迟，如 50 tokens/s 的要求）、吞吐、SLO；prefill 与 decode 的计算/带宽特性差异。
- continuous batching（迭代级调度、动态加入/退出请求）与 chunked prefill；PD 分离：prefill 与 decode 拆到不同节点/集群，解决互相干扰与资源错配，但需传输 KV Cache。
- KV Cache 与前缀缓存：prefix cache / radix tree 复用相同前缀的 KV；多级缓存（HBM/DRAM/SSD）、缓存命中率对成本的影响；在线与离线推理。
- 课程与考试安排：作业截止 12 月 20 日，下周有课堂小测；期末为第 17 周的两小时闭卷考试（以 A3 正反面题量为参考）。

## 第 13 讲 · 权重量化与反量化、推理并行（CPP），小测讲评与期末安排说明（12-17）

- 权重量化基础：量化必有损（4 bit 只有 16 个表示）；对称/非对称量化、scale（与零点）、per-tensor / per-group 量化、分组大小（如 128）；离群值会使整体 scale 变大、小权重信息丢失（需保留 outlier）。
- 典型方案：GPTQ、AWQ（激活感知的逐通道缩放，保护 salient 通道）；FP8/INT8/INT4 的显存估算（如 DeepSeek-V3 参数 671B：BF16 约 1.3T，FP8/INT8 约一半，4bit 约 1/4）；配 scale/主权重时的显存口算（考试可能出）。
- 反量化与计算：推理时把权重反量化回 FP16/BF16 再做矩阵乘，因为 Tensor Core / Cube 需要标准精度矩阵单元；权衡是否写回 HBM。
- CPP（Chunked Pipeline Parallelism，分块流水线预填充）：PD 分离场景下，把长 prompt 切成多块在 prefill 阶段做 PP 流水，各卡独立产出自己那段的 KV Cache（prefill 输出本身无相互依赖），降低首 token 延迟、提升吞吐；混步场景下较难用。
- 小测讲评与期末说明：TP 下 AllReduce 拆成 ReduceScatter + AllGather、每卡持有 1/N 部分和的计算题；期末第 17 周闭卷，重点覆盖讲过的计算类题目（量化显存、TP/PP 通信量等）。

## 第 14 讲 · 推测解码、树形验证与 CUDA Graph（12-24）

- [推测解码](slides/13-llm-serving-2.pdf#page=23)中，草稿模型先生成一段候选，目标模型并行验证。首个被拒绝的位置之后，原候选不再沿用。计算加速收益时，要同时考虑每轮实际输出的 token 数和起草、验证的耗时。
- [树形验证](slides/13-llm-serving-2.pdf#page=38)把多条候选的公共前缀合并。画注意力掩码时，每个节点能看到已有上下文、祖先和自身，看不到旁支。与多个独立文档拼接时的分块下三角掩码对照理解。
- 多 token 预测（MTP）利用主模型的中间表示预测后续 token。草稿越长，验证开销越大，合适的候选数量也随系统负载变化。
- CUDA Graph 先记录一组 GPU 操作，再重放以减少 CPU 逐次调度的开销。推理时可按批大小分档录制，形状和地址需满足重放条件。

## 第 15 讲 · 大语言模型的强化学习后训练（12-31）

- 对照[后训练课件](slides/14-post-training.pdf)画出 PPO 的数据流。策略模型生成回答，奖励模型给回答打分，参考模型提供计算 KL 惩罚所需的对数概率，价值模型估计各步的回报。典型的 PPO 训练更新策略模型和价值模型，固定另外两个模型。
- GRPO 对同一提示采样多个回答，常用组内奖励的均值和标准差来标准化奖励，估计相对优势，省去单独训练价值模型的开销。
- 生成阶段逐个生成 token，训练阶段可以并行处理整段序列。共用 GPU 时要安排两阶段的切换，分开部署时要考虑 GPU 配比、样本传输和权重同步。
- 同步采样时，一条特别长的回答可能让整个批次等待。部分采样（partial rollout）允许暂停生成、下一轮续写。异步采样可让生成与训练重叠，但要跟踪采样策略与当前策略相差多少次更新。
- MoE 路由分数很接近时，微小的数值差异就可能改变入选的专家。路由重放（routing replay）在生成时记录每个 token 选中的专家编号，训练时沿用这组专家。
