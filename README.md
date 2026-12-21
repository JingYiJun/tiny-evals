# tiny-evals

一个长期维护的**轻量诊断微基准系列**，用于以低成本、可控变量、可复现的小实验，探测前沿模型在推理、多模态感知与 Agent 交互中的细分能力边界与失效模式。

- **项目主页（GitHub Pages）**：https://jingyijun.github.io/tiny-evals/
- **Probe #001 在线试玩沙盒**：https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/web/
- **Probe #001 48 局逐帧回放**：https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/showcase.html

---

## 实验索引

| 编号 | 探针名称 | 考察能力 | 对照变量 | 核心观察 | 入口 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **#001** | **CounterUI-Bench** | CUA 在线规律发现与抗先验适应 | `Abstract` 抽象界面 vs. `Realistic` 逼真原生界面 | 同规则换皮后，两款前沿视觉模型成功率分别下降 25.0 与 58.3 个百分点 | [报告与代码](./probes/001-counter-ui/README.md) · [在线沙盒](https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/web/) · [回放](https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/showcase.html) |
| **#002** | *待新增* | — | — | — | [使用模板创建](./template/000-probe-template/README.md) |

---

## 最新实验预览（Probe #001）

<p align="center">
  <img src="./probes/001-counter-ui/figures/fig0_xhs_cover.png" width="420" alt="Probe #001 典型对照总览" />
  <img src="./probes/001-counter-ui/figures/fig1_sr_vs_step_curve.png" width="420" alt="图 1：成功率随归一化 Steps 检查点变化曲线" />
</p>

---

## 仓库结构

```text
tiny-evals/
├── index.html                 # GitHub Pages 学术风项目主页
├── README.md                  # 系列总索引
├── METHODOLOGY.md             # 统一微基准实验规范（宽预算、Steps 检查点曲线、盲测协议）
├── shared/                    # 跨探针复用约定与公共工具说明
├── template/
│   └── 000-probe-template/    # 新建探针脚手架（复制即可启动新实验）
└── probes/
    └── 001-counter-ui/        # Probe #001：反常 UI 与视觉先验干扰实验
        ├── README.md          # 纯中文学术报告（图文为主）
        ├── figures/           # 3:4 竖版白底高清学术风图示
        ├── web/               # 零构建交互式沙盒（可直接在 Pages 试玩）
        ├── showcase.html      # 48 局逐帧回放网页（可直接在 Pages 浏览）
        └── eval/              # 盲探校验器、真浏览器评测与绘图脚本
```

---

## 设计原则

详细规范见 [METHODOLOGY.md](./METHODOLOGY.md)，核心仅四条：

1. **单一能力切片**：每个探针只聚焦一个明确、可证伪的模型假设，避免混杂多维度噪音。
2. **严格控制变量**：优先构造最小反事实 A/B 对照（如底层规则完全一致、仅替换视觉皮肤）。
3. **检查点曲线评测**：放宽步数上限，在多个归一化 Steps 检查点（$k \times S^*$）统计成功率，而非仅看单点及格线。
4. **行为模式归类**：每个实验均配合确定性盲探基线校验（朴素先验 0% vs. 盲探最优 100%）与轨迹失效模式归因。
