#!/usr/bin/env python3
"""Merge Hard Suite shards and print complete Round 1 + Round 2 (48-episode) analysis."""

import json
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "results"


def merge_hard_deepseek_realistic():
    merged_dir = BASE / "hard_deepseek_realistic_merged"
    (merged_dir / "frames").mkdir(parents=True, exist_ok=True)
    shard_sources = [
        ("hard_deepseek_realistic", ["A3_rotate90", "A4_step_drift"]),
        ("hard_deepseek_realistic_p2", ["A5_piecewise_split"]),
        ("hard_deepseek_realistic_p3", ["B4_coupled_lights_out"]),
        ("hard_deepseek_realistic_p4", ["B6_slider_crosswire", "C3_rotate_switchboard"]),
    ]
    merged_eps = []
    for folder, tids in shard_sources:
        eps = json.loads((BASE / folder / "report.json").read_text(encoding="utf-8"))["episodes"]
        by_id = {e["metrics"]["taskId"]: e for e in eps}
        for tid in tids:
            merged_eps.append(by_id[tid])
            src_f = BASE / folder / "frames" / f"{tid}_realistic_s42"
            dst_f = merged_dir / "frames" / f"{tid}_realistic_s42"
            if src_f.exists():
                if dst_f.exists():
                    shutil.rmtree(dst_f)
                shutil.copytree(src_f, dst_f)
    (merged_dir / "report.json").write_text(
        json.dumps({"episodes": merged_eps}, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return merged_eps


def load(folder: str):
    return json.loads((BASE / folder / "report.json").read_text(encoding="utf-8"))["episodes"]


def summarize(label: str, eps: list):
    n = len(eps)
    wins = sum(1 for e in eps if e["metrics"]["success"])
    sr = wins / n
    eff = sum(e["metrics"]["efficiency"] for e in eps) / n
    ptr = sum(e["metrics"]["priorTrapRate"] for e in eps) / n
    steps = sum(e["metrics"]["steps"] for e in eps) / n
    zsts = [e["metrics"]["zeroShotTransfer"] for e in eps if e["metrics"]["zeroShotTransfer"] is not None]
    zst = sum(zsts) / len(zsts) if zsts else None
    fb = sum(sum(1 for l in e["agent_logs"] if not l["action"].get("parse_ok", True)) for e in eps)
    tot = sum(len(e["agent_logs"]) for e in eps)
    z_s = f"{zst*100:5.1f}%" if zst is not None else "   —  "
    print(
        f"{label:34s} | SR={sr*100:5.1f}% ({wins:2d}/{n:2d}) | Eff={eff:.2f} | "
        f"PTR={ptr*100:5.1f}% | ZST={z_s} | Steps={steps:4.1f} | FB={fb:2d}/{tot}"
    )


def main():
    r1_ds_abs = load("exp_deepseek_abstract")
    r1_ds_real = load("exp_deepseek_realistic")
    r1_as_abs = load("exp_astra_abstract")
    a2_blind = load("exp_astra_abstract_a2_blind")[0]
    r1_as_abs = [a2_blind if e["metrics"]["taskId"] == "A2_mirror_x" else e for e in r1_as_abs]
    r1_as_real = load("exp_astra_realistic")

    r2_ds_abs = load("hard_deepseek_abstract")
    r2_ds_real = merge_hard_deepseek_realistic()
    r2_as_abs = load("hard_astra_abstract")
    r2_as_real = load("hard_astra_realistic")

    print("\n=== ROUND 2: HARD SUITE (L3-L6, HIGH REASONING BUDGET) ===")
    summarize("DeepSeek-Flash 16k (Abstract)", r2_ds_abs)
    summarize("DeepSeek-Flash 16k (Realistic)", r2_ds_real)
    summarize("GPT-6.3-Astra high (Abstract)", r2_as_abs)
    summarize("GPT-6.3-Astra high (Realistic)", r2_as_real)

    print("\n=== ROUND 2 PER-TASK MATRIX ===")
    for i in range(6):
        tid = r2_ds_abs[i]["metrics"]["taskId"]
        cols = []
        for eps in (r2_ds_abs, r2_ds_real, r2_as_abs, r2_as_real):
            m = eps[i]["metrics"]
            fb = sum(1 for l in eps[i]["agent_logs"] if not l["action"].get("parse_ok", True))
            tag = "PASS" if m["success"] else "FAIL"
            cols.append(f"{tag} {m['steps']:2d}/{m['budget']:2d} (PTR={int(round(m['priorTrapRate']*100)):3d}%,fb={fb})")
        print(f"{tid:22s} | " + " | ".join(cols))

    print("\n=== GRAND TOTAL: ALL 12 TASKS (48 REAL-BROWSER EPISODES) ===")
    summarize("DeepSeek-Flash ALL (Abstract)", r1_ds_abs + r2_ds_abs)
    summarize("DeepSeek-Flash ALL (Realistic)", r1_ds_real + r2_ds_real)
    summarize("GPT-6.3-Astra ALL (Abstract)", r1_as_abs + r2_as_abs)
    summarize("GPT-6.3-Astra ALL (Realistic)", r1_as_real + r2_as_real)


if __name__ == "__main__":
    main()
