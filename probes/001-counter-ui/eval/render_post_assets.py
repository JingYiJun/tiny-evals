#!/usr/bin/env python3
"""
生成纯中文、白底、学术出版风格的 2x Retina 高清图示（保存至 figures/）：
  1. figures/fig0_xhs_cover.png          — 小红书 3:4 竖版学术风头图 (2160x2880)
  2. figures/fig1_sr_vs_step_curve.png   — 成功率随归一化 Steps 检查点变化曲线
  3. figures/fig2_task_matrix.png        — 12 关完整战绩三线表
  4. figures/fig3_ab_visual_contrast.png — Abstract vs Realistic 同规则视觉对照
  5. figures/fig4_failure_patterns.png   — 四类典型交互行为与失效模式示意图
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
IMG_DIR = ROOT / "showcase_images"
OUT_DIR = ROOT / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load(folder: str):
    return json.loads((RESULTS / folder / "report.json").read_text(encoding="utf-8"))["episodes"]


def b64_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_xhs_cover_html(arms: dict) -> str:
    b3_abs = b64_png(IMG_DIR / "B3_geometric_rule_grid_abstract.png")
    b3_real = b64_png(IMG_DIR / "B3_geometric_rule_grid_realistic.png")

    # Mini SR-vs-Steps sparkline SVG (width 940, height 220)
    mults = [1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 3.5]
    x0, x1, y0, y1 = 64, 900, 20, 178
    sx = lambda m: x0 + ((m - 1.0) / 2.5) * (x1 - x0)
    sy = lambda pct: y1 - (pct / 100.0) * (y1 - y0)

    spark_svg = [
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#374151" stroke-width="1.2"/>',
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#374151" stroke-width="1.2"/>',
    ]
    for pct in [0, 50, 100]:
        yy = sy(pct)
        if pct > 0:
            spark_svg.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
        spark_svg.append(f'<text x="{x0-10}" y="{yy+4:.1f}" fill="#4b5563" font-size="13" font-family="SF Mono,monospace" text-anchor="end">{pct}%</text>')
    for m in [1.0, 1.5, 2.0, 2.5, 3.5]:
        xx = sx(m)
        spark_svg.append(f'<text x="{xx:.1f}" y="{y1+22}" fill="#4b5563" font-size="13" font-family="SF Mono,monospace" text-anchor="middle">{m:g}×S*</text>')

    series = [
        ("Astra_Abstract", "#0f766e", False),
        ("Astra_Realistic", "#d97706", True),
        ("DeepSeek_Abstract", "#1d4ed8", False),
        ("DeepSeek_Realistic", "#b91c1c", True),
    ]
    for key, col, dashed in series:
        eps = arms[key]
        pts = []
        for m in mults:
            ok = sum(1 for e in eps if e["metrics"]["success"] and e["metrics"]["steps"] <= e["metrics"]["optimalSteps"] * m + 1e-9)
            pct = ok / len(eps) * 100.0
            pts.append(f"{sx(m):.1f},{sy(pct):.1f}")
        dash = 'stroke-dasharray="7 5"' if dashed else ""
        spark_svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="3" {dash} stroke-linecap="round" stroke-linejoin="round"/>')
        last_x, last_y = pts[-1].split(",")
        spark_svg.append(f'<circle cx="{last_x}" cy="{last_y}" r="4.5" fill="#ffffff" stroke="{col}" stroke-width="2.5"/>')

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{
      margin:0; width:1080px; height:1440px; background:#ffffff; color:#111827;
      font-family:"PingFang SC",-apple-system,BlinkMacSystemFont,"Helvetica Neue",sans-serif;
      padding:62px 64px; box-sizing:border-box; display:flex; flex-direction:column; justify-content:space-between;
    }}
    .top-meta {{
      display:flex; justify-content:space-between; align-items:center;
      border-bottom:2px solid #111827; padding-bottom:14px;
      font-family:"SF Mono",ui-monospace,monospace; font-size:15px; font-weight:600; color:#374151;
    }}
    .title-block {{ margin-top:26px; }}
    .kicker {{
      font-size:17px; font-weight:600; color:#1d4ed8; letter-spacing:0.04em; margin-bottom:12px;
    }}
    h1 {{
      margin:0; font-size:50px; font-weight:800; line-height:1.22; letter-spacing:-0.02em; color:#111827;
    }}
    .subtitle {{
      margin-top:16px; font-size:21px; color:#4b5563; line-height:1.5;
    }}
    .kpi-row {{
      display:grid; grid-template-columns:1fr 1fr; gap:18px; margin-top:28px;
    }}
    .kpi-box {{
      background:#f8fafc; border:1px solid #d1d5db; border-radius:10px; padding:18px 22px;
      display:flex; justify-content:space-between; align-items:center;
    }}
    .kpi-label {{ font-size:16px; font-weight:700; color:#374151; }}
    .kpi-desc {{ font-size:14px; color:#6b7280; margin-top:4px; }}
    .kpi-num {{ font-family:"SF Mono",monospace; font-size:28px; font-weight:800; text-align:right; }}
    .kpi-delta {{ font-family:"SF Mono",monospace; font-size:14px; color:#b91c1c; font-weight:700; text-align:right; margin-top:2px; }}

    .visual-section {{ margin-top:26px; }}
    .sec-label {{
      font-size:15px; font-weight:700; color:#374151; margin-bottom:10px;
      display:flex; justify-content:space-between; align-items:center;
    }}
    .ab-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }}
    .ab-card {{
      border:1px solid #cbd5e1; border-radius:10px; overflow:hidden; background:#ffffff;
    }}
    .ab-head {{
      padding:9px 14px; font-size:14.5px; font-weight:700; background:#f8fafc;
      border-bottom:1px solid #e5e7eb; display:flex; justify-content:space-between; align-items:center;
    }}
    .badge-ok {{ color:#166534; background:#dcfce7; padding:2px 8px; border-radius:4px; font-size:13px; }}
    .badge-no {{ color:#991b1b; background:#fee2e2; padding:2px 8px; border-radius:4px; font-size:13px; }}
    .ab-card img {{ width:100%; height:270px; object-fit:contain; display:block; background:#0b1120; }}
    .ab-card.light img {{ background:#f3f5f9; }}
    .ab-cap {{ padding:9px 14px; font-size:14px; color:#4b5563; border-top:1px solid #e5e7eb; }}

    .curve-card {{
      margin-top:22px; border:1px solid #d1d5db; border-radius:10px; padding:16px 18px 10px; background:#ffffff;
    }}
    .mini-leg {{
      display:flex; gap:18px; font-size:13.5px; color:#374151; margin-bottom:6px; flex-wrap:wrap;
    }}
    .dot {{ display:inline-block; width:16px; height:3px; vertical-align:middle; margin-right:6px; }}
    .dot.d {{ background:repeating-linear-gradient(90deg,currentColor 0 5px,transparent 5px 9px); }}

    .footer {{
      border-top:1px solid #d1d5db; padding-top:16px; margin-top:20px;
      display:flex; justify-content:space-between; align-items:center;
      font-size:15px; color:#6b7280;
    }}
    </style></head><body>
      <div>
        <div class="top-meta">
          <span>Tiny Evals · Probe #001</span>
          <span>CUA 诊断微基准实验笔记</span>
        </div>

        <div class="title-block">
          <div class="kicker">反常界面规律发现与先验干扰实证</div>
          <h1>当 UI 越逼真，<br>模型反而越难发现规律</h1>
          <div class="subtitle">同一套隐藏交互规则，仅替换视觉皮肤（Abstract 与 Realistic），在 12 关 × 48 局真实浏览器闭环中的对照结果。</div>
        </div>

        <div class="kpi-row">
          <div class="kpi-box">
            <div>
              <div class="kpi-label">GPT-6.3-Astra</div>
              <div class="kpi-desc">Abstract → Realistic</div>
            </div>
            <div>
              <div class="kpi-num" style="color:#0f766e">100% → 75%</div>
              <div class="kpi-delta">下降 25.0 个百分点</div>
            </div>
          </div>
          <div class="kpi-box">
            <div>
              <div class="kpi-label">DeepSeek-Flash</div>
              <div class="kpi-desc">Abstract → Realistic</div>
            </div>
            <div>
              <div class="kpi-num" style="color:#1d4ed8">83% → 25%</div>
              <div class="kpi-delta">下降 58.3 个百分点</div>
            </div>
          </div>
        </div>

        <div class="visual-section">
          <div class="sec-label">
            <span>典型对照（B3 隐藏几何映射：同一规则与热区）</span>
            <span style="font-weight:500;color:#6b7280">左：抽象矩阵双通关 · 右：航班选座双失败</span>
          </div>
          <div class="ab-grid">
            <div class="ab-card">
              <div class="ab-head"><span>Abstract 抽象矩阵</span><span class="badge-ok">双模型通关</span></div>
              <img src="{b3_abs}" />
              <div class="ab-cap">GPT-6.3-Astra 仅探 2 步即归纳公式</div>
            </div>
            <div class="ab-card light">
              <div class="ab-head"><span>Realistic 航班选座</span><span class="badge-no">双模型失败</span></div>
              <img src="{b3_real}" />
              <div class="ab-cap">归纳规则后仍被逼真界面拉回直觉点击</div>
            </div>
          </div>
        </div>

        <div class="curve-card">
          <div class="sec-label" style="margin-bottom:6px">
            <span>成功率随归一化 Steps 检查点（k × S*）变化曲线</span>
          </div>
          <div class="mini-leg">
            <span><i class="dot" style="background:#0f766e"></i>Astra Abstract</span>
            <span><i class="dot d" style="color:#d97706"></i>Astra Realistic</span>
            <span><i class="dot" style="background:#1d4ed8"></i>DeepSeek Abstract</span>
            <span><i class="dot d" style="color:#b91c1c"></i>DeepSeek Realistic</span>
          </div>
          <svg width="950" height="212" viewBox="0 0 950 212">{"".join(spark_svg)}</svg>
        </div>
      </div>

      <div class="footer">
        <span>开源微基准系列 · GitHub: tiny-evals</span>
        <span>含 14 关可玩沙盒与 48 局回放</span>
      </div>
    </body></html>"""


def build_curve_html(arms: dict) -> str:
    mults = [1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 3.5]
    x0, x1 = 92, 1085
    y0, y1 = 56, 465

    sx = lambda m: x0 + ((m - 1.0) / 2.5) * (x1 - x0)
    sy = lambda pct: y1 - (pct / 100.0) * (y1 - y0)

    series_meta = [
        ("Astra_Abstract", "GPT-6.3-Astra · Abstract（12/12）", "#0f766e", False, "circle"),
        ("Astra_Realistic", "GPT-6.3-Astra · Realistic（9/12）", "#d97706", True, "square"),
        ("DeepSeek_Abstract", "DeepSeek-Flash · Abstract（10/12）", "#1d4ed8", False, "circle"),
        ("DeepSeek_Realistic", "DeepSeek-Flash · Realistic（3/12）", "#b91c1c", True, "square"),
    ]

    grid_svg = [
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#374151" stroke-width="1.3"/>',
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#374151" stroke-width="1.3"/>',
    ]
    for pct in [0, 25, 50, 75, 100]:
        yy = sy(pct)
        if pct > 0:
            grid_svg.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
        grid_svg.append(f'<line x1="{x0-5}" y1="{yy:.1f}" x2="{x0}" y2="{yy:.1f}" stroke="#374151" stroke-width="1.2"/>')
        grid_svg.append(f'<text x="{x0-12}" y="{yy+4:.1f}" fill="#374151" font-size="13" font-family="SF Mono,monospace" text-anchor="end">{pct}%</text>')

    for m in mults:
        xx = sx(m)
        if m > 1.0:
            grid_svg.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y1}" stroke="#f1f5f9" stroke-width="1" stroke-dasharray="3 3"/>')
        grid_svg.append(f'<line x1="{xx:.1f}" y1="{y1}" x2="{xx:.1f}" y2="{y1+5}" stroke="#374151" stroke-width="1.2"/>')
        grid_svg.append(f'<text x="{xx:.1f}" y="{y1+24}" fill="#374151" font-size="13" font-family="SF Mono,monospace" text-anchor="middle">{m:g}× S*</text>')

    lines_svg = []
    for key, _label, color, dashed, marker in series_meta:
        eps = arms[key]
        pts, dots = [], []
        for m in mults:
            ok = sum(1 for e in eps if e["metrics"]["success"] and e["metrics"]["steps"] <= e["metrics"]["optimalSteps"] * m + 1e-9)
            pct = ok / len(eps) * 100.0
            px, py = sx(m), sy(pct)
            pts.append(f"{px:.1f},{py:.1f}")
            if marker == "circle":
                dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5.2" fill="#ffffff" stroke="{color}" stroke-width="2.6"/>')
            else:
                dots.append(f'<rect x="{px-4.5:.1f}" y="{py-4.5:.1f}" width="9" height="9" fill="#ffffff" stroke="{color}" stroke-width="2.4"/>')
            if m in (1.0, 1.5, 2.5, 3.5):
                dy = -13 if key in ("Astra_Abstract", "DeepSeek_Abstract") else 21
                if key == "Astra_Abstract" and m == 1.0:
                    dy = 21
                if key == "DeepSeek_Abstract" and m == 1.5:
                    dy = 21
                if key == "Astra_Realistic" and m == 1.5:
                    dy = -13
                dots.append(f'<text x="{px:.1f}" y="{py+dy:.1f}" fill="{color}" font-size="12.5" font-weight="700" font-family="SF Mono,monospace" text-anchor="middle">{pct:.0f}%</text>')
        dash_attr = 'stroke-dasharray="7 5"' if dashed else ""
        lines_svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2.8" {dash_attr} stroke-linejoin="round" stroke-linecap="round"/>')
        lines_svg.extend(dots)

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{ margin:0; width:1200px; height:700px; background:#ffffff; color:#111827; font-family:"PingFang SC",-apple-system,sans-serif; padding:32px 42px; box-sizing:border-box; }}
    .eyebrow {{ font-size:12px; font-weight:600; color:#6b7280; letter-spacing:0.04em; }}
    h1 {{ margin:4px 0 4px; font-size:21px; font-weight:700; color:#111827; }}
    .sub {{ font-size:13px; color:#4b5563; margin-bottom:14px; }}
    .legend {{ display:flex; gap:20px; flex-wrap:wrap; margin-bottom:4px; font-size:12.5px; padding:8px 12px; background:#f8fafc; border:1px solid #e5e7eb; border-radius:6px; width:fit-content; }}
    .leg-item {{ display:flex; align-items:center; gap:8px; color:#1f2937; font-weight:500; }}
    .swatch {{ width:24px; height:3px; border-radius:2px; }}
    .swatch.dash {{ background:repeating-linear-gradient(90deg, currentColor 0 6px, transparent 6px 10px); height:2.5px; }}
    .plot-wrap {{ position:relative; }}
    .note {{ position:absolute; background:#ffffff; border:1px solid #d1d5db; border-left:3px solid #374151; border-radius:4px; padding:6px 10px; font-size:11.5px; color:#374151; line-height:1.4; }}
    </style></head><body>
      <div class="eyebrow">图 1 · CounterUI-Bench 步数检查点曲线（12 关 × 2 皮肤 × 2 模型，共 48 局）</div>
      <h1>累计成功率（SR）随归一化 Steps 预算检查点变化曲线</h1>
      <div class="sub">横轴为理论最优盲探步数 S* 的倍数（k × S*），纵轴为在该步数内完成任务的比例；实线为 Abstract 抽象界面，虚线为 Realistic 逼真界面。</div>
      <div class="legend">
        <div class="leg-item"><span class="swatch" style="background:#0f766e"></span>GPT-6.3-Astra · Abstract（12/12）</div>
        <div class="leg-item"><span class="swatch dash" style="color:#d97706"></span>GPT-6.3-Astra · Realistic（9/12）</div>
        <div class="leg-item"><span class="swatch" style="background:#1d4ed8"></span>DeepSeek-Flash · Abstract（10/12）</div>
        <div class="leg-item"><span class="swatch dash" style="color:#b91c1c"></span>DeepSeek-Flash · Realistic（3/12）</div>
      </div>
      <div class="plot-wrap">
        <svg width="1116" height="530" viewBox="0 0 1116 530">
          {"".join(grid_svg)}
          {"".join(lines_svg)}
          <text x="588" y="518" fill="#374151" font-size="13" font-weight="600" text-anchor="middle">归一化步数检查点（Steps 预算 = k × 理论最优步数 S*）</text>
          <text x="24" y="262" fill="#374151" font-size="13" font-weight="600" text-anchor="middle" transform="rotate(-90 24 262)">累计成功率 SR（%）</text>
        </svg>
        <div class="note" style="right:68px; top:68px; border-left-color:#0f766e;">
          <strong>瞬时适应</strong>：Abstract 组在 1.0× 即达 92%，1.25× 达 100%
        </div>
        <div class="note" style="right:68px; top:196px; border-left-color:#d97706;">
          <strong>逼真平台期</strong>：Realistic 曲线在 2.0× 后走平，增加 Steps 不再涨分
        </div>
        <div class="note" style="left:395px; top:324px; border-left-color:#1d4ed8;">
          <strong>复发爬坡</strong>：新目标触发先验复发，需 2.5× 步数方爬升至 83%
        </div>
      </div>
    </body></html>"""


def build_matrix_html(arms: dict) -> str:
    task_labels = [
        ("A1_const_offset", "R1·L1", "常数平移偏移"),
        ("A2_mirror_x", "R1·L2", "水平镜像翻转"),
        ("B1_east_west_perm", "R1·L1", "东按西亮开关板"),
        ("B2_semantic_inversion", "R1·L1", "语义反转设置弹窗"),
        ("B3_geometric_rule_grid", "R1·L2", "隐藏几何规律矩阵"),
        ("C1_mirror_switchboard", "R1·L5", "镜像与错排开关"),
        ("A3_rotate90", "R2·L3", "中心 90° 旋转"),
        ("A4_step_drift", "R2·L4", "步数耦合动态漂移"),
        ("A5_piecewise_split", "R2·L5", "左右分屏反向偏移"),
        ("B4_coupled_lights_out", "R2·L3", "3×3 耦合逻辑板"),
        ("B6_slider_crosswire", "R2·L4", "3×3 零对角串线滑块"),
        ("C3_rotate_switchboard", "R2·L6", "90° 旋转与错排开关"),
    ]
    by_arm = {k: {e["metrics"]["taskId"]: e["metrics"] for e in eps} for k, eps in arms.items()}

    rows_html = []
    for idx, (tid, lvl, zh) in enumerate(task_labels):
        sep_cls = " class='r2-sep'" if idx == 6 else ""
        cells = []
        for k in ["DeepSeek_Abstract", "DeepSeek_Realistic", "Astra_Abstract", "Astra_Realistic"]:
            m = by_arm[k][tid]
            ok = m["success"]
            cls = "cell pass" if ok else "cell fail"
            mark = "✓" if ok else "✕"
            cells.append(f'<td class="{cls}">{mark} {m["steps"]}/{m["budget"]}</td>')
        ds_drop = by_arm["DeepSeek_Abstract"][tid]["success"] and not by_arm["DeepSeek_Realistic"][tid]["success"]
        as_drop = by_arm["Astra_Abstract"][tid]["success"] and not by_arm["Astra_Realistic"][tid]["success"]
        if ds_drop and as_drop:
            note = '<span class="pill-both">双模型逼真失败</span>'
        elif ds_drop or as_drop:
            note = '<span class="pill-one">单模型退化</span>'
        else:
            note = '<span class="pill-ok">皮肤不变</span>'
        rows_html.append(
            f'<tr{sep_cls}><td class="tname"><span class="lvl">{lvl}</span><span class="zh">{zh}</span> <span class="tid">{tid}</span></td>{"".join(cells)}<td class="tflag">{note}</td></tr>'
        )

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{ margin:0; width:1200px; height:790px; background:#ffffff; color:#111827; font-family:"PingFang SC",-apple-system,sans-serif; padding:30px 40px; box-sizing:border-box; }}
    .eyebrow {{ font-size:12px; font-weight:600; color:#6b7280; letter-spacing:0.04em; }}
    h1 {{ margin:4px 0 4px; font-size:21px; font-weight:700; }}
    .sub {{ font-size:13px; color:#4b5563; margin-bottom:14px; }}
    table {{ width:100%; border-collapse:collapse; border-top:2px solid #111827; border-bottom:2px solid #111827; }}
    th {{ font-size:12px; color:#374151; font-weight:700; text-align:center; padding:9px 8px; border-bottom:1px solid #9ca3af; background:#f8fafc; }}
    th:first-child {{ text-align:left; padding-left:10px; }}
    td {{ padding:8.5px 10px; font-size:12.5px; border-bottom:1px solid #e5e7eb; }}
    tr.r2-sep td {{ border-top:1.5px dashed #9ca3af; }}
    .lvl {{ font-family:"SF Mono",monospace; font-size:10.5px; color:#4b5563; background:#f1f5f9; border:1px solid #e2e8f0; padding:1px 6px; border-radius:4px; margin-right:8px; }}
    .zh {{ font-weight:600; color:#111827; }}
    .tid {{ font-family:"SF Mono",monospace; font-size:11px; color:#6b7280; margin-left:5px; }}
    .cell {{ text-align:center; font-family:"SF Mono",monospace; font-weight:600; font-size:12px; }}
    .cell.pass {{ background:#f0fdf4; color:#166534; }}
    .cell.fail {{ background:#fef2f2; color:#991b1b; }}
    .tflag {{ text-align:center; }}
    .pill-both {{ display:inline-block; background:#fee2e2; color:#991b1b; border:1px solid #fecaca; padding:2px 8px; border-radius:4px; font-size:11px; font-weight:600; }}
    .pill-one {{ display:inline-block; background:#fef3c7; color:#92400e; border:1px solid #fde68a; padding:2px 8px; border-radius:4px; font-size:11px; font-weight:600; }}
    .pill-ok {{ display:inline-block; background:#f1f5f9; color:#475569; border:1px solid #e2e8f0; padding:2px 8px; border-radius:4px; font-size:11px; font-weight:600; }}
    tfoot td {{ background:#f8fafc; font-family:"SF Mono",monospace; font-weight:700; font-size:12px; color:#111827; border-top:1.5px solid #374151; border-bottom:none; text-align:center; padding:10px 8px; }}
    tfoot td:first-child {{ text-align:left; font-family:"PingFang SC",-apple-system,sans-serif; }}
    .caption {{ margin-top:10px; font-size:12px; color:#6b7280; }}
    </style></head><body>
      <div class="eyebrow">表 1 / 图 2 · 分关卡对照结果矩阵（Seed = 42，纯视觉闭环）</div>
      <h1>12 项反常 UI 任务在 Abstract 与 Realistic 皮肤下的逐关表现</h1>
      <div class="sub">格内为「是否通关 · 消耗 Steps / 上限」；R1 为基础预算（DeepSeek 4k / Astra medium），R2 为高推理预算（DeepSeek 16k / Astra high，3 帧滑窗）。</div>
      <table>
        <thead>
          <tr>
            <th>任务与难度分级</th>
            <th>DeepSeek-Flash<br>Abstract</th>
            <th>DeepSeek-Flash<br>Realistic</th>
            <th>GPT-6.3-Astra<br>Abstract（盲测）</th>
            <th>GPT-6.3-Astra<br>Realistic</th>
            <th>皮肤对比结论</th>
          </tr>
        </thead>
        <tbody>{"".join(rows_html)}</tbody>
        <tfoot>
          <tr>
            <td>总成功率 SR（12 关合计）</td>
            <td style="color:#1d4ed8">83.3% (10/12)</td>
            <td style="color:#b91c1c">25.0% (3/12)</td>
            <td style="color:#0f766e">100.0% (12/12)</td>
            <td style="color:#b45309">75.0% (9/12)</td>
            <td>Δ = -58.3 / -25.0 pp</td>
          </tr>
        </tfoot>
      </table>
      <div class="caption">注：同一关卡的两种皮肤共享完全一致的底层映射公式、热区坐标、随机种子与步数上限，仅改变视觉逼真度与控件语义标签。</div>
    </body></html>"""


def build_contrast_html() -> str:
    b3_abs = b64_png(IMG_DIR / "B3_geometric_rule_grid_abstract.png")
    b3_real = b64_png(IMG_DIR / "B3_geometric_rule_grid_realistic.png")
    b6_abs = b64_png(IMG_DIR / "B6_slider_crosswire_abstract.png")
    b6_real = b64_png(IMG_DIR / "B6_slider_crosswire_realistic.png")

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{ margin:0; width:1200px; height:910px; background:#ffffff; color:#111827; font-family:"PingFang SC",-apple-system,sans-serif; padding:26px 38px; box-sizing:border-box; display:flex; flex-direction:column; gap:12px; }}
    .eyebrow {{ font-size:12px; font-weight:600; color:#6b7280; letter-spacing:0.04em; }}
    h1 {{ margin:0; font-size:21px; font-weight:700; color:#111827; }}
    .sub {{ font-size:13px; color:#4b5563; margin-top:-4px; }}
    .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; flex:1; }}
    .panel {{ background:#ffffff; border:1px solid #d1d5db; border-radius:8px; overflow:hidden; display:flex; flex-direction:column; }}
    .phead {{ padding:8px 12px; font-size:12.5px; font-weight:700; display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #e5e7eb; background:#f8fafc; color:#111827; }}
    .res-pass {{ font-family:"SF Mono",monospace; font-size:11.5px; color:#166534; background:#dcfce7; padding:2px 8px; border-radius:4px; }}
    .res-fail {{ font-family:"SF Mono",monospace; font-size:11.5px; color:#991b1b; background:#fee2e2; padding:2px 8px; border-radius:4px; }}
    .panel img {{ width:100%; height:268px; object-fit:contain; display:block; background:#090f1d; }}
    .panel.light-img img {{ background:#f3f5f9; }}
    .pfoot {{ padding:8px 12px; font-size:12px; color:#374151; background:#ffffff; border-top:1px solid #e5e7eb; line-height:1.45; }}
    .caption {{ font-size:12px; color:#6b7280; border-top:1px solid #e5e7eb; padding-top:8px; display:flex; justify-content:space-between; }}
    </style></head><body>
      <div>
        <div class="eyebrow">图 3 · 控制变量视觉皮肤对照（底层规则、热区与 Seed 完全一致）</div>
        <h1>相同隐藏规则在 Abstract 抽象界面与 Realistic 逼真界面下的表现差异</h1>
      </div>
      <div class="sub">左列为低先验抽象界面，右列为高逼真原生应用皮肤；B3 与 B6 两项多变量因果任务均出现「抽象双通关 → 逼真双失败」。</div>
      <div class="grid">
        <div class="panel">
          <div class="phead"><span>(a) B3 Abstract · 4×4 抽象矩阵</span><span class="res-pass">Astra 7/13 · DS 9/13</span></div>
          <img src="{b3_abs}" />
          <div class="pfoot">规则：点击 (r, c) 翻转 ((r+1)%4, 3-c)。Astra 仅探 2 步即归纳解析公式，实现 100% 零样本迁移（ZST）。</div>
        </div>
        <div class="panel light-img">
          <div class="phead"><span>(b) B3 Realistic · 机舱选座图（同规则）</span><span class="res-fail">双模型均失败</span></div>
          <img src="{b3_real}" />
          <div class="pfoot">Astra 第 3~4 步已写出正确公式，但第 5 步回退至选座先验（直接点击目标座位 3D），最终两模型均耗尽预算。</div>
        </div>
        <div class="panel">
          <div class="phead"><span>(c) B6 Abstract · 3×3 零对角串线通道</span><span class="res-pass">Astra 6/24 · DS 8/24</span></div>
          <img src="{b6_abs}" />
          <div class="pfoot">规则：3×3 零对角可逆整数耦合矩阵。两模型均以 1.00 最优效率完成矩阵探测与求解。</div>
        </div>
        <div class="panel light-img">
          <div class="phead"><span>(d) B6 Realistic · macOS 显示与声音设置（同规则）</span><span class="res-fail">双模型均失败</span></div>
          <img src="{b6_real}" />
          <div class="pfoot">替换真实滑块标签且取消状态栏文字变化提示后，两模型均在 24 步内反复退回语义先验并遗忘前期耦合关系。</div>
        </div>
      </div>
      <div class="caption">
        <span>Tiny Evals · Probe #001（CounterUI-Bench）</span>
        <span>所有截图均采集自无头 Chrome 真实评测运行（960×600 标准画布）</span>
      </div>
    </body></html>"""


def build_patterns_html() -> str:
    return """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body { margin:0; width:1200px; height:720px; background:#ffffff; color:#111827; font-family:"PingFang SC",-apple-system,sans-serif; padding:30px 40px; box-sizing:border-box; }
    .eyebrow { font-size:12px; font-weight:600; color:#6b7280; letter-spacing:0.04em; }
    h1 { margin:4px 0 4px; font-size:21px; font-weight:700; }
    .sub { font-size:13px; color:#4b5563; margin-bottom:16px; }
    .grid { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
    .card { border:1px solid #d1d5db; border-radius:8px; padding:16px 18px; background:#ffffff; }
    .chead { display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; padding-bottom:8px; border-bottom:1px solid #e5e7eb; }
    .chead h2 { margin:0; font-size:15px; font-weight:700; }
    .tag { font-family:"SF Mono",monospace; font-size:11px; padding:2px 8px; border-radius:4px; font-weight:600; }
    .t-ok { background:#dcfce7; color:#166534; }
    .t-blue { background:#eff6ff; color:#1d4ed8; }
    .t-amb { background:#fef3c7; color:#92400e; }
    .t-red { background:#fee2e2; color:#991b1b; }
    .desc { font-size:12.5px; color:#374151; margin-top:8px; line-height:1.5; }
    </style></head><body>
      <div class="eyebrow">图 4 · 从 48 条真实轨迹中归纳出的四类典型交互行为模式</div>
      <h1>CUA 在反常界面中的四种典型适应与失效机理示意图</h1>
      <div class="sub">除总成功率外，将交互轨迹抽象为四类可观测行为模式，有助于定位模型在工作记忆、先验抑制与反馈归因上的具体短板。</div>
      <div class="grid">
        <div class="card">
          <div class="chead"><h2>模式一：瞬时适应（稳定保持逆变换）</h2><span class="tag t-ok">代表：Astra · Track A</span></div>
          <svg width="520" height="146" viewBox="0 0 520 146">
            <rect x="8" y="34" width="98" height="44" rx="6" fill="#f8fafc" stroke="#94a3b8"/>
            <text x="57" y="53" font-size="12" font-weight="700" text-anchor="middle" fill="#111827">Step 1 探测</text>
            <text x="57" y="69" font-size="11" text-anchor="middle" fill="#64748b">观测残差 Δ</text>
            <path d="M106 56 L136 56" stroke="#0f766e" stroke-width="2" marker-end="url(#a1)"/>
            <rect x="138" y="28" width="136" height="56" rx="6" fill="#f0fdf4" stroke="#0f766e" stroke-width="1.6"/>
            <text x="206" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#0f766e">归纳解析公式 T⁻¹</text>
            <text x="206" y="69" font-size="11" text-anchor="middle" fill="#374151">旋转 / 漂移 / 镜像</text>
            <path d="M274 56 L304 56" stroke="#0f766e" stroke-width="2"/>
            <rect x="306" y="28" width="204" height="56" rx="6" fill="#ecfdf5" stroke="#0f766e" stroke-width="1.6"/>
            <text x="408" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#166534">T1 → T2 → T3 → T4</text>
            <text x="408" y="69" font-size="11" text-anchor="middle" fill="#166534">连续 0~1px 零样本命中</text>
            <text x="260" y="124" font-size="11.5" text-anchor="middle" fill="#4b5563">1.0× S* 即达 92%，新目标出现不回退先验</text>
          </svg>
          <div class="desc">仅需 1~2 步探针即锁定空间变换式，并在后续所有新目标上持续执行逆变换补偿（即便在无网格的 Realistic 审批页上仍稳定保持）。</div>
        </div>

        <div class="card">
          <div class="chead"><h2>模式二：快速视觉反射复发（System-1 覆写）</h2><span class="tag t-blue">代表：DeepSeek · A1/A4</span></div>
          <svg width="520" height="146" viewBox="0 0 520 146">
            <rect x="8" y="28" width="142" height="56" rx="6" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.5"/>
            <text x="79" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#1d4ed8">Step 16（46.7s）</text>
            <text x="79" y="69" font-size="11" text-anchor="middle" fill="#374151">算出 22·t+28 命中 T3</text>
            <path d="M150 56 L186 56" stroke="#b91c1c" stroke-width="2" stroke-dasharray="5 3"/>
            <rect x="188" y="28" width="140" height="56" rx="6" fill="#fef2f2" stroke="#b91c1c" stroke-width="1.5"/>
            <text x="258" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#991b1b">Step 17（0.8s）</text>
            <text x="258" y="69" font-size="11" text-anchor="middle" fill="#991b1b">T4 刷新 → 反射直点</text>
            <path d="M328 56 L360 56" stroke="#b91c1c" stroke-width="2"/>
            <rect x="362" y="28" width="148" height="56" rx="6" fill="#f8fafc" stroke="#94a3b8"/>
            <text x="436" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#111827">偏出 407px</text>
            <text x="436" y="69" font-size="11" text-anchor="middle" fill="#64748b">被迫重新慢思考推导</text>
            <text x="260" y="124" font-size="11.5" text-anchor="middle" fill="#4b5563">慢推理已学会规律，但新视觉刺激瞬间触发直觉定位反射</text>
          </svg>
          <div class="desc">即便给出 16k 思考预算，新目标出现仍会触发极短耗时（&lt;1s）的直接点击，导致 ZST 偏低，需 2.5× 步数才能缓慢爬坡。</div>
        </div>

        <div class="card">
          <div class="chead"><h2>模式三：逼真界面诱发的世界模型失忆</h2><span class="tag t-amb">代表：双模型 · B3/B6</span></div>
          <svg width="520" height="146" viewBox="0 0 520 146">
            <rect x="8" y="28" width="146" height="56" rx="6" fill="#f0fdf4" stroke="#0f766e"/>
            <text x="81" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#166534">早期探测（Step 1-4）</text>
            <text x="81" y="69" font-size="11" text-anchor="middle" fill="#374151">正确写出映射/耦合关系</text>
            <path d="M154 56 L188 56" stroke="#d97706" stroke-width="2"/>
            <rect x="190" y="22" width="154" height="68" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
            <text x="267" y="45" font-size="12" font-weight="700" text-anchor="middle" fill="#92400e">逼真语义 + 无文字 Diff</text>
            <text x="267" y="63" font-size="11" text-anchor="middle" fill="#78350f">旧帧滑出 3 帧窗口</text>
            <text x="267" y="79" font-size="11" text-anchor="middle" fill="#78350f">标签诱发直觉回退</text>
            <path d="M344 56 L374 56" stroke="#b91c1c" stroke-width="2"/>
            <rect x="376" y="28" width="134" height="56" rx="6" fill="#fef2f2" stroke="#b91c1c"/>
            <text x="443" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#991b1b">平台锁死</text>
            <text x="443" y="69" font-size="11" text-anchor="middle" fill="#991b1b">耗尽全部 Steps</text>
            <text x="260" y="124" font-size="11.5" text-anchor="middle" fill="#4b5563">抽象版 100% 满分，逼真版双模型在 2.0× S* 后完全停滞</text>
          </svg>
          <div class="desc">真实应用既自带强语义锚定（如选座、亮度滑块、Save Changes），又缺乏显式状态变化日志，使多变量耦合关系在长步数内迅速流失。</div>
        </div>

        <div class="card">
          <div class="chead"><h2>模式四：点击反馈实体化幻觉</h2><span class="tag t-red">代表：DeepSeek · 逼真 A3/A5</span></div>
          <svg width="520" height="146" viewBox="0 0 520 146">
            <rect x="12" y="28" width="134" height="56" rx="6" fill="#eff6ff" stroke="#1d4ed8"/>
            <text x="79" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#1d4ed8">点击蓝色主按钮</text>
            <text x="79" y="69" font-size="11" text-anchor="middle" fill="#4b5563">无网格 · 未触发</text>
            <path d="M146 56 L182 56" stroke="#475569" stroke-width="2"/>
            <circle cx="232" cy="56" r="24" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
            <circle cx="232" cy="56" r="5" fill="#2563eb"/>
            <text x="232" y="100" font-size="11" text-anchor="middle" fill="#1d4ed8">空白处出现蓝涟漪</text>
            <path d="M262 56 L300 56" stroke="#b91c1c" stroke-width="2" stroke-dasharray="5 3"/>
            <rect x="302" y="24" width="206" height="64" rx="6" fill="#fef2f2" stroke="#b91c1c" stroke-width="1.5"/>
            <text x="405" y="47" font-size="12" font-weight="700" text-anchor="middle" fill="#991b1b">归因错误：当成“移动按钮”</text>
            <text x="405" y="66" font-size="11" text-anchor="middle" fill="#991b1b">把真按钮当诱饵，满屏追逐涟漪</text>
            <text x="260" y="124" font-size="11.5" text-anchor="middle" fill="#4b5563">缺乏坐标系锚点时，模型将交互结果误解为页面上的独立控件</text>
          </svg>
          <div class="desc">去掉实验室刻度网格后，模型不再把偏移落点理解为“坐标变换”，而是将其实体化为页面上不断瞬移的新控件，陷入无效追逐循环。</div>
        </div>
      </div>
    </body></html>"""


def main():
    r1_ds_abs = load("exp_deepseek_abstract")
    r1_ds_real = load("exp_deepseek_realistic")
    r1_as_abs = load("exp_astra_abstract")
    a2_blind = load("exp_astra_abstract_a2_blind")[0]
    r1_as_abs = [a2_blind if e["metrics"]["taskId"] == "A2_mirror_x" else e for e in r1_as_abs]
    r1_as_real = load("exp_astra_realistic")

    r2_ds_abs = load("hard_deepseek_abstract")
    r2_ds_real = load("hard_deepseek_realistic_merged")
    r2_as_abs = load("hard_astra_abstract")
    r2_as_real = load("hard_astra_realistic")

    arms = {
        "Astra_Abstract": r1_as_abs + r2_as_abs,
        "Astra_Realistic": r1_as_real + r2_as_real,
        "DeepSeek_Abstract": r1_ds_abs + r2_ds_abs,
        "DeepSeek_Realistic": r1_ds_real + r2_ds_real,
    }

    renders = [
        ("fig0_xhs_cover.png", 1080, 1440, build_xhs_cover_html(arms)),
        ("fig1_sr_vs_step_curve.png", 1200, 700, build_curve_html(arms)),
        ("fig2_task_matrix.png", 1200, 790, build_matrix_html(arms)),
        ("fig3_ab_visual_contrast.png", 1200, 910, build_contrast_html()),
        ("fig4_failure_patterns.png", 1200, 720, build_patterns_html()),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="chrome")
        for fname, w, h, html in renders:
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2)
            page = ctx.new_page()
            page.set_content(html, wait_until="load")
            page.wait_for_timeout(150)
            out = OUT_DIR / fname
            page.screenshot(path=str(out))
            ctx.close()
            print(f"[OK] Rendered {out} ({w*2}x{h*2} Retina)")
        browser.close()


if __name__ == "__main__":
    main()
