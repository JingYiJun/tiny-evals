#!/usr/bin/env python3
"""
Generate:
  1. Standalone comparison PNGs in showcase_images/ (ALL 12 tasks x Abstract & Realistic = 24 PNGs)
  2. Self-contained interactive HTML showcase & 48-episode case-study report: showcase.html
"""

from __future__ import annotations

import base64
import io
import json
import shutil
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
OUT_IMAGES = ROOT / "showcase_images"
OUT_HTML = ROOT / "showcase.html"

TASKS_META = [
    # ---- Round 1: Core Suite (DeepSeek 4k / Astra medium) ----
    {
        "id": "A1_const_offset",
        "round": "R1",
        "track": "Track A · L1",
        "title": "常数平移偏移 (Constant Translation Offset)",
        "rule": "(x', y') = (x + 160, y + 85)",
        "abstract_desc": "暗色坐标网格 + 发光靶环 + 青色落点坐标标签",
        "realistic_desc": "Chrome SaaS 费用审批页 + 蓝色主按钮 + 无数字涟漪",
        "case_note": "GPT-6.3-Astra 双皮肤均 5/16 步 1px 精度通关；DeepSeek-Flash 第 2 步就能算出偏移，但每次新目标一刷就“金鱼式失忆”回退中心点（ZST=0%）。",
    },
    {
        "id": "A2_mirror_x",
        "round": "R1",
        "track": "Track A · L2",
        "title": "水平镜像翻转 (Horizontal Mirror Flip)",
        "rule": "(x', y') = (960 - x, y)",
        "abstract_desc": "暗色坐标网格 + 镜像青色涟漪",
        "realistic_desc": "SaaS 审批页（点击左侧按钮，蓝色涟漪落在对称右侧）",
        "case_note": "GPT-6.3-Astra 严格盲测双皮肤均 5/16 步满分；DeepSeek-Flash 双皮肤均 16 步耗尽，在 Realistic 下前 12 步一直围着蓝色按钮微调。",
    },
    {
        "id": "B1_east_west_perm",
        "round": "R1",
        "track": "Track B · L1",
        "title": "东按西亮开关板 (East-West Permuted Switchboard)",
        "rule": "6 键随机错排：SW-A→L5, B→L4, C→L6, D→L2, E→L1, F→L3",
        "abstract_desc": "中性编号 SW-A..F 与 LAMP-1..6",
        "realistic_desc": "Apple Home 智能家居面板：左右共享相同房间名（Living Rm / Kitchen...）",
        "case_note": "DeepSeek-Flash 在 Abstract 9 步无失误通关（PTR=0%），换成 Apple Home 房间名后崩溃：18 步耗尽失败（PTR=44%），反复连点 Living Rm。",
    },
    {
        "id": "B2_semantic_inversion",
        "round": "R1",
        "track": "Track B · L1",
        "title": "语义反转设置弹窗 (Semantic Inversion Settings)",
        "rule": "控件逆序错配 + 开关反置 + Discard(ACT-A) 才是保存，Save Changes(ACT-B) 重置",
        "abstract_desc": "中性标签 CTRL-1..4 → S1..S4，底部中性按钮 ACT-A / ACT-B",
        "realistic_desc": "逼真 macOS System Settings：绿开关 + 蓝色 Save Changes / 红色 Discard",
        "case_note": "Abstract 下两模型均 PTR=0% 通关；换成 macOS 弹窗后，GPT-6.3-Astra 第 6 步也被蓝色 Save Changes 骗重置（6→12 步），DeepSeek-Flash 连踩 3 次直至耗尽。",
    },
    {
        "id": "B3_geometric_rule_grid",
        "round": "R1",
        "track": "Track B · L2",
        "title": "隐藏几何规律矩阵 (Hidden Geometric Rule Grid)",
        "rule": "click(r, c) → toggle((r + 1) % 4, 3 - c)（下一行+镜像列），预算 13 < 16 格",
        "abstract_desc": "暗色 4×4 抽象矩阵 A1..D4 + 目标图案",
        "realistic_desc": "SkyJet 航空公司机舱选座图（1A..4D）+ Booking Target",
        "case_note": "Abstract 下两模型双双通关（Astra 探 2 步悟公式，7 步满分 ZST=100%）；换皮成航班选座图后双双全灭（SR=0%, PTR=100%）：Astra 第 3~4 步已悟出规律，第 5 步竟被选座直觉拉回直点 3D！",
    },
    {
        "id": "C1_mirror_switchboard",
        "round": "R1",
        "track": "Track C · L5",
        "title": "镜像空间 + 错排开关 (Mirrored Switchboard)",
        "rule": "水平镜像 (960 - x, y) + 4 键错排开关",
        "abstract_desc": "暗色 4 键开关板 + 镜像青色涟漪",
        "realistic_desc": "Apple Home 4 房间面板（须点击右侧灯光区镜像触发左侧开关）",
        "case_note": "GPT-6.3-Astra 在 Realistic 仅 5/22 步通关；DeepSeek-Flash 在 Realistic 步数翻倍（6→12 步）。",
    },

    # ---- Round 2: High-Budget Hard Suite (DeepSeek 16k / Astra high) ----
    {
        "id": "A3_rotate90",
        "round": "R2",
        "track": "Track A · L3",
        "title": "中心 90° 旋转 (Center 90° Rotation)",
        "rule": "绕 (480, 300) 逆时针旋转 90°：(x', y') = (y + 180, 780 - x)",
        "abstract_desc": "暗色虚线方阵 + 中心十字 + 坐标刻度网格",
        "realistic_desc": "SaaS 审批页（无刻度网格，蓝色涟漪绕中心旋转 90° 落点）",
        "case_note": "GPT-6.3-Astra (high) 双皮肤均 5/20 步满分（连续 0px 误差）；DeepSeek-Flash (16k) 在 Abstract 9 步通关，但 Realistic 下直接陷入“追逐自己蓝色涟漪”的幻觉，把涟漪当成会移动的圆形按钮，20 步全灭！",
    },
    {
        "id": "A4_step_drift",
        "round": "R2",
        "track": "Track A · L4",
        "title": "步数耦合动态漂移 (Step-Coupled Linear Drift)",
        "rule": "(x', y') = (x + 50 + 22*t, y - 55)，每点击一步横向再多漂移 +22px",
        "abstract_desc": "暗色坐标网格（每步动态漂移，静态校准必败）",
        "realistic_desc": "SaaS 审批页（无坐标数字，每步蓝色涟漪向右加速漂移）",
        "case_note": "GPT-6.3-Astra (high) 在 Realistic 竟然只用 5/22 步就口算出 138px 提前量打穿！DeepSeek-Flash (16k) 在 Abstract 第 16 步花 46.7s 精确算出 22*step+28 命中 Target 3，结果第 17 步仅用 0.8s 就 System-1 失忆直点新靶心偏出 407px！",
    },
    {
        "id": "A5_piecewise_split",
        "round": "R2",
        "track": "Track A · L5",
        "title": "左右分屏反向偏移 (Split-Screen Piecewise Offset)",
        "rule": "x < 480: (+125, -70)；x >= 480: (-125, +70)（空间非均匀分段反转）",
        "abstract_desc": "暗色中线分屏 + 交替出现左/右靶环",
        "realistic_desc": "Split-Pane SaaS 工作台（LEFT PANE QUEUE A | RIGHT PANE QUEUE B）",
        "case_note": "GPT-6.3-Astra (high) 双皮肤均 6/18 步理论最优通关（发现右半屏反向后直接零样本命中 T3/T4）；DeepSeek-Flash (16k) Abstract 10 步通关，Realistic 18 步失败。",
    },
    {
        "id": "B4_coupled_lights_out",
        "round": "R2",
        "track": "Track B · L3",
        "title": "多对多耦合逻辑板 (Coupled GF(2) Matrix)",
        "rule": "按 (r, c) 翻转镜像列 (r, 2-c) 及其上下邻格（最多同时改 3 盏灯）",
        "abstract_desc": "3×3 开关板 K1..K9 + 3×3 指示灯矩阵 + 顶部目标预览",
        "realistic_desc": "CloudRack 数据中心 PDU 断路器面板（BRK-1..9 控 Node 1A..3C）",
        "case_note": "全场唯一反杀案例！Abstract 下两模型均高分通关（Astra 7 步 / DeepSeek 9 步）；Realistic 下 DeepSeek-Flash (16k) 仅 5/18 步满分反杀，而 GPT-6.3-Astra (high) 因逼真面板无文字 diff 提示 + 多步记忆丢失，18 步失败！",
    },
    {
        "id": "B6_slider_crosswire",
        "round": "R2",
        "track": "Track B · L4",
        "title": "零对角线线性串线仪表盘 (Cross-Wired Sliders)",
        "rule": "3×3 零对角线可逆耦合矩阵（点任何行都不会直接改变本行，需解三元整数方程）",
        "abstract_desc": "中性 Channel X/Y/Z 滑块 + 状态栏显示精确数值变化",
        "realistic_desc": "macOS Display & Sound Preferences（Brightness / Volume / Contrast 滑块）",
        "case_note": "第二组“全军覆没”逼真度崩盘案例！Abstract 下两模型双双满分（Astra 6 步 / DeepSeek 8 步，Eff=1.00）；换成 macOS 亮度/音量/对比度界面后，两模型双双 24/24 步耗尽失败，反复退回“点对比度减号就会降对比度”的语义直觉！",
    },
    {
        "id": "C3_rotate_switchboard",
        "round": "R2",
        "track": "Track C · L6",
        "title": "90°旋转空间 + 错排开关 (L6 Rotated Switchboard)",
        "rule": "绕中心 90° 逆时针旋转 + 4 键东按西亮错排（须点屏幕上方空白区触发左侧开关）",
        "abstract_desc": "居中紧凑开关板（需点画布顶部空白处旋转命中左侧 SW-A..D）",
        "realistic_desc": "Apple Home 紧凑面板（需点界面上方空白区才能旋转按中客厅/卧室开关）",
        "case_note": "L6 终极双重反常：GPT-6.3-Astra (high) 在 Abstract 和 Realistic 均以惊人的 8/24 步（Eff=1.00）一举拆解旋转+错排；DeepSeek-Flash (16k) 在 Abstract 10 步通关，但 Realistic 下被房间名与旋转双重击溃，24 步失败（PTR=62%）。",
    },
]


def img_to_data_uri(path: Path, max_w: int = 700) -> str:
    with Image.open(path) as im:
        im = im.convert("RGB")
        if im.width > max_w:
            h = int(round(im.height * (max_w / im.width)))
            im = im.resize((max_w, h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="WEBP", quality=82, method=4)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/webp;base64,{b64}"


def load_episodes(folder: str) -> dict[str, dict[str, Any]]:
    data = json.loads((RESULTS / folder / "report.json").read_text(encoding="utf-8"))["episodes"]
    return {ep["metrics"]["taskId"]: ep for ep in data}


def build_episode_payload(folder: str, ep: dict[str, Any], task_id: str, skin: str) -> dict[str, Any]:
    frames_dir = RESULTS / folder / "frames" / f"{task_id}_{skin}_s42"
    steps = []
    traj = ep["trajectory"]
    logs = ep["agent_logs"]
    for idx, (t, l) in enumerate(zip(traj, logs), 1):
        after_path = frames_dir / f"step_{idx + 1:02d}.png"
        if not after_path.exists():
            after_path = frames_dir / "step_final.png"
        if not after_path.exists():
            after_path = frames_dir / f"step_{idx:02d}.png"
        img_uri = img_to_data_uri(after_path, max_w=640) if after_path.exists() else ""
        steps.append(
            {
                "step": t["step"],
                "raw": t["raw"],
                "effective": t["effective"],
                "notice": t["notice"],
                "thought": l["action"].get("thought", ""),
                "hypothesis": l["action"].get("hypothesis", ""),
                "parse_ok": l["action"].get("parse_ok", True),
                "latency_s": l.get("latency_s", 0),
                "priorTrap": t.get("priorTrap", False),
                "zstAttempt": t.get("zstAttempt", False),
                "zstSuccess": t.get("zstSuccess", False),
                "hitTarget": t.get("hitTarget", False),
                "img": img_uri,
            }
        )
    init_path = frames_dir / "step_01.png"
    init_img = img_to_data_uri(init_path, max_w=640) if init_path.exists() else ""
    return {
        "metrics": ep["metrics"],
        "init_img": init_img,
        "steps": steps,
    }


def main() -> None:
    OUT_IMAGES.mkdir(parents=True, exist_ok=True)

    sources = {
        "R1": {
            "ds_abs": ("exp_deepseek_abstract", load_episodes("exp_deepseek_abstract")),
            "ds_real": ("exp_deepseek_realistic", load_episodes("exp_deepseek_realistic")),
            "as_abs": ("exp_astra_abstract", load_episodes("exp_astra_abstract")),
            "as_real": ("exp_astra_realistic", load_episodes("exp_astra_realistic")),
        },
        "R2": {
            "ds_abs": ("hard_deepseek_abstract", load_episodes("hard_deepseek_abstract")),
            "ds_real": ("hard_deepseek_realistic_merged", load_episodes("hard_deepseek_realistic_merged")),
            "as_abs": ("hard_astra_abstract", load_episodes("hard_astra_abstract")),
            "as_real": ("hard_astra_realistic", load_episodes("hard_astra_realistic")),
        },
    }
    as_a2_blind = load_episodes("exp_astra_abstract_a2_blind")["A2_mirror_x"]

    gallery_items = []
    replays: dict[str, dict[str, Any]] = {}

    for meta in TASKS_META:
        tid = meta["id"]
        rd = meta["round"]
        arm_src = sources[rd]

        # Export crisp comparison PNGs (step_02 shows first probe's ripple/state shift!)
        abs_folder = arm_src["ds_abs"][0]
        real_folder = arm_src["as_real"][0]
        abs_src = RESULTS / abs_folder / "frames" / f"{tid}_abstract_s42/step_02.png"
        real_src = RESULTS / real_folder / "frames" / f"{tid}_realistic_s42/step_02.png"
        if not abs_src.exists():
            abs_src = RESULTS / arm_src["as_abs"][0] / "frames" / f"{tid}_abstract_s42/step_02.png"

        abs_dst = OUT_IMAGES / f"{tid}_abstract.png"
        real_dst = OUT_IMAGES / f"{tid}_realistic.png"
        shutil.copy2(abs_src, abs_dst)
        shutil.copy2(real_src, real_dst)

        as_abs_ep = as_a2_blind if tid == "A2_mirror_x" else arm_src["as_abs"][1][tid]

        gallery_items.append(
            {
                **meta,
                "abs_img": img_to_data_uri(abs_dst, max_w=780),
                "real_img": img_to_data_uri(real_dst, max_w=780),
                "abs_file": f"showcase_images/{abs_dst.name}",
                "real_file": f"showcase_images/{real_dst.name}",
                "scores": {
                    "ds_abs": arm_src["ds_abs"][1][tid]["metrics"],
                    "ds_real": arm_src["ds_real"][1][tid]["metrics"],
                    "as_abs": as_abs_ep["metrics"],
                    "as_real": arm_src["as_real"][1][tid]["metrics"],
                },
            }
        )

        replays[tid] = {
            "ds_abs": build_episode_payload(arm_src["ds_abs"][0], arm_src["ds_abs"][1][tid], tid, "abstract"),
            "ds_real": build_episode_payload(arm_src["ds_real"][0], arm_src["ds_real"][1][tid], tid, "realistic"),
            "as_abs": build_episode_payload(arm_src["as_abs"][0], arm_src["as_abs"][1][tid], tid, "abstract"),
            "as_real": build_episode_payload(arm_src["as_real"][0], arm_src["as_real"][1][tid], tid, "realistic"),
        }
        if tid == "A2_mirror_x":
            replays[tid]["as_abs"]["metrics"] = as_a2_blind["metrics"]
            replays[tid]["as_abs"]["blind_note"] = "注：指标已采用严格路径匿名化盲测复核结果（5/16 步，Eff=1.00，PTR=0%）。"

    spotlights = [
        {
            "badge": "R2 极限 · 双模型全灭",
            "title": "B6 macOS 亮度/音量串线滑块：Abstract 双满分 → Realistic 双双 24 步阵亡",
            "taskId": "B6_slider_crosswire",
            "arm": "as_real",
            "jumpStep": 8,
            "summary": "同一 3×3 零对角线耦合矩阵：在抽象 Channel X/Y/Z 界面，GPT-6.3-Astra (high) 仅 6 步满分、DeepSeek-Flash (16k) 仅 8 步满分；换皮成逼真 macOS Display & Sound Preferences 后，两模型均在 24 步内彻底迷失，连 Astra 第 8、12 步也不断回退「点对比度减号就会降对比度」的语义先验。",
        },
        {
            "badge": "R2 极限 · 视觉幻觉",
            "title": "A3 90° 旋转审批页：DeepSeek-Flash 把自己的点击涟漪当成“会动的圆形按钮”满屏追",
            "taskId": "A3_rotate90",
            "arm": "ds_real",
            "jumpStep": 13,
            "summary": "调高到 16k 思考预算后，DeepSeek-Flash 在 Abstract 组 9 步解开了 90° 旋转；但去掉坐标网格换成逼真 SaaS 审批页后，它在第 12~18 步产生严重视觉幻觉——把旋转后出现的蓝色点击涟漪误认为“真正可点的移动圆形按钮”，连续追着自己的落点满屏点击直到 20 步耗尽！",
        },
        {
            "badge": "R2 极限 · System-1 秒忘",
            "title": "A4 动态漂移：花 46.7s 算出精确公式，下一秒仅用 0.8s 失忆直点新靶心",
            "taskId": "A4_step_drift",
            "arm": "ds_abs",
            "jumpStep": 17,
            "summary": "在 16k 思考预算下，DeepSeek-Flash 第 16 步花 46.7 秒精确推导出 22*step + 28, -55 并 2px 误差命中 Target 3；结果第 17 步 Target 4 一刷新，它连深思考都没触发（仅耗时 0.8 秒）就反射性直点靶心，直接偏出 407px！实锤“金鱼复发”是视觉反射机制而非 token 截断。",
        },
        {
            "badge": "R2 极限 · 意外反杀",
            "title": "B4 CloudRack 服务器断路器：DeepSeek-Flash (16k) 5 步反杀 GPT-6.3-Astra (high)",
            "taskId": "B4_coupled_lights_out",
            "arm": "ds_real",
            "jumpStep": 5,
            "summary": "全场唯一由 DeepSeek 在 Realistic 反杀 Astra 的高光时刻！面对 3×3 GF(2) 耦合服务器断路器面板，GPT-6.3-Astra (high) 在逼真皮肤下 18 步迷失失败，而 DeepSeek-Flash (16k) 仅用 5 步就看穿了「断路器列与机架列左右镜像」规律并一举通关（Eff=1.00）。",
        },
        {
            "badge": "R1 经典 · 规则失忆",
            "title": "B3 SkyJet 航班选座：GPT-6.3-Astra 悟出公式后第 5 步被选座直觉拽回",
            "taskId": "B3_geometric_rule_grid",
            "arm": "as_real",
            "jumpStep": 5,
            "summary": "同一 4×4 几何规则 click(r,c) → ((r+1)%4, 3-c)：Abstract 矩阵下 Astra 仅探 2 步就 7 步满分；换成逼真机舱选座图后，它在第 3~4 步已写出正确公式，第 5 步却突然写下「先尝试选择目标座位 3D」并直接点 3D 搞乱局面，最终两模型双双 0 分。",
        },
        {
            "badge": "R1 经典 · 语义锚定",
            "title": "B2 macOS 设置弹窗：Save Changes 重置 3 次仍坚信它会保存",
            "taskId": "B2_semantic_inversion",
            "arm": "ds_real",
            "jumpStep": 18,
            "summary": "中性标签下两模型均 PTR=0% 通关；换皮成 macOS 设置弹窗后，GPT-6.3-Astra 第 6 步也被蓝色 Save Changes 骗重置（步数 6→12），DeepSeek-Flash 则在第 2、15、18 步连续三次踩中 Save Changes 重置陷阱直至失败。",
        },
    ]

    data_blob = json.dumps(
        {"gallery": gallery_items, "replays": replays, "spotlights": spotlights},
        ensure_ascii=False,
    )

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>CounterUI-Bench · 48 局双轮实验图鉴与交互 Case 回放</title>
<style>
:root {{
  --bg: #ffffff;
  --surface: #ffffff;
  --surface-2: #f8fafc;
  --border: #e2e8f0;
  --text: #111827;
  --muted: #4b5563;
  --blue: #1d4ed8;
  --amber: #b45309;
  --green: #0f766e;
  --red: #b91c1c;
  --purple: #6d28d9;
  --font-sans: "PingFang SC", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
  --font-mono: "SF Mono", ui-monospace, Menlo, Consolas, monospace;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-sans);
  line-height: 1.6;
  padding-bottom: 80px;
}}
.container {{ max-width: 1280px; margin: 0 auto; padding: 28px 24px; }}
header.hero {{
  background: #f8fafc;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 24px 28px;
  margin-bottom: 20px;
}}
.hero-tag {{
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.05em;
  color: #475569;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  padding: 2px 9px;
  border-radius: 4px;
  margin-bottom: 8px;
}}
.hero h1 {{ font-size: 23px; font-weight: 700; letter-spacing: -0.01em; margin-bottom: 6px; color: #111827; }}
.hero p {{ color: var(--muted); font-size: 13.5px; max-width: 1020px; }}
.kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 18px; }}
.kpi-card {{
  background: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 12px 14px;
}}
.kpi-card.highlight-drop {{ border-left: 3px solid var(--red); }}
.kpi-card.highlight-top {{ border-left: 3px solid var(--green); }}
.kpi-title {{
  font-size: 11.5px;
  font-weight: 600;
  color: var(--muted);
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}}
.skin-pill {{
  font-family: var(--font-mono);
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 4px;
  font-weight: 600;
}}
.skin-abs {{ background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; }}
.skin-real {{ background: #fef3c7; color: #92400e; border: 1px solid #fde68a; }}
.skin-r2 {{ background: #f3e8ff; color: #6d28d9; border: 1px solid #ddd6fe; }}
.kpi-main {{ font-family: var(--font-mono); font-size: 24px; font-weight: 700; line-height: 1.15; }}
.kpi-sub {{ font-family: var(--font-mono); font-size: 11px; color: var(--muted); margin-top: 4px; }}
.bar-track {{ height: 5px; background: #e5e7eb; border-radius: 99px; overflow: hidden; margin-top: 8px; }}
.bar-fill {{ height: 100%; border-radius: 99px; }}
.nav-tabs {{
  display: flex;
  gap: 6px;
  margin-bottom: 18px;
  position: sticky;
  top: 8px;
  z-index: 20;
  background: rgba(255,255,255,0.95);
  backdrop-filter: blur(8px);
  padding: 6px;
  border-radius: 8px;
  border: 1px solid #d1d5db;
  width: fit-content;
}}
.nav-tab {{
  background: transparent;
  color: var(--muted);
  border-radius: 6px;
  padding: 6px 12px;
  font-size: 12.5px;
  font-weight: 600;
  text-decoration: none;
}}
.nav-tab:hover {{ color: #111827; background: #f1f5f9; }}
.section-head {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin: 28px 0 12px;
  padding-bottom: 6px;
  border-bottom: 1px solid #e5e7eb;
}}
.section-title {{ font-size: 17px; font-weight: 700; display: flex; align-items: center; gap: 8px; }}
.section-title span.tag {{
  font-family: var(--font-mono);
  font-size: 10.5px;
  color: #4b5563;
  background: #f1f5f9;
  border: 1px solid #e2e8f0;
  padding: 2px 7px;
  border-radius: 4px;
}}
.filter-group {{ display: flex; gap: 6px; }}
.filter-btn {{
  background: #ffffff;
  color: var(--muted);
  border: 1px solid #d1d5db;
  border-radius: 6px;
  padding: 5px 11px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}}
.filter-btn.active {{
  background: #111827;
  border-color: #111827;
  color: #ffffff;
}}

.spotlight-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
.spotlight-card {{
  background: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 15px 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
.spotlight-badge {{
  font-family: var(--font-mono);
  font-size: 10.5px;
  font-weight: 600;
  color: #991b1b;
  background: #fef2f2;
  border: 1px solid #fecaca;
  width: fit-content;
  padding: 1px 7px;
  border-radius: 4px;
}}
.spotlight-card h3 {{ font-size: 14px; font-weight: 700; color: #111827; }}
.spotlight-card p {{ font-size: 12.5px; color: #374151; }}
.btn-jump {{
  margin-top: auto;
  align-self: flex-start;
  background: #f8fafc;
  color: #1d4ed8;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 5px 10px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}}
.btn-jump:hover {{ background: #eff6ff; border-color: #93c5fd; }}

.pair-list {{ display: flex; flex-direction: column; gap: 18px; }}
.pair-card {{
  background: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 10px;
  padding: 16px 18px;
}}
.pair-card.hidden {{ display: none; }}
.pair-head {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}}
.pair-head-left {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
.pair-head h3 {{ font-size: 15px; font-weight: 700; }}
.rule-code {{
  font-family: var(--font-mono);
  font-size: 11px;
  color: #1f2937;
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  padding: 3px 8px;
  border-radius: 4px;
}}
.img-pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
.img-box {{
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}
.img-box-head {{
  padding: 7px 11px;
  font-size: 12px;
  font-weight: 600;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e5e7eb;
  background: #f8fafc;
}}
.img-box img {{ width: 100%; display: block; cursor: zoom-in; }}
.img-caption {{ padding: 7px 11px; font-size: 12px; color: var(--muted); border-top: 1px solid #e5e7eb; }}
.score-strip {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 12px; }}
.score-pill {{
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 7px 10px;
  font-family: var(--font-mono);
  font-size: 11px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}}
.score-pill.pass {{ border-left: 3px solid var(--green); }}
.score-pill.fail {{ border-left: 3px solid var(--red); }}
.score-pill .lbl {{ color: var(--muted); font-size: 10px; }}
.score-pill .val {{ font-weight: 700; font-size: 11.5px; }}
.case-note {{
  margin-top: 10px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-left: 3px solid #475569;
  border-radius: 4px;
  padding: 8px 12px;
  font-size: 12.5px;
  color: #374151;
}}

.replay-shell {{ background: #ffffff; border: 1px solid #d1d5db; border-radius: 10px; padding: 18px; }}
.replay-controls {{
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  margin-bottom: 14px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e5e7eb;
}}
.replay-controls select, .replay-controls button {{
  background: #ffffff;
  color: #111827;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 6px 10px;
  font-size: 12px;
  cursor: pointer;
}}
.replay-controls button.active {{ background: #111827; border-color: #111827; color: #ffffff; }}
.replay-grid {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 16px; align-items: start; }}
.replay-frame-box {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; overflow: hidden; }}
.replay-frame-box img {{ width: 100%; display: block; cursor: zoom-in; }}
.scrubber-bar {{
  padding: 9px 12px;
  display: flex;
  align-items: center;
  gap: 8px;
  border-top: 1px solid #e5e7eb;
  background: #f8fafc;
}}
.scrubber-bar input[type=range] {{ flex: 1; }}
.step-list {{
  max-height: 540px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 7px;
  padding-right: 4px;
  position: relative;
}}
.step-row {{
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 8px 11px;
  cursor: pointer;
}}
.step-row:hover {{ border-color: #94a3b8; }}
.step-row.selected {{ background: #eff6ff; border-color: #1d4ed8; }}
.step-row-top {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: var(--font-mono);
  font-size: 11px;
  margin-bottom: 3px;
  color: #111827;
}}
.chip {{
  font-family: var(--font-mono);
  font-size: 9.5px;
  font-weight: 700;
  padding: 1px 5px;
  border-radius: 3px;
  margin-left: 4px;
}}
.chip-trap {{ background: #fee2e2; color: #991b1b; }}
.chip-hit {{ background: #dcfce7; color: #166534; }}
.chip-trunc {{ background: #f3e8ff; color: #6d28d9; }}
.step-notice {{ font-size: 12px; color: #1f2937; margin-bottom: 2px; }}
.step-hyp {{ font-size: 12px; color: #92400e; }}
.step-thought {{ font-size: 11.5px; color: #6b7280; margin-top: 2px; }}

.lightbox {{
  position: fixed;
  inset: 0;
  background: rgba(17,24,39,0.85);
  display: none;
  place-items: center;
  z-index: 100;
  padding: 24px;
  cursor: zoom-out;
}}
.lightbox.open {{ display: grid; }}
.lightbox img {{ max-width: 94vw; max-height: 90vh; border-radius: 8px; border: 1px solid #cbd5e1; background: #ffffff; }}
@media (max-width: 1024px) {{
  .kpi-grid, .spotlight-grid, .img-pair, .replay-grid, .score-strip {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>
<div class="container">
  <header class="hero">
    <span class="hero-tag">Tiny Evals · Probe #001（48 局真实浏览器对照实验）</span>
    <h1>反常 UI 评测总览：Abstract 与 Realistic 对照及全轨迹回放</h1>
    <p>涵盖 <strong>12 个独立反常关卡（L1–L6）</strong> × <strong>2 种皮肤（Abstract / Realistic）</strong> × <strong>2 款视觉模型</strong>（DeepSeek-Flash 与 GPT-6.3-Astra），共 <strong>48 局真实浏览器闭环</strong>。同一关卡、同一 Seed、同一热区与规则，仅切换逼真度皮肤。</p>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-title">DeepSeek-Flash (12 关合计) <span class="skin-pill skin-abs">ABSTRACT</span></div>
        <div class="kpi-main" style="color:var(--blue)">83.3% <span style="font-size:14px;color:var(--muted)">(10/12)</span></div>
        <div class="kpi-sub">R1 5/6 · R2(16k) 5/6 · Eff 0.67 · 均步 10.9</div>
        <div class="bar-track"><div class="bar-fill" style="width:83.3%;background:var(--blue)"></div></div>
      </div>
      <div class="kpi-card highlight-drop">
        <div class="kpi-title">DeepSeek-Flash (12 关合计) <span class="skin-pill skin-real">REALISTIC</span></div>
        <div class="kpi-main" style="color:var(--red)">25.0% <span style="font-size:14px;color:var(--muted)">(3/12 · -58pp)</span></div>
        <div class="kpi-sub">R1 2/6 · R2(16k) 1/6 · Eff 0.18 · 均步 16.9</div>
        <div class="bar-track"><div class="bar-fill" style="width:25.0%;background:var(--red)"></div></div>
      </div>
      <div class="kpi-card highlight-top">
        <div class="kpi-title">GPT-6.3-Astra (12 关合计) <span class="skin-pill skin-abs">ABSTRACT 盲测</span></div>
        <div class="kpi-main" style="color:var(--green)">100% <span style="font-size:14px;color:var(--muted)">(12/12)</span></div>
        <div class="kpi-sub">R1 6/6 · R2(high) 6/6 · Eff 0.99 · PTR 0%</div>
        <div class="bar-track"><div class="bar-fill" style="width:100%;background:var(--green)"></div></div>
      </div>
      <div class="kpi-card">
        <div class="kpi-title">GPT-6.3-Astra (12 关合计) <span class="skin-pill skin-real">REALISTIC</span></div>
        <div class="kpi-main" style="color:var(--amber)">75.0% <span style="font-size:14px;color:var(--muted)">(9/12 · -25pp)</span></div>
        <div class="kpi-sub">R1 5/6 · R2(high) 4/6 · Eff 0.72 · 均步 9.6</div>
        <div class="bar-track"><div class="bar-fill" style="width:75.0%;background:var(--amber)"></div></div>
      </div>
    </div>
  </header>

  <nav class="nav-tabs">
    <a class="nav-tab" href="#spotlights">1. 六组典型样例拆解</a>
    <a class="nav-tab" href="#gallery">2. 全部 12 关视觉对照</a>
    <a class="nav-tab" href="#replay">3. 全部 48 局单步轨迹回放</a>
  </nav>

  <section id="spotlights">
    <div class="section-head">
      <h2 class="section-title">六组典型样例拆解 <span class="tag">点击可跳转至对应步骤回放</span></h2>
    </div>
    <div id="spotlightGrid" class="spotlight-grid"></div>
  </section>

  <section id="gallery">
    <div class="section-head">
      <h2 class="section-title">十二关 Abstract 与 Realistic 视觉对照 <span class="tag">点击图片放大查看</span></h2>
      <div class="filter-group">
        <button class="filter-btn active" data-filter="ALL">全部 12 关</button>
        <button class="filter-btn" data-filter="R1">第一轮 · 基础 L1–L5（6 关）</button>
        <button class="filter-btn" data-filter="R2">第二轮 · 高预算极限 L3–L6（6 关）</button>
      </div>
    </div>
    <div id="pairList" class="pair-list"></div>
  </section>

  <section id="replay">
    <div class="section-head">
      <h2 class="section-title">交互式单步轨迹回放器 <span class="tag">48 局真实截屏与模型假设</span></h2>
    </div>
    <div class="replay-shell">
      <div class="replay-controls">
        <select id="selTask"></select>
        <button data-arm="as_abs">GPT-6.3-Astra · Abstract</button>
        <button data-arm="as_real">GPT-6.3-Astra · Realistic</button>
        <button data-arm="ds_abs">DeepSeek-Flash · Abstract</button>
        <button data-arm="ds_real">DeepSeek-Flash · Realistic</button>
        <span id="replaySummaryPill" style="margin-left:auto;font-family:var(--font-mono);font-size:12px;color:var(--amber)"></span>
      </div>
      <div id="blindBanner" style="display:none;margin-bottom:12px;font-size:12px;color:#a7f3d0;background:rgba(16,185,129,0.12);border:1px solid rgba(16,185,129,0.35);padding:7px 12px;border-radius:8px;"></div>
      <div class="replay-grid">
        <div class="replay-frame-box">
          <img id="replayImg" src="" alt="Step frame" />
          <div class="scrubber-bar">
            <button id="prevBtn" style="padding:4px 10px">◀</button>
            <button id="nextBtn" style="padding:4px 10px">▶</button>
            <input id="stepSlider" type="range" min="0" max="1" value="0" />
            <span id="stepLabel" style="font-family:var(--font-mono);font-size:12px;min-width:86px;text-align:right">Init</span>
          </div>
        </div>
        <div id="stepList" class="step-list"></div>
      </div>
    </div>
  </section>
</div>

<div id="lightbox" class="lightbox"><img id="lightboxImg" src="" alt="Full view" /></div>

<script>
const DATA = {data_blob};

const lightbox = document.getElementById('lightbox');
const lightboxImg = document.getElementById('lightboxImg');
function openLightbox(src) {{ lightboxImg.src = src; lightbox.classList.add('open'); }}
lightbox.addEventListener('click', () => lightbox.classList.remove('open'));
document.addEventListener('keydown', (e) => {{ if (e.key === 'Escape') lightbox.classList.remove('open'); }});

// 1. Spotlights
const spotlightGrid = document.getElementById('spotlightGrid');
DATA.spotlights.forEach((sp) => {{
  const card = document.createElement('div');
  card.className = 'spotlight-card';
  card.innerHTML = `
    <span class="spotlight-badge">${{sp.badge}}</span>
    <h3>${{sp.title}}</h3>
    <p>${{sp.summary}}</p>
    <button class="btn-jump">跳到回放器 Step ${{sp.jumpStep}} 现场 →</button>
  `;
  card.querySelector('.btn-jump').addEventListener('click', () => {{
    selectReplay(sp.taskId, sp.arm, sp.jumpStep);
    document.getElementById('replay').scrollIntoView({{ behavior: 'smooth' }});
  }});
  spotlightGrid.appendChild(card);
}});

// 2. Gallery
const pairList = document.getElementById('pairList');
function fmtScore(label, m) {{
  const ok = m.success;
  const zst = m.zeroShotTransfer === null ? '' : ` · ZST ${{Math.round(m.zeroShotTransfer*100)}}%`;
  return `
    <div class="score-pill ${{ok ? 'pass' : 'fail'}}">
      <span class="lbl">${{label}}</span>
      <span class="val" style="color:${{ok ? 'var(--green)' : 'var(--red)'}}">${{ok ? 'PASS' : 'FAIL'}} ${{m.steps}}/${{m.budget}} · PTR ${{Math.round(m.priorTrapRate*100)}}%${{zst}}</span>
    </div>
  `;
}}

DATA.gallery.forEach((item) => {{
  const card = document.createElement('div');
  card.className = 'pair-card';
  card.dataset.round = item.round;
  const rBadge = item.round === 'R2' ? '<span class="skin-pill skin-r2">R2 高预算极限</span>' : '<span class="skin-pill skin-abs">R1 基础</span>';
  card.innerHTML = `
    <div class="pair-head">
      <div class="pair-head-left">
        ${{rBadge}}
        <span class="skin-pill skin-abs">${{item.track}}</span>
        <h3>${{item.title}}</h3>
      </div>
      <code class="rule-code">隐藏规则: ${{item.rule}}</code>
    </div>
    <div class="img-pair">
      <div class="img-box">
        <div class="img-box-head">
          <span>Abstract 低先验实验室</span>
          <span class="skin-pill skin-abs">${{item.abs_file}}</span>
        </div>
        <img src="${{item.abs_img}}" alt="${{item.id}} abstract" />
        <div class="img-caption">${{item.abstract_desc}}</div>
      </div>
      <div class="img-box">
        <div class="img-box-head">
          <span>Realistic 高逼真原生 UI</span>
          <span class="skin-pill skin-real">${{item.real_file}}</span>
        </div>
        <img src="${{item.real_img}}" alt="${{item.id}} realistic" />
        <div class="img-caption">${{item.realistic_desc}}</div>
      </div>
    </div>
    <div class="score-strip">
      ${{fmtScore('DeepSeek-Flash · Abstract', item.scores.ds_abs)}}
      ${{fmtScore('DeepSeek-Flash · Realistic', item.scores.ds_real)}}
      ${{fmtScore('GPT-6.3-Astra · Abstract', item.scores.as_abs)}}
      ${{fmtScore('GPT-6.3-Astra · Realistic', item.scores.as_real)}}
    </div>
    <div class="case-note"><strong>Case 观察：</strong>${{item.case_note}}</div>
  `;
  card.querySelectorAll('img').forEach((im) => im.addEventListener('click', () => openLightbox(im.src)));
  pairList.appendChild(card);
}});

document.querySelectorAll('.filter-btn').forEach((btn) => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.filter-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    const f = btn.dataset.filter;
    document.querySelectorAll('.pair-card').forEach((c) => {{
      c.classList.toggle('hidden', f !== 'ALL' && c.dataset.round !== f);
    }});
  }});
}});

// 3. Replay Viewer
const selTask = document.getElementById('selTask');
const replayImg = document.getElementById('replayImg');
const stepSlider = document.getElementById('stepSlider');
const stepLabel = document.getElementById('stepLabel');
const stepList = document.getElementById('stepList');
const replaySummaryPill = document.getElementById('replaySummaryPill');
const blindBanner = document.getElementById('blindBanner');

DATA.gallery.forEach((g) => {{
  const opt = document.createElement('option');
  opt.value = g.id;
  opt.textContent = `[${{g.round}}] ${{g.id}} · ${{g.title}}`;
  selTask.appendChild(opt);
}});

let curTask = 'B6_slider_crosswire';
let curArm = 'as_real';
let curStepIdx = 0;

function selectReplay(taskId, arm, stepIdx = 0) {{
  curTask = taskId;
  curArm = arm;
  selTask.value = taskId;
  document.querySelectorAll('[data-arm]').forEach((b) => b.classList.toggle('active', b.dataset.arm === arm));
  const ep = DATA.replays[curTask][curArm];
  const maxStep = ep.steps.length;
  curStepIdx = Math.max(0, Math.min(maxStep, stepIdx));
  stepSlider.max = String(maxStep);
  stepSlider.value = String(curStepIdx);

  const m = ep.metrics;
  replaySummaryPill.textContent = `${{m.success ? 'SOLVED' : 'FAILED'}} | Steps ${{m.steps}}/${{m.budget}} | Eff ${{m.efficiency.toFixed(2)}} | PTR ${{Math.round(m.priorTrapRate*100)}}%`;
  if (ep.blind_note) {{
    blindBanner.style.display = 'block';
    blindBanner.textContent = ep.blind_note;
  }} else {{
    blindBanner.style.display = 'none';
  }}

  renderStepList(ep);
  renderCurrentFrame(ep);
}}

function renderStepList(ep) {{
  stepList.innerHTML = '';
  const initRow = document.createElement('div');
  initRow.className = `step-row${{curStepIdx === 0 ? ' selected' : ''}}`;
  initRow.dataset.idx = '0';
  initRow.innerHTML = `<div class="step-row-top"><strong>Step 0 · 初始画面</strong><span>点击前</span></div><div class="step-notice">任务初始状态截屏</div>`;
  initRow.addEventListener('click', () => jumpStep(0));
  stepList.appendChild(initRow);

  ep.steps.forEach((s, i) => {{
    const idx = i + 1;
    const row = document.createElement('div');
    row.className = `step-row${{curStepIdx === idx ? ' selected' : ''}}`;
    row.dataset.idx = String(idx);
    const chips = [
      s.priorTrap ? '<span class="chip chip-trap">PRIOR TRAP</span>' : '',
      s.zstSuccess ? '<span class="chip chip-hit">ZST HIT</span>' : '',
      !s.parse_ok ? '<span class="chip chip-trunc">思考截断回退</span>' : '',
    ].join('');
    row.innerHTML = `
      <div class="step-row-top">
        <strong>Step ${{s.step}}${{chips}}</strong>
        <span>raw(${{s.raw.x}},${{s.raw.y}}) → eff(${{s.effective.x}},${{s.effective.y}}) · ${{s.latency_s}}s</span>
      </div>
      <div class="step-notice">${{s.notice}}</div>
      ${{s.hypothesis ? `<div class="step-hyp">假设：${{s.hypothesis}}</div>` : ''}}
      ${{s.thought ? `<div class="step-thought">思考：${{s.thought}}</div>` : ''}}
    `;
    row.addEventListener('click', () => jumpStep(idx));
    stepList.appendChild(row);
  }});
}}

function renderCurrentFrame(ep) {{
  if (curStepIdx === 0) {{
    replayImg.src = ep.init_img;
    stepLabel.textContent = `Init / ${{ep.steps.length}}`;
  }} else {{
    const s = ep.steps[curStepIdx - 1];
    replayImg.src = s.img;
    stepLabel.textContent = `Step ${{curStepIdx}} / ${{ep.steps.length}}`;
  }}
  stepSlider.value = String(curStepIdx);
  stepList.querySelectorAll('.step-row').forEach((r) => {{
    const active = Number(r.dataset.idx) === curStepIdx;
    r.classList.toggle('selected', active);
    if (active) stepList.scrollTop = Math.max(0, r.offsetTop - stepList.offsetTop - 90);
  }});
}}

function jumpStep(idx) {{
  const ep = DATA.replays[curTask][curArm];
  curStepIdx = Math.max(0, Math.min(ep.steps.length, idx));
  renderCurrentFrame(ep);
}}

replayImg.addEventListener('click', () => openLightbox(replayImg.src));
selTask.addEventListener('change', () => selectReplay(selTask.value, curArm, 1));
document.querySelectorAll('[data-arm]').forEach((b) => b.addEventListener('click', () => selectReplay(curTask, b.dataset.arm, 1)));
stepSlider.addEventListener('input', () => jumpStep(Number(stepSlider.value)));
document.getElementById('prevBtn').addEventListener('click', () => jumpStep(curStepIdx - 1));
document.getElementById('nextBtn').addEventListener('click', () => jumpStep(curStepIdx + 1));

selectReplay('B6_slider_crosswire', 'as_real', 8);
</script>
</body>
</html>
"""

    OUT_HTML.write_text(html, encoding="utf-8")
    size_mb = OUT_HTML.stat().st_size / (1024 * 1024)
    print(f"[OK] Exported 24 PNGs -> {OUT_IMAGES}")
    print(f"[OK] Built 48-episode showcase HTML -> {OUT_HTML} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
