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

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{
      margin:0; width:1080px; height:1440px; background:#ffffff; color:#111827;
      font-family:"PingFang SC",-apple-system,BlinkMacSystemFont,"Helvetica Neue",sans-serif;
      padding:32px 38px 32px; box-sizing:border-box; display:flex; flex-direction:column; gap:15px;
    }}
    .top-meta {{
      display:flex; justify-content:space-between; align-items:center;
      border-bottom:2.5px solid #111827; padding-bottom:10px;
      font-family:"SF Mono",ui-monospace,monospace; font-size:21px; font-weight:700; color:#374151;
    }}
    h1 {{
      margin:2px 0 0; font-size:74px; font-weight:900; line-height:1.16; letter-spacing:-0.02em; color:#111827;
    }}
    .kpi-row {{
      display:grid; grid-template-columns:1fr 1fr; gap:16px;
    }}
    .kpi-box {{
      background:#f8fafc; border:1.5px solid #cbd5e1; border-radius:12px; padding:14px 20px;
      display:flex; flex-direction:column; gap:4px;
    }}
    .kpi-top {{
      display:flex; justify-content:space-between; align-items:baseline;
    }}
    .kpi-label {{ font-size:24px; font-weight:800; color:#111827; }}
    .kpi-desc {{ font-size:17px; font-weight:600; color:#6b7280; font-family:"SF Mono",monospace; }}
    .kpi-bottom {{
      display:flex; justify-content:space-between; align-items:baseline;
    }}
    .kpi-num {{ font-family:"SF Mono",monospace; font-size:48px; font-weight:900; line-height:1.05; letter-spacing:-0.02em; }}
    .kpi-delta {{ font-family:"SF Mono",monospace; font-size:24px; color:#b91c1c; font-weight:900; }}

    .row-card {{
      display:grid; grid-template-columns:716px 1fr;
      border:1.5px solid #cbd5e1; border-radius:12px; overflow:hidden; background:#f8fafc;
      height:448px;
    }}
    .row-img-wrap {{
      width:716px; height:448px; background:#0b1120; display:flex; align-items:center; justify-content:center;
      border-right:1.5px solid #cbd5e1;
    }}
    .row-card.light .row-img-wrap {{ background:#f3f5f9; }}
    .row-img-wrap img {{
      width:716px; height:448px; object-fit:contain; display:block;
    }}
    .row-info {{
      padding:16px 18px; display:flex; flex-direction:column; justify-content:space-between; background:#f8fafc;
    }}
    .row-tag {{
      font-family:"SF Mono",ui-monospace,monospace; font-size:15px; font-weight:700; color:#64748b; letter-spacing:0.03em;
    }}
    .row-title {{
      font-size:32px; font-weight:900; color:#111827; margin-top:2px; line-height:1.18;
    }}
    .badge-ok {{
      display:block; text-align:center; margin-top:10px;
      color:#166534; background:#dcfce7; border:1.5px solid #86efac;
      padding:7px 10px; border-radius:8px; font-size:22px; font-weight:900;
    }}
    .badge-no {{
      display:block; text-align:center; margin-top:10px;
      color:#991b1b; background:#fee2e2; border:1.5px solid #fca5a5;
      padding:7px 10px; border-radius:8px; font-size:22px; font-weight:900;
    }}
    .stat-stack {{
      display:flex; flex-direction:column; gap:10px; margin-top:10px;
    }}
    .stat-card {{
      background:#ffffff; border:1.5px solid #e2e8f0; border-radius:9px; padding:10px 14px;
    }}
    .stat-name {{ font-size:16px; font-weight:700; color:#475569; }}
    .stat-num-row {{
      display:flex; align-items:baseline; justify-content:space-between; margin-top:2px;
    }}
    .stat-big {{
      font-family:"SF Mono",ui-monospace,monospace; font-size:44px; font-weight:900; line-height:1.05; letter-spacing:-0.02em;
    }}
    .stat-unit {{
      font-family:"SF Mono",ui-monospace,monospace; font-size:17px; font-weight:700; color:#64748b;
    }}
    .row-note {{
      font-size:18px; font-weight:700; color:#334155; line-height:1.35;
      padding-top:10px; border-top:1.5px solid #e2e8f0; white-space:nowrap;
    }}
    .bridge {{
      text-align:center; font-size:22px; font-weight:800; color:#1f2937;
      background:#f1f5f9; border:1.5px dashed #94a3b8; border-radius:10px; padding:9px 14px;
    }}
    </style></head><body>
      <div class="top-meta">
        <span>Tiny Evals · Probe #001</span>
        <span>CUA 诊断微基准 · B3 典型对照</span>
      </div>

      <h1>当 UI 越逼真，<br>模型反而越难发现规律</h1>

      <div class="kpi-row">
        <div class="kpi-box">
          <div class="kpi-top">
            <span class="kpi-label">GPT-6.3-Astra</span>
            <span class="kpi-desc">Abstract → Realistic</span>
          </div>
          <div class="kpi-bottom">
            <span class="kpi-num" style="color:#0f766e">100%→75%</span>
            <span class="kpi-delta">-25 pp</span>
          </div>
        </div>
        <div class="kpi-box">
          <div class="kpi-top">
            <span class="kpi-label">DeepSeek-Flash</span>
            <span class="kpi-desc">Abstract → Realistic</span>
          </div>
          <div class="kpi-bottom">
            <span class="kpi-num" style="color:#1d4ed8">83%→25%</span>
            <span class="kpi-delta">-58 pp</span>
          </div>
        </div>
      </div>

      <div class="row-card">
        <div class="row-img-wrap"><img src="{b3_abs}" /></div>
        <div class="row-info">
          <div>
            <div class="row-tag">ABSTRACT 抽象界面</div>
            <div class="row-title">4×4 抽象矩阵</div>
            <span class="badge-ok">双模型通关</span>
          </div>
          <div class="stat-stack">
            <div class="stat-card">
              <div class="stat-name">GPT-6.3-Astra</div>
              <div class="stat-num-row"><span class="stat-big" style="color:#166534">7/13</span><span class="stat-unit">Steps</span></div>
            </div>
            <div class="stat-card">
              <div class="stat-name">DeepSeek-Flash</div>
              <div class="stat-num-row"><span class="stat-big" style="color:#166534">9/13</span><span class="stat-unit">Steps</span></div>
            </div>
          </div>
          <div class="row-note">探 2 步悟出公式，零样本命中</div>
        </div>
      </div>

      <div class="bridge">↓ 同一隐藏规则与坐标热区，仅换逼真皮肤 ↓</div>

      <div class="row-card light">
        <div class="row-img-wrap"><img src="{b3_real}" /></div>
        <div class="row-info">
          <div>
            <div class="row-tag">REALISTIC 逼真界面</div>
            <div class="row-title">机舱航班选座</div>
            <span class="badge-no">双模型失败</span>
          </div>
          <div class="stat-stack">
            <div class="stat-card">
              <div class="stat-name">GPT-6.3-Astra</div>
              <div class="stat-num-row"><span class="stat-big" style="color:#991b1b">13/13</span><span class="stat-unit">耗尽</span></div>
            </div>
            <div class="stat-card">
              <div class="stat-name">DeepSeek-Flash</div>
              <div class="stat-num-row"><span class="stat-big" style="color:#991b1b">13/13</span><span class="stat-unit">耗尽</span></div>
            </div>
          </div>
          <div class="row-note">悟出规律后，仍回退直觉选座</div>
        </div>
      </div>
    </body></html>"""


def build_curve_html(arms: dict) -> str:
    mults = [1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 3.5]
    x0, x1 = 92, 956
    y0, y1 = 44, 588

    sx = lambda m: x0 + ((m - 1.0) / 2.5) * (x1 - x0)
    sy = lambda pct: y1 - (pct / 100.0) * (y1 - y0)

    series_meta = [
        ("Astra_Abstract", "GPT-6.3-Astra · Abstract", "100%", "12/12", "#0f766e", False, "circle"),
        ("Astra_Realistic", "GPT-6.3-Astra · Realistic", "75%", "9/12", "#d97706", True, "square"),
        ("DeepSeek_Abstract", "DeepSeek-Flash · Abstract", "83%", "10/12", "#1d4ed8", False, "circle"),
        ("DeepSeek_Realistic", "DeepSeek-Flash · Realistic", "25%", "3/12", "#b91c1c", True, "square"),
    ]

    grid_svg = [
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#1f2937" stroke-width="2"/>',
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#1f2937" stroke-width="2"/>',
    ]
    for pct in [0, 25, 50, 75, 100]:
        yy = sy(pct)
        if pct > 0:
            grid_svg.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="1.5"/>')
        grid_svg.append(f'<line x1="{x0-7}" y1="{yy:.1f}" x2="{x0}" y2="{yy:.1f}" stroke="#1f2937" stroke-width="2"/>')
        grid_svg.append(f'<text x="{x0-16}" y="{yy+7:.1f}" fill="#334155" font-size="20" font-weight="700" font-family="SF Mono,monospace" text-anchor="end">{pct}%</text>')

    for m in mults:
        xx = sx(m)
        if m > 1.0:
            grid_svg.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y1}" stroke="#f1f5f9" stroke-width="1.5" stroke-dasharray="5 5"/>')
        grid_svg.append(f'<line x1="{xx:.1f}" y1="{y1}" x2="{xx:.1f}" y2="{y1+7}" stroke="#1f2937" stroke-width="2"/>')
        grid_svg.append(f'<text x="{xx:.1f}" y="{y1+34}" fill="#334155" font-size="19" font-weight="700" font-family="SF Mono,monospace" text-anchor="middle">{m:g}×</text>')

    lines_svg = []
    for key, _label, _pct_str, _frac, color, dashed, marker in series_meta:
        eps = arms[key]
        pts, dots = [], []
        for m in mults:
            ok = sum(1 for e in eps if e["metrics"]["success"] and e["metrics"]["steps"] <= e["metrics"]["optimalSteps"] * m + 1e-9)
            pct = ok / len(eps) * 100.0
            px, py = sx(m), sy(pct)
            pts.append(f"{px:.1f},{py:.1f}")
            if marker == "circle":
                dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7.5" fill="#ffffff" stroke="{color}" stroke-width="3.8"/>')
            else:
                dots.append(f'<rect x="{px-6.5:.1f}" y="{py-6.5:.1f}" width="13" height="13" fill="#ffffff" stroke="{color}" stroke-width="3.6"/>')
            if m in (1.0, 1.5, 2.5, 3.5):
                dy = -19
                dx = 0
                if m == 1.0:
                    dx, dy = 28, -14
                    if key == "Astra_Abstract":
                        dx, dy = 26, -16
                elif key == "DeepSeek_Abstract" and m == 1.5:
                    dy = 34
                elif key == "Astra_Realistic" and m in (2.5, 3.5):
                    dy = 34
                dots.append(f'<text x="{px+dx:.1f}" y="{py+dy:.1f}" fill="{color}" font-size="21" font-weight="800" font-family="SF Mono,monospace" text-anchor="middle">{pct:.0f}%</text>')
        dash_attr = 'stroke-dasharray="11 7"' if dashed else ""
        lines_svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="4.5" {dash_attr} stroke-linejoin="round" stroke-linecap="round"/>')
        lines_svg.extend(dots)

    leg_cards = []
    for _key, label, pct_str, frac, color, dashed, _marker in series_meta:
        swatch_cls = "swatch dash" if dashed else "swatch"
        swatch_style = f"color:{color}" if dashed else f"background:{color}"
        leg_cards.append(f"""
        <div class="leg-card">
          <div class="leg-top">
            <span class="{swatch_cls}" style="{swatch_style}"></span>
            <span class="leg-label">{label}</span>
          </div>
          <div class="leg-bottom">
            <span class="leg-num" style="color:{color}">{pct_str}</span>
            <span class="leg-frac">{frac} 关</span>
          </div>
        </div>""")

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{
      margin:0; width:1080px; height:1440px; background:#ffffff; color:#111827;
      font-family:"PingFang SC",-apple-system,BlinkMacSystemFont,sans-serif;
      padding:32px 38px; box-sizing:border-box; display:flex; flex-direction:column; gap:15px;
    }}
    .top-meta {{
      display:flex; justify-content:space-between; align-items:center;
      border-bottom:2.5px solid #111827; padding-bottom:10px;
      font-family:"SF Mono",ui-monospace,monospace; font-size:21px; font-weight:700; color:#374151;
    }}
    h1 {{ margin:0; font-size:48px; font-weight:900; line-height:1.18; letter-spacing:-0.015em; color:#111827; }}
    .sub {{ font-size:21px; font-weight:600; color:#4b5563; margin-top:-6px; }}
    .leg-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
    .leg-card {{
      background:#f8fafc; border:1.5px solid #cbd5e1; border-radius:12px; padding:12px 18px;
      display:flex; flex-direction:column; gap:6px;
    }}
    .leg-top {{ display:flex; align-items:center; gap:10px; }}
    .swatch {{ width:32px; height:4.5px; border-radius:2px; flex-shrink:0; }}
    .swatch.dash {{ background:repeating-linear-gradient(90deg, currentColor 0 9px, transparent 9px 15px); height:4px; }}
    .leg-label {{ font-size:20px; font-weight:800; color:#1f2937; }}
    .leg-bottom {{ display:flex; align-items:baseline; justify-content:space-between; }}
    .leg-num {{ font-family:"SF Mono",monospace; font-size:42px; font-weight:900; line-height:1.05; }}
    .leg-frac {{ font-family:"SF Mono",monospace; font-size:20px; font-weight:700; color:#64748b; }}
    .chart-card {{
      background:#ffffff; border:1.5px solid #cbd5e1; border-radius:14px; padding:14px 10px 10px;
    }}
    .notes {{ display:flex; flex-direction:column; gap:12px; }}
    .note-box {{
      background:#f8fafc; border:1.5px solid #e2e8f0; border-left:6px solid #374151;
      border-radius:10px; padding:16px 20px; display:flex; align-items:baseline; gap:14px;
    }}
    .note-title {{ font-size:22px; font-weight:900; color:#111827; white-space:nowrap; }}
    .note-text {{ font-size:20px; font-weight:600; color:#334155; line-height:1.4; }}
    </style></head><body>
      <div class="top-meta">
        <span>Tiny Evals · Probe #001</span>
        <span>图 1 · 步数检查点曲线</span>
      </div>
      <h1>累计成功率随 Steps 预算的变化</h1>
      <div class="sub">横轴为理论最优盲探步数 S* 的倍数，纵轴为该步数内通关比例（实线 Abstract，虚线 Realistic）</div>
      <div class="leg-grid">{"".join(leg_cards)}</div>
      <div class="chart-card">
        <svg width="984" height="668" viewBox="0 0 984 668">
          {"".join(grid_svg)}
          {"".join(lines_svg)}
          <text x="524" y="656" fill="#1f2937" font-size="20" font-weight="700" text-anchor="middle">归一化步数检查点（Steps 预算 = k × 理论最优步数 S*）</text>
        </svg>
      </div>
      <div class="notes">
        <div class="note-box" style="border-left-color:#0f766e;">
          <span class="note-title" style="color:#0f766e;">瞬时适应</span>
          <span class="note-text">Astra 抽象组在 1.0× S* 即达 92%，1.25× 满贯 100%，几乎零冗余探测。</span>
        </div>
        <div class="note-box" style="border-left-color:#b91c1c;">
          <span class="note-title" style="color:#b91c1c;">逼真平台期</span>
          <span class="note-text">两条 Realistic 曲线在 2.0× S* 后走平，单纯增加 Steps 不再涨分。</span>
        </div>
        <div class="note-box" style="border-left-color:#1d4ed8;">
          <span class="note-title" style="color:#1d4ed8;">复发爬坡</span>
          <span class="note-text">DeepSeek 抽象组每逢新目标频发直觉回退，需 2.5× S* 方爬至 83%。</span>
        </div>
      </div>
    </body></html>"""


def build_matrix_html(arms: dict) -> str:
    task_labels = [
        ("A1_const_offset", "R1·L1", "A1", "常数平移偏移"),
        ("A2_mirror_x", "R1·L2", "A2", "水平镜像翻转"),
        ("B1_east_west_perm", "R1·L1", "B1", "东按西亮开关板"),
        ("B2_semantic_inversion", "R1·L1", "B2", "语义反转弹窗"),
        ("B3_geometric_rule_grid", "R1·L2", "B3", "隐藏几何规律矩阵"),
        ("C1_mirror_switchboard", "R1·L5", "C1", "镜像与错排开关"),
        ("A3_rotate90", "R2·L3", "A3", "中心 90° 旋转"),
        ("A4_step_drift", "R2·L4", "A4", "步数耦合漂移"),
        ("A5_piecewise_split", "R2·L5", "A5", "左右分屏反向"),
        ("B4_coupled_lights_out", "R2·L3", "B4", "3×3 耦合逻辑板"),
        ("B6_slider_crosswire", "R2·L4", "B6", "3×3 串线滑块"),
        ("C3_rotate_switchboard", "R2·L6", "C3", "90° 旋转与错排"),
    ]
    by_arm = {k: {e["metrics"]["taskId"]: e["metrics"] for e in eps} for k, eps in arms.items()}

    rows_html = []
    for idx, (tid, lvl, code, zh) in enumerate(task_labels):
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
        tag = '<span class="tag-both">双败</span>' if (ds_drop and as_drop) else ""
        rows_html.append(
            f'<tr{sep_cls}><td class="tname"><span class="lvl">{lvl}</span><span class="code">{code}</span><span class="zh">{zh}</span>{tag}</td>{"".join(cells)}</tr>'
        )

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{
      margin:0; width:1080px; height:1440px; background:#ffffff; color:#111827;
      font-family:"PingFang SC",-apple-system,BlinkMacSystemFont,sans-serif;
      padding:32px 38px; box-sizing:border-box; display:flex; flex-direction:column; gap:15px;
    }}
    .top-meta {{
      display:flex; justify-content:space-between; align-items:center;
      border-bottom:2.5px solid #111827; padding-bottom:10px;
      font-family:"SF Mono",ui-monospace,monospace; font-size:21px; font-weight:700; color:#374151;
    }}
    h1 {{ margin:0; font-size:48px; font-weight:900; line-height:1.18; letter-spacing:-0.015em; }}
    .sub {{ font-size:20px; font-weight:600; color:#4b5563; margin-top:-6px; }}
    table {{ width:100%; border-collapse:collapse; border-top:3px solid #111827; border-bottom:3px solid #111827; }}
    th {{
      font-size:19px; color:#1f2937; font-weight:800; text-align:center; padding:13px 6px;
      border-bottom:2px solid #9ca3af; background:#f8fafc; line-height:1.3;
    }}
    th:first-child {{ text-align:left; padding-left:12px; width:392px; }}
    td {{ padding:19.5px 8px; font-size:21px; border-bottom:1px solid #e5e7eb; }}
    tr.r2-sep td {{ border-top:2.5px dashed #64748b; }}
    .tname {{ padding-left:10px; white-space:nowrap; }}
    .lvl {{
      font-family:"SF Mono",monospace; font-size:15px; font-weight:700; color:#475569;
      background:#f1f5f9; border:1px solid #cbd5e1; padding:3px 7px; border-radius:5px; margin-right:8px;
    }}
    .code {{ font-family:"SF Mono",monospace; font-size:21px; font-weight:800; color:#0f172a; margin-right:6px; }}
    .zh {{ font-weight:700; color:#111827; font-size:22px; }}
    .tag-both {{
      display:inline-block; margin-left:8px; background:#fee2e2; color:#991b1b; border:1px solid #fca5a5;
      font-size:15px; font-weight:800; padding:2px 7px; border-radius:5px; vertical-align:middle;
    }}
    .cell {{ text-align:center; font-family:"SF Mono",monospace; font-weight:800; font-size:23px; }}
    .cell.pass {{ background:#f0fdf4; color:#166534; }}
    .cell.fail {{ background:#fef2f2; color:#991b1b; }}
    tfoot td {{
      background:#f8fafc; font-family:"SF Mono",monospace; font-weight:900; font-size:28px;
      color:#111827; border-top:2.5px solid #1f2937; border-bottom:none; text-align:center; padding:18px 6px;
    }}
    tfoot td:first-child {{ text-align:left; padding-left:12px; font-family:"PingFang SC",-apple-system,sans-serif; font-size:23px; }}
    .tfoot-sub {{ display:block; font-size:17px; font-weight:700; color:#64748b; margin-top:2px; }}
    .sum-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; flex:1; }}
    .sum-card {{
      background:#f8fafc; border:1.5px solid #cbd5e1; border-radius:12px; padding:18px 22px;
      display:flex; flex-direction:column; justify-content:space-between; gap:8px;
    }}
    .sum-title {{ font-size:22px; font-weight:900; color:#111827; }}
    .sum-kpis {{ display:flex; align-items:baseline; gap:18px; font-family:"SF Mono",monospace; }}
    .sum-big {{ font-size:32px; font-weight:900; line-height:1.1; }}
    .sum-sub {{ font-size:17px; font-weight:700; color:#64748b; }}
    .sum-body {{ font-size:19px; font-weight:600; color:#334155; line-height:1.42; }}
    </style></head><body>
      <div class="top-meta">
        <span>Tiny Evals · Probe #001</span>
        <span>图 2 · 12 关完整对照表</span>
      </div>
      <h1>12 项反常 UI 任务逐关战绩</h1>
      <div class="sub">格内为消耗 Steps / 上限；R1 基础预算（4k / medium），R2 高推理预算（16k / high，Seed = 42）</div>
      <table>
        <thead>
          <tr>
            <th>任务与难度分级</th>
            <th>DeepSeek<br>Abstract</th>
            <th>DeepSeek<br>Realistic</th>
            <th>Astra<br>Abstract</th>
            <th>Astra<br>Realistic</th>
          </tr>
        </thead>
        <tbody>{"".join(rows_html)}</tbody>
        <tfoot>
          <tr>
            <td>总成功率 SR（12 关）</td>
            <td style="color:#1d4ed8">83%<span class="tfoot-sub">10 / 12 关</span></td>
            <td style="color:#b91c1c">25%<span class="tfoot-sub">3 / 12 关</span></td>
            <td style="color:#0f766e">100%<span class="tfoot-sub">12 / 12 关</span></td>
            <td style="color:#b45309">75%<span class="tfoot-sub">9 / 12 关</span></td>
          </tr>
        </tfoot>
      </table>
      <div class="sum-grid">
        <div class="sum-card">
          <div class="sum-title">空间偏移类（Track A / C · 7 关）</div>
          <div class="sum-kpis">
            <span class="sum-big" style="color:#0f766e">Astra 7/7</span>
            <span class="sum-big" style="color:#b91c1c">DS 6→2</span>
          </div>
          <div class="sum-body">Astra 在两种皮肤下均保持满分不变性；DeepSeek 逼真下锐减。</div>
        </div>
        <div class="sum-card">
          <div class="sum-title">多变量因果类（Track B · 5 关）</div>
          <div class="sum-kpis">
            <span class="sum-big" style="color:#b45309">Astra 5→2</span>
            <span class="sum-big" style="color:#b91c1c">DS 4→1</span>
          </div>
          <div class="sum-body">换逼真皮肤后双模型大幅失灵，B3 选座与 B6 滑块均耗尽 Steps。</div>
        </div>
      </div>
    </body></html>"""


def build_contrast_html() -> str:
    b6_abs = b64_png(IMG_DIR / "B6_slider_crosswire_abstract.png")
    b6_real = b64_png(IMG_DIR / "B6_slider_crosswire_realistic.png")
    b4_abs = b64_png(IMG_DIR / "B4_coupled_lights_out_abstract.png")
    b4_real = b64_png(IMG_DIR / "B4_coupled_lights_out_realistic.png")

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{
      margin:0; width:1080px; height:1440px; background:#ffffff; color:#111827;
      font-family:"PingFang SC",-apple-system,BlinkMacSystemFont,sans-serif;
      padding:32px 38px; box-sizing:border-box; display:flex; flex-direction:column; gap:16px;
    }}
    .top-meta {{
      display:flex; justify-content:space-between; align-items:center;
      border-bottom:2.5px solid #111827; padding-bottom:10px;
      font-family:"SF Mono",ui-monospace,monospace; font-size:21px; font-weight:700; color:#374151;
    }}
    h1 {{ margin:0; font-size:46px; font-weight:900; line-height:1.18; letter-spacing:-0.015em; }}
    .sub {{ font-size:20px; font-weight:600; color:#4b5563; margin-top:-6px; }}
    .case-block {{
      background:#f8fafc; border:1.5px solid #cbd5e1; border-radius:14px; padding:18px 20px;
      display:flex; flex-direction:column; gap:14px; flex:1; justify-content:space-between;
    }}
    .case-head {{
      display:flex; justify-content:space-between; align-items:center;
      border-bottom:1.5px solid #e2e8f0; padding-bottom:10px;
    }}
    .case-title {{ font-size:27px; font-weight:900; color:#111827; }}
    .case-badge {{
      font-family:"SF Mono",monospace; font-size:18px; font-weight:800;
      background:#e2e8f0; color:#1e293b; padding:5px 12px; border-radius:7px;
    }}
    .pair {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; }}
    .shot-card {{
      background:#ffffff; border:1.5px solid #cbd5e1; border-radius:10px; overflow:hidden;
      display:flex; flex-direction:column;
    }}
    .shot-head {{
      padding:10px 14px; display:flex; justify-content:space-between; align-items:center;
      border-bottom:1.5px solid #e2e8f0; background:#ffffff;
    }}
    .shot-name {{ font-size:21px; font-weight:800; color:#111827; }}
    .shot-img {{ width:100%; height:294px; object-fit:contain; display:block; background:#0b1120; }}
    .shot-card.light .shot-img {{ background:#f3f5f9; }}
    .shot-bar {{
      padding:10px 14px; font-family:"SF Mono",monospace; font-size:21px; font-weight:900;
      text-align:center; border-top:1.5px solid #e2e8f0;
    }}
    .bar-ok {{ background:#dcfce7; color:#166534; }}
    .bar-no {{ background:#fee2e2; color:#991b1b; }}
    .bar-mix {{ background:#fef3c7; color:#92400e; }}
    .case-note {{
      font-size:20px; font-weight:700; color:#334155; line-height:1.42;
      background:#ffffff; border:1.5px solid #e2e8f0; border-radius:9px; padding:12px 16px;
    }}
    </style></head><body>
      <div class="top-meta">
        <span>Tiny Evals · Probe #001</span>
        <span>图 3 · 同规则双皮肤视觉对照</span>
      </div>
      <h1>同一隐藏规则，换逼真皮肤即失灵</h1>
      <div class="sub">两项 R2 高难多变量因果任务：底层矩阵、坐标热区与 Seed 完全一致，仅替换界面视觉语义</div>

      <div class="case-block">
        <div class="case-head">
          <div class="case-title">对照一 · B6：3×3 零对角串线滑块</div>
          <span class="case-badge">R2·L4 · 预算 24 Steps</span>
        </div>
        <div class="pair">
          <div class="shot-card">
            <div class="shot-head"><span class="shot-name">Abstract · 抽象串线通道</span></div>
            <img class="shot-img" src="{b6_abs}" />
            <div class="shot-bar bar-ok">双通关 · Astra 6/24 · DS 8/24</div>
          </div>
          <div class="shot-card light">
            <div class="shot-head"><span class="shot-name">Realistic · macOS 系统设置</span></div>
            <img class="shot-img" src="{b6_real}" />
            <div class="shot-bar bar-no">双失败 · 均耗尽 24/24 Steps</div>
          </div>
        </div>
        <div class="case-note">抽象版双模型均以 1.00 最优效率解出 3×3 耦合矩阵；换成真实亮度/音量滑块且隐去文字变动提示后，双模型均反复退回语义直觉并失忆。</div>
      </div>

      <div class="case-block">
        <div class="case-head">
          <div class="case-title">对照二 · B4：3×3 耦合开关矩阵</div>
          <span class="case-badge">R2·L3 · 预算 18 Steps</span>
        </div>
        <div class="pair">
          <div class="shot-card">
            <div class="shot-head"><span class="shot-name">Abstract · 抽象逻辑开关板</span></div>
            <img class="shot-img" src="{b4_abs}" />
            <div class="shot-bar bar-ok">双通关 · Astra 7/18 · DS 5/18</div>
          </div>
          <div class="shot-card light">
            <div class="shot-head"><span class="shot-name">Realistic · 机房配电断路器</span></div>
            <img class="shot-img" src="{b4_real}" />
            <div class="shot-bar bar-mix">Astra 18/18 失败 · DS 5/18 逆袭</div>
          </div>
        </div>
        <div class="case-note">换成机房断路器皮肤后，Astra 因旧帧滑出 3 帧窗口遗忘早期耦合拓扑并陷入死循环；DeepSeek 凭单步盲探反超通关。</div>
      </div>
    </body></html>"""


def build_patterns_html() -> str:
    return """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {
      margin:0; width:1080px; height:1440px; background:#ffffff; color:#111827;
      font-family:"PingFang SC",-apple-system,BlinkMacSystemFont,sans-serif;
      padding:32px 38px; box-sizing:border-box; display:flex; flex-direction:column; gap:15px;
    }
    .top-meta {
      display:flex; justify-content:space-between; align-items:center;
      border-bottom:2.5px solid #111827; padding-bottom:10px;
      font-family:"SF Mono",ui-monospace,monospace; font-size:21px; font-weight:700; color:#374151;
    }
    h1 { margin:0; font-size:48px; font-weight:900; line-height:1.18; letter-spacing:-0.015em; }
    .sub { font-size:20px; font-weight:600; color:#4b5563; margin-top:-6px; }
    .stack { display:flex; flex-direction:column; gap:16px; flex:1; justify-content:space-between; }
    .card {
      border:1.5px solid #cbd5e1; border-left:7px solid #334155; border-radius:12px;
      padding:16px 22px; background:#f8fafc; display:flex; flex-direction:column; gap:10px; flex:1; justify-content:space-between;
    }
    .chead { display:flex; justify-content:space-between; align-items:center; }
    .chead h2 { margin:0; font-size:26px; font-weight:900; color:#111827; }
    .tag { font-family:"SF Mono",monospace; font-size:18px; padding:5px 12px; border-radius:7px; font-weight:800; }
    .t-ok { background:#dcfce7; color:#166534; }
    .t-blue { background:#dbeafe; color:#1d4ed8; }
    .t-amb { background:#fef3c7; color:#92400e; }
    .t-red { background:#fee2e2; color:#991b1b; }
    .desc { font-size:19.5px; font-weight:600; color:#334155; line-height:1.42; }
    </style></head><body>
      <div class="top-meta">
        <span>Tiny Evals · Probe #001</span>
        <span>图 4 · 四类典型行为与失效模式</span>
      </div>
      <h1>48 条轨迹归纳的四类核心机理</h1>
      <div class="sub">除总成功率外，将交互轨迹抽象为四类可观测行为模式，定位工作记忆与先验抑制短板</div>
      <div class="stack">
        <div class="card" style="border-left-color:#0f766e;">
          <div class="chead"><h2>01 瞬时适应（稳定保持逆变换）</h2><span class="tag t-ok">代表：Astra · Track A</span></div>
          <svg width="950" height="92" viewBox="0 0 950 92">
            <rect x="2" y="8" width="276" height="76" rx="10" fill="#ffffff" stroke="#94a3b8" stroke-width="1.8"/>
            <text x="140" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#111827">Step 1 主动探测</text>
            <text x="140" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#475569">观测坐标残差 Δ</text>
            <path d="M278 46 L326 46" stroke="#0f766e" stroke-width="3.5"/>
            <polygon points="334,46 320,38 320,54" fill="#0f766e"/>
            <rect x="336" y="8" width="278" height="76" rx="10" fill="#f0fdf4" stroke="#0f766e" stroke-width="2.2"/>
            <text x="475" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#0f766e">归纳解析公式 T⁻¹</text>
            <text x="475" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#166534">旋转 / 漂移 / 镜像</text>
            <path d="M614 46 L662 46" stroke="#0f766e" stroke-width="3.5"/>
            <polygon points="670,46 656,38 656,54" fill="#0f766e"/>
            <rect x="672" y="8" width="276" height="76" rx="10" fill="#ecfdf5" stroke="#0f766e" stroke-width="2.2"/>
            <text x="810" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#166534">T1 → T2 → T3 → T4</text>
            <text x="810" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#166534">连续 0~1px 零样本命中</text>
          </svg>
          <div class="desc">仅需 1~2 步探针即锁定空间变换式，并在无网格 Realistic 网页中持续保持逆变换，不向直觉回退。</div>
        </div>

        <div class="card" style="border-left-color:#1d4ed8;">
          <div class="chead"><h2>02 快速视觉反射复发（System-1 覆写）</h2><span class="tag t-blue">代表：DeepSeek · A1/A4</span></div>
          <svg width="950" height="92" viewBox="0 0 950 92">
            <rect x="2" y="8" width="276" height="76" rx="10" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
            <text x="140" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#1d4ed8">Step 16（46.7s）</text>
            <text x="140" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#334155">算出 22·t+28 命中 T3</text>
            <path d="M278 46 L326 46" stroke="#b91c1c" stroke-width="3.5" stroke-dasharray="8 5"/>
            <polygon points="334,46 320,38 320,54" fill="#b91c1c"/>
            <rect x="336" y="8" width="278" height="76" rx="10" fill="#fef2f2" stroke="#b91c1c" stroke-width="2.2"/>
            <text x="475" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#991b1b">Step 17（0.8s 反射）</text>
            <text x="475" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#991b1b">T4 刷新 → 直觉直点</text>
            <path d="M614 46 L662 46" stroke="#b91c1c" stroke-width="3.5"/>
            <polygon points="670,46 656,38 656,54" fill="#b91c1c"/>
            <rect x="672" y="8" width="276" height="76" rx="10" fill="#ffffff" stroke="#94a3b8" stroke-width="1.8"/>
            <text x="810" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#111827">偏出 407px 脱靶</text>
            <text x="810" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#475569">被迫重新慢思考推导</text>
          </svg>
          <div class="desc">即便给出 16k 思考预算，新目标出现仍会瞬间触发 &lt;1s 直觉点击，导致零样本迁移率偏低、需多倍步数爬坡。</div>
        </div>

        <div class="card" style="border-left-color:#d97706;">
          <div class="chead"><h2>03 逼真界面诱发世界模型失忆</h2><span class="tag t-amb">代表：双模型 · B3/B6</span></div>
          <svg width="950" height="92" viewBox="0 0 950 92">
            <rect x="2" y="8" width="276" height="76" rx="10" fill="#f0fdf4" stroke="#0f766e" stroke-width="2"/>
            <text x="140" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#166534">早期探测（Step 1~4）</text>
            <text x="140" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#334155">正确写出映射/耦合式</text>
            <path d="M278 46 L326 46" stroke="#d97706" stroke-width="3.5"/>
            <polygon points="334,46 320,38 320,54" fill="#d97706"/>
            <rect x="336" y="8" width="278" height="76" rx="10" fill="#fef3c7" stroke="#d97706" stroke-width="2.2"/>
            <text x="475" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#92400e">语义锚定 + 无文字 Diff</text>
            <text x="475" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#78350f">旧帧滑出 3 帧窗口</text>
            <path d="M614 46 L662 46" stroke="#b91c1c" stroke-width="3.5"/>
            <polygon points="670,46 656,38 656,54" fill="#b91c1c"/>
            <rect x="672" y="8" width="276" height="76" rx="10" fill="#fef2f2" stroke="#b91c1c" stroke-width="2"/>
            <text x="810" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#991b1b">平台锁死耗尽预算</text>
            <text x="810" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#991b1b">2.0× S* 后零进展</text>
          </svg>
          <div class="desc">逼真控件自带强语义先验（选座/亮度/断路器）且无文字变化提示，多变量耦合关系在长步数内迅速流失。</div>
        </div>

        <div class="card" style="border-left-color:#b91c1c;">
          <div class="chead"><h2>04 点击反馈实体化幻觉</h2><span class="tag t-red">代表：DeepSeek · 逼真 A3/A5</span></div>
          <svg width="950" height="92" viewBox="0 0 950 92">
            <rect x="2" y="8" width="276" height="76" rx="10" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
            <text x="140" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#1d4ed8">点击蓝色审批按钮</text>
            <text x="140" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#334155">无网格 · 未触发</text>
            <path d="M278 46 L326 46" stroke="#475569" stroke-width="3.5"/>
            <polygon points="334,46 320,38 320,54" fill="#475569"/>
            <rect x="336" y="8" width="278" height="76" rx="10" fill="#ffffff" stroke="#2563eb" stroke-width="2"/>
            <text x="475" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#1d4ed8">空白处出现蓝涟漪</text>
            <text x="475" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#475569">无坐标数字提示</text>
            <path d="M614 46 L662 46" stroke="#b91c1c" stroke-width="3.5" stroke-dasharray="8 5"/>
            <polygon points="670,46 656,38 656,54" fill="#b91c1c"/>
            <rect x="672" y="8" width="276" height="76" rx="10" fill="#fef2f2" stroke="#b91c1c" stroke-width="2.2"/>
            <text x="810" y="39" font-size="21" font-weight="800" text-anchor="middle" fill="#991b1b">误判为“移动控件”</text>
            <text x="810" y="67" font-size="18" font-weight="600" text-anchor="middle" fill="#991b1b">把真按钮当诱饵满屏追</text>
          </svg>
          <div class="desc">去掉刻度网格后，模型不再把偏移落点理解为坐标变换，而是实体化为页面上不断瞬移的隐藏控件。</div>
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
        ("fig1_sr_vs_step_curve.png", 1080, 1440, build_curve_html(arms)),
        ("fig2_task_matrix.png", 1080, 1440, build_matrix_html(arms)),
        ("fig3_ab_visual_contrast.png", 1080, 1440, build_contrast_html()),
        ("fig4_failure_patterns.png", 1080, 1440, build_patterns_html()),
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
