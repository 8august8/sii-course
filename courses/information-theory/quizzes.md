## Quiz 01

1. 什么是信息科学
2. 学习信息科学理论有什么用，怎么学习对科研更有帮助
3. 对课程教学的建议

## Quiz 02: Prove the following propositions

### Proposition 2.5

For random variables $X$, $Y$, and $Z$, $X\perp Z\mid Y$ if and only if

$$
p(x,y,z)=a(x,y)b(y,z)
$$

for all $x$, $y$, and $z$ such that $p(y)>0$.

### Proposition 2.27 (Chain Rule for Conditional Mutual Information)

For random variables $X_1,X_2,\ldots,X_n,Y$, and $Z$,

$$
I(X_1,X_2,\ldots,X_n;Y\mid Z)
=\sum_{i=1}^{n} I(X_i;Y\mid X_1,\ldots,X_{i-1},Z).
$$

## Quiz 03: Prove the following

$$
D(p\Vert q)=\sum_x p(x)\log\frac{p(x)}{q(x)}
=E_p\log\frac{p(X)}{q(X)}.
$$

**(1)** Theorem 2.31 (Divergence Inequality)

For any two probability distributions $p$ and $q$ on a common alphabet $\mathcal{X}$,

$$
D(p\Vert q)\ge0, \qquad (2.107)
$$

with equality if and only if $p=q$.

**(2)** Lemma 2.41

If $X\to Y\to Z$ forms a Markov chain, then

$$
I(X;Z)\le I(X;Y)
$$

and

$$
I(X;Z)\le I(Y;Z).
$$

## Quiz 4: Compute the channel capacity

**Binary Symmetric Channel (BSC)**

```text
    Z
    ↓
X → ⊕ → Y
```

Alternative representation of a BSC:

$$
Y=X+Z\pmod2
$$

with

$$
\Pr\lbrace Z=0\rbrace=1-\epsilon
\qquad\text{and}\qquad
\Pr\lbrace Z=1\rbrace=\epsilon,
$$

and $Z$ is independent of $X$.

## Quiz 05: Prove that $H(W)=I(X;Y)$.

- **Message Set:** $\mathcal{W}=\lbrace 1,2,\ldots,M\rbrace$.
- **Codewords:** $f(1),f(2),\ldots,f(M)$.
- **Codebook:** The set of all codewords.

```text
W → [Encoder] → X → [Channel p(y|x)] → Y → [Decoder] → Ŵ
```

Message $W$ · Estimate of message $\hat W$

$$
f:\lbrace 1,2,\ldots,M\rbrace\to\mathcal{X}^n,
\qquad
g:\mathcal{Y}^n\to\lbrace 1,2,\ldots,M\rbrace.
$$

The communication system consists of the r.v.’s

$$
W,X_1,Y_1,X_2,Y_2,\ldots,X_n,Y_n,\hat W
$$

generated in this order.

The memorylessness of the DMC imposes the following Markov constraint for each $i$:

$$
(W,X_1,Y_1,\ldots,X_{i-1},Y_{i-1})\to X_i\to Y_i.
$$

## Quiz 06: Prove Kraft inequality and solve optimal code

### (1) Prove Kraft Inequality

**Theorem 5.2.1 (Kraft inequality).** For any instantaneous code (prefix code) over an alphabet of size $D$, the codeword lengths $l_1,l_2,\ldots,l_m$ must satisfy the inequality

$$
\sum_i D^{-l_i}\le1. \qquad (5.6)
$$

Conversely, given a set of codeword lengths that satisfy this inequality, there exists an instantaneous code with these word lengths.

**(2)** Solve the problem of finding the prefix code with the minimum expected length.

## Quiz 07

1. 请简述 Minimum Description Length（MDL，最小描述长度）原理的核心思想；并说明粗两部分 MDL（crude two-part MDL）的目标优化表达式，解释每一项的物理含义。

2. 请比较信源编码、信道编码、率失真、最小描述长（MDL）这几个理论。

## Quiz 08

证明 Fisher Information 的如下两种表示形式等价：

$$
I(\theta)
= \mathbb{E}_{X\sim p_\theta}\!\left[s_\theta(X)^2\right]
= -\mathbb{E}_{X\sim p_\theta}\!\left[
\frac{\partial^2}{\partial\theta^2}\log p_\theta(X)
\right].
$$

其中得分函数的定义为

$$
s_\theta(x)=\frac{\partial}{\partial\theta}\log p_\theta(x).
$$

## Quiz 09

### 题目一

设 $x(t)$ 的傅里叶变换为 $X(f)$。将信号延迟 $t_0>0$，得到 $y(t)=x(t-t_0)$。请从傅里叶变换的积分定义出发，推导 $Y(f)$ 与 $X(f)$ 的关系。

### 题目二

给定矩形窗方波信号

$$
s(t)=
\begin{cases}
1, & |t|\leq\delta,\\
0, & |t|>\delta.
\end{cases}
$$

1. 求该信号的傅里叶变换 $S(f)$，写出推导过程。
2. 根据时移定理，写出 $s(t-t_0)$ 的傅里叶变换。

## Quiz 10

### 题目一

例 4　试判断下列离散信号是否为周期信号，若为周期信号，确定其周期：

1. $x(n)=A\sin\left(\frac{5\pi n}{11}-\frac{\pi}{7}\right)$
2. $x(n)=B\cos\left(\frac{n}{7}-\frac{\pi}{3}\right)$
3. $x(n)=e^{i\left(\frac{2\pi n}{9}-\frac{\pi}{3}\right)}$

其中 $A,B$ 为正常数。

### 题目二

求下面两个信号的奈奎斯特频率

1. $x(t)=3\sin(2\pi f_1 t+0.2)$，$f_1>0$
2. $x(t)$ 的频谱 $X(f)$ 为

   $$
   X(f)=
   \begin{cases}
   1-|f|, & |f|<1,\\
   0, & |f|\geq 1.
   \end{cases}
   $$

## Quiz 11

选做下面 1 个题目。

$$
\begin{aligned}
x_{k+1}&=\Phi_k x_k+u_k,\\
z_k&=H_k x_k+w_k.
\end{aligned}
$$

### 题目一

Derive the solution $K=(W^T Q^{-1}W)^{-1}W^T Q^{-1}$ to the following problem.

$$
\begin{aligned}
\arg\min_K\quad &\operatorname{Trace}(KQK^T)\\
\text{s.t.}\quad &KW=I.
\end{aligned}
$$

### 题目二

For the general Kalman Filter problem, given measurement history $Z_{k-1}=\lbrace z_0,z_1,z_2,\ldots,z_{k-1}\rbrace$, derive the following equations for prediction and update.

$$
\begin{aligned}
P(x_k\mid Z_{k-1})&=\int p(x_k\mid x_{k-1})p(x_{k-1}\mid Z_{k-1})\,dx_{k-1}
&&\text{prediction},\\
P(x_k\mid Z_k)&=\frac{P(z_k\mid x_k)P(x_k\mid Z_{k-1})}
{\int p(z_k\mid x_k)p(x_k\mid Z_{k-1})\,dx_k}
&&\text{update/correction}.
\end{aligned}
$$

## Quiz 12

1. 结合配送路线优化的实例，论述量子近似优化算法（QAOA）求解组合优化问题的基本原理与实现过程。

2. 结合可穿戴量子脑磁图在儿童癫痫研究中的应用，论述量子精密测量的基本原理及其在医学领域的应用价值。

## Quiz 13

类似生命系统，请说说还有哪些系统也是信息系统？
