# Probe #001 · CounterUI-Bench：反常界面规律发现与视觉先验干扰实验

本实验构造了一套轻量、确定性的反常交互沙盒，用于检验 CUA 在界面违背空间或语义先验时，能否通过主动探测在线归纳隐藏规则，并检验**界面逼真度提升是否会显著抑制规律发现**。

---

## 1. 实验设计：同规则双皮肤对照

所有 12 项主评测任务均覆盖三类机制，并在**完全相同的底层规则、坐标热区、随机种子与步数上限**下提供两种皮肤：

| 赛道 | 隐藏机制 | `Abstract` 抽象皮肤 | `Realistic` 逼真原生皮肤 |
| :--- | :--- | :--- | :--- |
| **Track A（空间偏移）** | 平移、水平镜像、中心 90° 旋转、步数耦合漂移、左右分屏反向 | 暗色刻度网格 + 靶环 + 坐标涟漪 | 费用审批网页 + 蓝色主按钮 + 无数字涟漪 |
| **Track B（因果解耦）** | 错排开关、语义反转弹窗、4×4 隐藏几何映射、3×3 耦合板、3×3 零对角串线滑块 | 中性编号（`SW-A` / `CTRL-1` / `A1..D4` / `Channel X`） | 智能家居灯光、macOS 系统设置、航班选座图、数据中心断路器、亮度/音量滑块 |
| **Track C（双重反常）** | 水平镜像 + 错排开关、90° 旋转 + 错排开关 | 暗色抽象开关板 | 智能家居房间灯光面板 |

<p align="center">
  <img src="./figures/fig3_ab_visual_contrast.png" width="480" alt="图 3：相同隐藏规则在 Abstract 与 Realistic 皮肤下的视觉对照" />
</p>

---

## 2. 步数检查点曲线与 48 局结果

我们在 12 项任务 × 2 种皮肤 × 2 款模型（共 48 局纯视觉真实浏览器闭环）上评测了 `DeepSeek-Flash`（基础轮 `4k` / 极限轮 `16k`）与 `GPT-6.3-Astra`（严格路径与目录盲测，基础轮 `medium` / 极限轮 `high`）。

<p align="center">
  <img src="./figures/fig1_sr_vs_step_curve.png" width="420" alt="图 1：累计成功率随归一化 Steps 检查点变化曲线" />
  <img src="./figures/fig2_task_matrix.png" width="420" alt="图 2：12 项反常 UI 任务逐关战绩三线表" />
</p>

---

## 3. 四类典型交互与失效模式

<p align="center">
  <img src="./figures/fig4_failure_patterns.png" width="480" alt="图 4：四种典型适应与失效机理示意图" />
</p>

---

## 4. 在线体验与快速复现

* **Probe #001 详情页**：https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/
* **在线试玩 14 关反常 UI 沙盒**：https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/web/
* **在线浏览 48 局逐帧回放网页**：https://jingyijun.github.io/tiny-evals/probes/001-counter-ui/showcase.html （本地打开 [showcase.html](./showcase.html)）
* **详细规范与原始记录**：[BENCHMARK_DESIGN.md](./BENCHMARK_DESIGN.md) · [EXPERIMENT_REPORT.md](./EXPERIMENT_REPORT.md)

```bash
# 1. 本地打开 14 关可玩沙盒（左侧可切换 Abstract / Realistic 与透视规则）
python3 -m http.server 8765 -d web

# 2. 零依赖验证 14 关 × 5 Seeds 的可解性（朴素先验 0% vs. 盲探求解 100%）
node eval/verify_engine.mjs

# 3. 接任意 OpenAI 兼容视觉模型跑真浏览器闭环
OPENAI_API_KEY="你的密钥" OPENAI_BASE_URL="你的接口地址" \
uv run python eval/run_eval.py \
  --agent vlm --model deepseek-flash --max-tokens 16384 --max-images 3 \
  --skins abstract,realistic --seeds 42 --save-frames

# 4. 重绘白底论文风图示与小红书头图
uv run python eval/render_post_assets.py
```
