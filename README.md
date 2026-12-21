# tiny-evals

长期更新的轻量评测系列：用最小对照实验，直接测出前沿模型在交互与推理中的真实边界。

- **项目主页**：https://jingyijun.github.io/tiny-evals/

---

## 实验索引

| 编号 | 名称 | 测试问题 | 核心结果 | 入口 |
| :--- | :--- | :--- | :--- | :--- |
| **#001** | **CounterUI-Bench** | 界面越逼真，模型是不是越难发现反常规律？ | 换逼真皮肤后，Astra 降 25 pp，DeepSeek 降 58 pp | [详情页](https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/) · [在线沙盒](https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/web/) · [回放](https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/showcase.html) · [报告](./probes/001-counter-ui/README.md) |
| **#002** | *待新增* | — | — | [新建模板](./template/000-probe-template/README.md) |

---

## 仓库结构

```text
tiny-evals/
├── index.html                 # 项目总主页（仅放索引）
├── README.md                  # 仓库索引
├── METHODOLOGY.md             # 统一实验规范
├── template/
│   └── 000-probe-template/    # 新建探针模板
└── probes/
    └── 001-counter-ui/        # Probe #001 二级目录
        ├── index.html         # Probe #001 独立详情页
        ├── README.md          # 纯中文报告
        ├── figures/           # 白底高清核心图示
        ├── web/               # 14 关可玩交互沙盒
        ├── showcase.html      # 48 局逐帧回放网页
        └── eval/              # 基线校验、评测与绘图脚本
```

---

## 实验约定

详细规范见 [METHODOLOGY.md](./METHODOLOGY.md)：

1. **只测一个能力**：每个实验只回答一个明确问题，不做大杂烩综合打分。
2. **严格控制变量**：底层规则、坐标与随机种子保持一致，只改一个对比变量。
3. **看步数曲线**：放宽 Steps 上限，按多档步数检查点观察成功率变化。
4. **全部可复现**：每个实验附带确定性基线、可玩沙盒与完整轨迹回放。
