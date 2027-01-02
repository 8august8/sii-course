# 人工智能系统

2026 年秋季学期 · MLsys / System4AI

- [逐讲复习要点](review-notes.md) · 按 15 讲汇总课堂核心内容。
- [不考与考试口径](exam-scope.md) · 前 14 讲的 5 条明确不考、11 条弱表述及第 15 讲复习提示。

## 课件

[课程主页](https://syfeng.net/pages/teaching.html)

| 讲次 | 主题 |
| --- | --- |
| 00 | [课程介绍](slides/00-course-introduction.pdf) |
| 01 | [机器学习系统导论](slides/01-introduction-to-mlsys.pdf) |
| 02 | [自动微分](slides/02-automatic-differentiation.pdf) |
| 03 | [硬件加速](slides/03-hardware-acceleration.pdf) |
| 04 | [CUDA 编程](slides/04-cuda-programming.pdf) |
| 05 | [NPU 架构与 Ascend 编程](slides/05-ascend-programming.pdf) |
| 06 | [机器学习编译](slides/06-ml-compilation.pdf) |
| 07 | [大语言模型导论与通用优化](slides/07-introduction-llm.pdf) |
| 08 | [注意力计算优化](slides/08-attention-optimizations.pdf) |
| 09 | [集合通信](slides/09-collective-communications.pdf) |
| 10 | [并行化与训练（一）](slides/10-model-parallelism-1.pdf) |
| 11 | [并行化与训练（二）](slides/11-model-parallelism-2.pdf) |
| 12 | [大语言模型推理服务（一）](slides/12-llm-serving-1.pdf) |
| 13 | [大语言模型推理服务（二）](slides/13-llm-serving-2.pdf) |
| 14 | [大语言模型的强化学习后训练](slides/14-post-training.pdf) |

11 月 19 日，第 09 讲讲到分布式互联与集合通信导论。12 月 10 日课堂涉及第 12 讲第 37–42 页的前缀缓存与 Mooncake。12 月 17 日和 24 日的推理服务内容均对应编号为 13 的课件，包括权重量化、分块预填充、推测解码、树形验证和 CUDA Graph。

## 期末考试

2027 年 1 月 7 日（周四）09:30–11:30，401 教室，闭卷。范围以课件为准，详见 [12 月 31 日复习提示](exam-scope.md#12-月-31-日复习提示)。

## 成绩构成

出勤占 10%，两次作业各占 20%，期末考试占 50%。详见[《课程介绍》第 29 页](slides/00-course-introduction.pdf#page=29)。

两次课堂小测的分数均不直接计入总评，但会影响出勤考核。第一次无故缺勤予以警告，第二次出勤分减半，第三次出勤分为零。

## 课堂小测

[10 月 29 日随堂小测及解答（PDF）](quizzes/02-04-classroom-quiz-with-solutions.pdf) · 第 02–04 讲，自动微分、硬件加速与 CUDA 编程。

[12 月 17 日第二次课堂小测（题面）](quizzes/2026-12-17-classroom-quiz.md) · [题目与解答（PDF）](quizzes/06-12-classroom-quiz-with-solutions.pdf) · 第 06–12 讲，闭卷 30 分钟，11 题共 50 分。

### 12 月 17 日小测复习题

两套模拟卷均为自拟复习资料，非官方试题。每卷 11 题，共 50 分。

| 模拟卷 | 建议用时 | 复习重点 |
| --- | --- | --- |
| [A 卷 · 基础巩固](quizzes/2026-12-17-practice.html) | 30 分钟 | 注意力与 KV 缓存、推理指标、算子融合、集合通信、ZeRO 与流水线调度 |
| [B 卷 · 强化进阶](quizzes/2026-12-17-practice-b.html) | 45 分钟，可选 30 分钟限时 | 分块注意力推导、缓存与访存量、序列并行通信、MoE 推理性能与 1F1B 调度 |

点击卷名，在 GitHub 文件页下载 HTML，用浏览器打开即可离线计时、作答、查看逐题解析和自评。作答不会自动保存。

## 第一次作业 · CSA

| 材料 | 文件 |
| --- | --- |
| 作业要求 | [Assignment1_CSA.pdf](assignments/01-csa/Assignment1_CSA.pdf) |
| 配套讲解 | [csa_lecture.pdf](assignments/01-csa/csa_lecture.pdf) |
| 作业包 | [assignment1-CSA.zip](assignments/01-csa/assignment1-CSA.zip) |

作业包包含讲解 PDF、代码框架、公开测试、环境配置及DeepSeek 参考代码。解压后的 `handout/README.md` 为作业说明，`reference/deepseek_v4/` 附来源说明与 LICENSE。

第一次作业的提交入口以课程通知为准。

## 第二次作业 · 集合通信

[作业材料与提交要求](assignments/02-collective-communications/) · 已截止，评分完成。
