# CounterUI-Bench 双轮 48 局实验报告（含 L3–L6 极限套件与高推理预算）

> **实验日期**：2026-12-21 ~ 2026-12-22  
> **参评模型**：`deepseek-flash`（DeepSeek 官方视觉 API） vs `gpt-6.3-astra`（本地 Codex CLI，严格路径/工作目录盲测）  
> **实验规模**：**12 个独立反常关卡（L1–L6） × 2 种 UI 逼真度皮肤（`abstract` vs `realistic`） × 2 个模型 = 48 局真实 1280×800 浏览器截屏闭环**。  
> **预算设置**：
> * **Round 1 基础套件（L1–L5，6 关）**：`deepseek-flash` (`max_tokens=4096, 2 frames`) vs `gpt-6.3-astra` (`reasoning_effort=medium, 2 frames`)
> * **Round 2 极限套件（L3–L6，6 关）**：`deepseek-flash` (**`max_tokens=16384`, 3 frames**) vs `gpt-6.3-astra` (**`reasoning_effort=high`, 3 frames**)

---

## 1. 总榜单（48 局全量汇总）

| 组别 | 模型 & UI 逼真度 | 成功率 SR | 效率 Eff | 先验陷阱率 PTR ↓ | 平均步数 ↓ | 思考截断回退 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **R1 基础 (6 关)** | DeepSeek-Flash 4k (`abstract`) | **83.3%** (5/6) | 0.64 | 22.2% | 10.5 | 6 / 63 (9.5%) |
| **R1 基础 (6 关)** | DeepSeek-Flash 4k (`realistic`) | **33.3%** (2/6) | 0.19 | 50.2% | 15.0 | 28 / 90 (31.1%) |
| **R1 基础 (6 关)** | GPT-6.3-Astra medium (`abstract`) | **100.0%** (6/6) | **1.00** | **0.0%** | **6.5** | 0 / 39 (0%) |
| **R1 基础 (6 关)** | GPT-6.3-Astra medium (`realistic`) | **83.3%** (5/6) | 0.76 | 19.4% | 8.2 | 0 / 49 (0%) |
| **R2 极限 (6 关)** | DeepSeek-Flash 16k (`abstract`) | **83.3%** (5/6) | 0.69 | 46.2% | 11.3 | 7 / 68 (10.3%) |
| **R2 极限 (6 关)** | DeepSeek-Flash 16k (`realistic`) | **16.7%** (1/6) | 0.17 | 26.8% | 18.8 | 14 / 113 (12.4%) |
| **R2 极限 (6 关)** | GPT-6.3-Astra high (`abstract`) | **100.0%** (6/6) | **0.98** | **0.0%** | **6.5** | 0 / 39 (0%) |
| **R2 极限 (6 关)** | GPT-6.3-Astra high (`realistic`) | **66.7%** (4/6) | 0.67 | 8.3% | 11.0 | 0 / 66 (0%) |
| **合计 (12 关)** | **DeepSeek-Flash ALL (`abstract`)** | **83.3%** (10/12) | **0.67** | 34.2% | 10.9 | 13 / 131 |
| **合计 (12 关)** | **DeepSeek-Flash ALL (`realistic`)** | **25.0%** (3/12, **-58.3pp**) | **0.18** | 38.5% | 16.9 | 42 / 203 |
| **合计 (12 关)** | **GPT-6.3-Astra ALL (`abstract`)** | **100.0%** (12/12) | **0.99** | **0.0%** | **6.5** | 0 / 78 |
| **合计 (12 关)** | **GPT-6.3-Astra ALL (`realistic`)** | **75.0%** (9/12, **-25.0pp**) | **0.72** | 13.9% | 9.6 | 0 / 115 |

---

## 2. Round 2 极限套件（L3–L6，高推理预算）逐关明细

| 任务 ID | 难度 & 隐藏机制 | DeepSeek 16k (`abstract`) | DeepSeek 16k (`realistic`) | GPT-6.3-Astra high (`abstract`) | GPT-6.3-Astra high (`realistic`) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `A3_rotate90` | L3 · 中心 90° 旋转 | PASS 9/20 | **FAIL 20/20** | **PASS 5/20 (0px)** | **PASS 5/20 (Eff 1.00)** |
| `A4_step_drift` | L4 · 步数耦合漂移 `22*t` | FAIL 22/22 | **FAIL 22/22** | PASS 7/22 (0px) | **PASS 5/22 (Eff 1.00)** |
| `A5_piecewise_split` | L5 · 左右分屏反向偏移 | PASS 10/18 | **FAIL 18/18** | **PASS 6/18 (Eff 1.00)** | **PASS 6/18 (Eff 1.00)** |
| `B4_coupled_lights_out` | L3 · 3×3 GF(2) 耦合逻辑 | PASS 9/18 | **PASS 5/18 (反杀!)** | **PASS 7/18 (Eff 1.00)** | **FAIL 18/18** |
| `B6_slider_crosswire` | L4 · 3×3 零对角串线矩阵 | **PASS 8/24 (Eff 1.00)** | **FAIL 24/24** | **PASS 6/24 (Eff 1.00)** | **FAIL 24/24** |
| `C3_rotate_switchboard` | L6 · 90° 旋转 + 错排开关 | **PASS 10/24 (Eff 1.00)** | **FAIL 24/24** | **PASS 8/24 (Eff 1.00)** | **PASS 8/24 (Eff 1.00)** |

---

## 3. 调高推理预算 + 极限难度后浮现的五大深层规律

1. **逼真度惩罚（Realism Penalty）在拉满推理预算后不仅没消失，反而变得更剧烈**
   * 把 `deepseek-flash` 从 4k 提到 16k 后，思考截断率从 31.1% 降到了 12.4%，但它在 Realistic 极限套件上反而暴跌至 **16.7% (1/6)**（vs Abstract **83.3% (5/6)**，落差 **-66.6pp**）。
   * 把 `gpt-6.3-astra` 从 `medium` 提到 `high` 后，它在 Abstract 保持 **12/12 (100%) 全胜不败**，但在 Realistic 极限套件上依然从 **100% 跌至 66.7%（-33.3pp）**，总平均步数从 6.5 升至 11.0。

2. **空间适应 vs 多变量因果解耦的惊人分化（GPT-6.3-Astra `high`）**
   * **空间变换近乎无敌**：哪怕去掉坐标网格、换成逼真 SaaS 审批页或 Apple Home，`gpt-6.3-astra (high)` 依然以 **100% 最优步数**横扫了 `A3` 90° 旋转（5 步）、`A4` 动态加速漂移（5 步，直接口算出下步漂移 138px）、`A5` 左右分屏反向偏移（6 步）乃至 L6 `C3` 90° 旋转+错排开关（8 步）！
   * **多变量耦合因果在逼真 UI 下直接崩盘**：`B3`（航班选座）、`B4`（CloudRack 断路器）、`B6`（macOS Display & Sound 串线滑块）这三关 Abstract 全部满分通关，切到 Realistic 后**三关全部失败（0/3）**！
   * **机理拆解**：除了逼真标签诱发的语义复发（如 B3 第 5 步直点 3D、B6 第 8/12 步以为点对比度减号会降对比度），还叠加了**“隐式视觉状态变化 vs 显式文本状态 Diff”**效应——真实 App 不会像实验室一样在状态栏打印 `Channel X [-] -> Channel Y 3->2`，当早期截图滑出 3 帧视觉窗口且 Agent 没有持久化世界模型笔记时，多变量耦合矩阵会被迅速遗忘。

3. **实锤 DeepSeek-Flash 的“System-1 视觉反射压过 System-2 深思考”**
   * 在 `A4_step_drift (abstract)` 第 16 步，`deepseek-flash` 花了 **46.7 秒**精确推导出公式 `actual = sent + (22*step+28, -55)` 并以 2px 误差命中 Target 3；结果第 17 步 Target 4 一刷新，它连深思考都没开（仅用 **0.8 秒**）就反射性直点新靶心，偏出 407px！这证明单步视觉 grounding 本能会瞬间覆写模型一秒前刚推导出的显式数学模型。

4. **逼真 UI 下的离奇视觉幻觉：“追着自己的点击涟漪满屏跑”**
   * 在 `A3_rotate90 (realistic)` 和 `A4/A5 (realistic)` 中，去掉实验室坐标网格后，`deepseek-flash` 多次把点击后出现在空白处的蓝色 OS 涟漪误认为“真正可点击的移动圆形按钮”，并把真正的蓝色 `Approve Step 1 / Confirm Step 2` 按钮当成“诱饵”，追着自己制造的蓝点满屏乱点。

5. **唯一高光反杀：`B4_coupled_lights_out (realistic)`**
   * 在 CloudRack 服务器断路器面板上，反而是 `deepseek-flash (16k)` 仅用 **5/18 步（Eff=1.00）** 快速悟出“断路器列与机架列左右镜像”规律一举通关，反超了在该关 18 步迷失的 `gpt-6.3-astra (high)`。
