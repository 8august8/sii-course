# 凸优化与非线性优化

2026 年秋季学期 · 周二 09:30–12:00（北京时间）

[课程网站](https://sii-speedrun-course.maskyuanzh.com/) · [评测规则](https://sii-speedrun-course.maskyuanzh.com/index.html#rules)

- [逐讲复习要点](review-notes.md) · 按 5 讲汇总课堂核心内容。
- [不考与弱要求索引](exam-scope.md) · 前三讲的 2 条明确不考、6 条弱表述及期末复习提示。

## 期末考试

第 17 周，2027 年 1 月 5 日（周二）08:55–11:30，401 教室。半开卷，可带一张 A4 纸，双面可用，手写或打印均可。

考试内容不超出课件范围。共 8 题，每题 20、30 或 40 分，选答合计 100 分的题目。见[期末复习提示](exam-scope.md#期末复习提示)。

## 成绩构成

课堂小测占 15%，课程竞赛占 30%，期末考试占 55%。详见[第 1 讲第 6 页](slides/第1讲_优化的难与易_完整版.pdf#page=6)。

第 1 讲中，老师说明未参加小测时可用期末成绩代替小测成绩。第 4 讲中，老师举例说明，若平时 80 分、期末 90 分，总评可按 90 分计。

## 课程讲义

| 主题 | 页数 |
| --- | ---: |
| [优化的难与易（完整版）](slides/第1讲_优化的难与易_完整版.pdf) | 133 |
| [凸优化、KKT 条件、梯度下降与临界批量大小](slides/KKT与梯度递降.pdf) | 44 |
| [Warmup、统一范数优化器框架与 Muon](slides/Warmup、统一范数优化器框架与Muon.pdf) | 147 |

**HTML 讲义**（下载后用浏览器打开）

- [大模型训练中的尺度与超参数迁移](https://github.com/8august8/sii-course/releases/download/convex-optimization-2026-12-29/scaling-and-hyperparameter-transfer.html)（117 MiB）
- [现代深度学习优化的实用理论](https://github.com/8august8/sii-course/releases/download/convex-optimization-2026-12-29/practical-theory-of-deep-learning-optimization.html)（连续视频讲义，188 MiB）

## 课后习题

《最优化手算与推导》共 40 题，每题 2 问。[原题 PDF（15 页）](exercises/最优化手算与推导40题.pdf)

以下为非官方参考答案，未经课程组审定。

- 纯答案 · [MD](exercises/最优化手算与推导40题-纯答案.md) · [PDF（8 页）](exercises/最优化手算与推导40题-纯答案.pdf)
- 逐题详解 · [MD](exercises/最优化手算与推导40题-非官方参考答案.md) · [PDF（40 页）](exercises/最优化手算与推导40题-非官方参考答案.pdf)，PDF 页码与题号一致。
- [离线练习（HTML）](exercises/最优化手算与推导40题.html) · 下载后用浏览器打开。可按「主线 40」「精选 16」或原题顺序复习，在「串讲」「先做题」「纯答案」「带解析」之间切换。支持按题号、标题或知识点搜索。

## 组队与评测

- 使用课程账号登录并加入队伍，每队最多 4 人。
- 主赛道使用同一台机器上的 4 张 NVIDIA H200 和本机 CPU。模型从随机初始化开始训练，实际参与预测的独立可训练参数严格大于 500M、小于 2B，共享权重只计一次。
- 使用 GPT-2 tokenizer 和指定的 FineWeb 验证分片，按原顺序连续覆盖至少前 1,000 万个预测目标。达标阈值为验证损失 ≤ 3.28。

### [SII Speedrun 独立榜单](https://sii-speedrun-course.maskyuanzh.com/sii-speedrun)

除主赛道外，另设单机 8 张 NVIDIA H200 和昇腾 910B（8、16、32 卡）共四个榜单。各榜均从零训练 OLMoE，目标为验证损失 ≤ 2.92。

各榜按首次达标的实际用时独立排名。同一队可参加多个榜单，各榜第一名通过复现审核后可获竞赛满分 30 分。

## 排名与提交

课程竞赛于 2027 年 1 月 12 日 24:00 截止提交。课程算力于 1 月 16 日回收，请在回收前迁移或备份个人数据，届时未迁移的数据将被清空。

- 主赛道记录首次达标的完整验证结束时的实际用时。历史成绩按规则折算，每队取最短的有效排名用时，最终以复现审核为准。
- 上传包含实际运行完整源码的 TXT 日志，并登记共享盘上的提交路径。提交包须包含模型权重与配置、独立推理脚本和一键复现入口。
- 所有赛道共用每队 500 GB 的存储额度，按所有成员的个人目录和提交目录合计，含历史提交中的 FineWeb 副本。

## 挑战赛奖励

- 向 [modded-nanogpt](https://github.com/KellerJordan/modded-nanogpt) 任一赛道提交 PR 并获合并，可直接获得挑战赛满分 30 分。提交时请注明「创智学院凸优化课程大作业」。
- SII-Pretraining-Speedrun 长期榜单每条通过审核的提交加 1 分，可累计。大作业总分上限仍为 30 分。
