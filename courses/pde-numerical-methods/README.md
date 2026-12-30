# 偏微分方程数值解

2026 年秋季学期 · 周四 18:30–21:05（北京时间）

## 课程安排

| 课次 | 计划日期 | 主题与资料 |
| --- | --- | --- |
| 1 | 12 月 3 日 | 神经微分方程及其最优控制。手写讲义《残差网络与神经微分方程》由孙琪编写，共 7 页。[本地 PDF](slides/残差网络与神经微分方程.pdf) · [作者原件](https://github.com/q1sun/Tutorial-AI4SC-SC4AI/blob/a7bcfb70ad2dc1e94c195875d5716e2fb5fe2fb9/Lect4-SC4AI-%E7%A5%9E%E7%BB%8F%E5%BE%AE%E5%88%86%E6%96%B9%E7%A8%8B%E6%9C%80%E4%BC%98%E6%8E%A7%E5%88%B6%E9%97%AE%E9%A2%98/0.%20%E8%AF%BE%E5%A0%82%E8%AE%B2%E4%B9%89/%E6%AE%8B%E5%B7%AE%E7%BD%91%E7%BB%9C%E4%B8%8E%E7%A5%9E%E7%BB%8F%E5%BE%AE%E5%88%86%E6%96%B9%E7%A8%8B.pdf) |
| 2 | 12 月 10 日 | 机器学习求解简谐振动问题 · [手写讲义](slides/%E6%89%8B%E5%86%99%E7%AC%94%E8%AE%B0-%E9%98%BB%E5%B0%BC%E7%AE%80%E8%B0%90%E8%BF%90%E5%8A%A8.pdf) · [示例代码](#简谐振动) |
| 3 | 12 月 17 日 | 双曲守恒律的机器学习求解 · [手写讲义](slides/%E5%8F%8C%E6%9B%B2%E5%AE%88%E6%81%92%E5%BE%8B%E6%96%B9%E7%A8%8B%E7%9A%84%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E8%A7%A3%E6%B3%95.pdf) · [课件](slides/slides-LELM-HCLs.pdf) · [示例代码](#交通流) |
| 4 | 12 月 24 日 | 椭圆型方程的算子学习方法 · [手写讲义](slides/椭圆型方程的算子学习方法.pdf) · [课件](slides/slides-SgEncd-Greens-Fcns.pdf) · [学生版 Notebook](notebooks/green-function/基于格林函数的椭圆型方程快速求解器%20-%20学生.ipynb) |
| 5 | 12 月 31 日 | 陈小杨老师授课，主题待公布 |

[课程资料仓库](https://github.com/q1sun/Tutorial-AI4SC-SC4AI) · [课程安排与作业要求](https://github.com/q1sun/Tutorial-AI4SC-SC4AI/blob/main/README.md)

## 课堂示例

下载 Notebook 时请保留同目录下的 `figures/` 文件夹（如有），以便显示插图和动图。

### 简谐振动

- [数据驱动神经网络](notebooks/harmonic-oscillator/1.%20%E6%95%B0%E6%8D%AE%E9%A9%B1%E5%8A%A8%E7%A5%9E%E7%BB%8F%E7%BD%91%E7%BB%9C-%E7%AE%80%E8%B0%90%E8%BF%90%E5%8A%A8.ipynb)
- 物理信息神经网络 · [示例](notebooks/harmonic-oscillator/2-1.%20%E7%89%A9%E7%90%86%E4%BF%A1%E6%81%AF%E7%A5%9E%E7%BB%8F%E7%BD%91%E7%BB%9C-%E7%AE%80%E8%B0%90%E8%BF%90%E5%8A%A8.ipynb) · [学生版](notebooks/harmonic-oscillator/2-2.%20%E7%89%A9%E7%90%86%E4%BF%A1%E6%81%AF%E7%A5%9E%E7%BB%8F%E7%BD%91%E7%BB%9C-%E7%AE%80%E8%B0%90%E8%BF%90%E5%8A%A8-%E5%AD%A6%E7%94%9F.ipynb)

### 交通流

- LWR 方程与交通堵塞 · [激波位置已知](notebooks/traffic-jam/LWR%20%E6%96%B9%E7%A8%8B%20-%20%E4%BA%A4%E9%80%9A%E5%A0%B5%E5%A1%9E%EF%BC%88%E6%BF%80%E6%B3%A2%E4%BD%8D%E7%BD%AE%E5%B7%B2%E7%9F%A5%EF%BC%89.ipynb) · [激波位置未知（学生版）](notebooks/traffic-jam/LWR%20%E6%96%B9%E7%A8%8B%20-%20%E4%BA%A4%E9%80%9A%E5%A0%B5%E5%A1%9E%20-%20%E5%AD%A6%E7%94%9F%EF%BC%88%E6%BF%80%E6%B3%A2%E4%BD%8D%E7%BD%AE%E6%9C%AA%E7%9F%A5%EF%BC%89.ipynb)
- [绿灯通行与物理信息神经网络](notebooks/green-light/LWR%20%E6%A8%A1%E5%9E%8B%20-%20%E7%BB%BF%E7%81%AF%E9%80%9A%E8%A1%8C%20%EF%BC%88%E7%89%A9%E7%90%86%E4%BF%A1%E6%81%AF%E7%A5%9E%E7%BB%8F%E7%BD%91%E7%BB%9C%EF%BC%89.ipynb)

## 考核

项目作业占总评 40%，期末考试占 60%。期末考试于 2027 年 1 月 12 日（周二）09:30–11:30 在 401 教室举行，闭卷笔试，共 5 道大题，时长 120 分钟。

## 项目作业

项目作业由 1–3 人组队，选题方向为人工智能赋能科学计算（AI4SC）或科学计算支撑人工智能（SC4AI）。

报告须说明问题背景与难点，介绍如何结合科学计算与机器学习，描述学习算法和代码实现，并分析结果与改进方向。

请于 **2027 年 1 月 7 日前**将 Notebook 发至 `qsun_irl@tongji.edu.cn`，包含代码、分析和成员贡献。逾期不接收。

项目评分为选题价值 20%、方法创新 20%、报告完整 40%、代码实现 20%。[作业要求](https://github.com/q1sun/Tutorial-AI4SC-SC4AI/blob/main/README.md#作业要求)
