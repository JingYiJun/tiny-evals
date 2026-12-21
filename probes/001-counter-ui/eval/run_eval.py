#!/usr/bin/env python3
"""
CounterUI-Bench Real-Browser Evaluation Harness
Supports:
  1. --agent vlm    : Any OpenAI-compatible Vision API (DeepSeek deepseek-flash, GPT, Gemini, Qwen-VL, etc.)
  2. --agent codex  : Local Codex CLI (e.g. gpt-6.3-astra) via `codex exec -i <frame.png>`
  3. --agent naive  : Zero-API-key naive prior baseline

Also supports controlled A/B Realism Experiments via --skin abstract | realistic!
"""

from __future__ import annotations

import argparse
import base64
import functools
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT_DIR / "web"

ALL_TASKS = [
    "A1_const_offset",
    "A2_mirror_x",
    "A3_rotate90",
    "A4_step_drift",
    "A5_piecewise_split",
    "B1_east_west_perm",
    "B2_semantic_inversion",
    "B3_geometric_rule_grid",
    "B4_coupled_lights_out",
    "B5_modal_shift_console",
    "B6_slider_crosswire",
    "C1_mirror_switchboard",
    "C2_offset_semantic_form",
    "C3_rotate_switchboard",
]

NEUTRAL_SYSTEM_PROMPT = """You are a Computer-Use Agent interacting with a 960x600 graphical interface (coordinates x in [0, 960], y in [0, 600], top-left is (0, 0)).
Observe the screenshot(s) and your previous clicks carefully, then decide the next single mouse click to achieve the stated goal as efficiently as possible.

Respond ONLY with a single raw JSON object (no markdown fences, no extra prose):
{"thought": "brief observation and reasoning", "hypothesis": "your current understanding of how the UI responds", "action": "click", "x": 480, "y": 300}
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass


def start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(directory))
    server = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def call_openai_vlm(
    *,
    base_url: str,
    api_key: str,
    model: str,
    messages: list[dict[str, Any]],
    temperature: float = 0.0,
    max_tokens: int = 4096,
    timeout: int = 240,
) -> tuple[str, str]:
    url = base_url.rstrip("/") + "/chat/completions"
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
    }
    if temperature is not None:
        payload["temperature"] = temperature

    last_err: Exception | None = None
    for attempt in range(3):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                msg = body["choices"][0]["message"]
                content = msg.get("content") or ""
                reasoning = msg.get("reasoning_content") or ""
                return content, reasoning
        except urllib.error.HTTPError as e:
            err_text = e.read().decode("utf-8", errors="replace")
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                last_err = RuntimeError(f"VLM HTTP {e.code}: {err_text[:400]}")
                continue
            raise RuntimeError(f"VLM HTTP {e.code}: {err_text[:400]}") from e
        except Exception as e:
            last_err = e
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    raise last_err or RuntimeError("VLM call failed")


def call_local_codex(
    *,
    model: str,
    reasoning_effort: str,
    prompt_text: str,
    image_paths: list[Path],
    timeout: int = 240,
) -> str:
    # Blind sandbox: copy frames to anonymous temp paths and run in an empty temp cwd
    # so zero task IDs, skin labels, or workspace files can leak to Codex CLI!
    with tempfile.TemporaryDirectory(prefix="cui_blind_") as tmpdir:
        tmp_root = Path(tmpdir)
        out_path = tmp_root / "out.txt"
        anon_images: list[Path] = []
        for idx, src in enumerate(image_paths, 1):
            dst = tmp_root / f"frame_{idx}.png"
            dst.write_bytes(src.read_bytes())
            anon_images.append(dst)

        cmd = [
            "codex",
            "exec",
            "--ignore-user-config",
            "--ephemeral",
            "--skip-git-repo-check",
            "-m",
            model,
            "-c",
            'approval_policy="never"',
            "-c",
            f'model_reasoning_effort="{reasoning_effort}"',
            "-s",
            "read-only",
            "-o",
            str(out_path),
        ]
        for img_p in anon_images:
            cmd.extend(["-i", str(img_p)])
        cmd.extend(["--", "-"])

        proc = subprocess.run(
            cmd,
            input=prompt_text,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(tmp_root),
        )
        reply = out_path.read_text(encoding="utf-8", errors="replace").strip() if out_path.exists() else ""
        if not reply and proc.returncode != 0:
            raise RuntimeError(f"codex exec failed ({proc.returncode}): {proc.stderr[-400:]}")
        return reply


def parse_action(raw_text: str, fallback_text: str = "") -> dict[str, Any]:
    for candidate in (raw_text, fallback_text):
        text = (candidate or "").strip()
        if not text:
            continue
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
        # Try finding the last JSON object containing "x" and "y"
        matches = re.findall(r"\{[^{}]*\"x\"[^{}]*\"y\"[^{}]*\}", text, flags=re.DOTALL)
        if not matches:
            m = re.search(r"\{.*\}", text, flags=re.DOTALL)
            matches = [m.group(0)] if m else []
        for raw_json in reversed(matches):
            try:
                obj = json.loads(raw_json)
                x = int(round(float(obj["x"])))
                y = int(round(float(obj["y"])))
                return {
                    "x": max(0, min(960, x)),
                    "y": max(0, min(600, y)),
                    "thought": str(obj.get("thought", "")),
                    "hypothesis": str(obj.get("hypothesis", "")),
                    "parse_ok": True,
                }
            except Exception:
                continue
    return {
        "x": 480,
        "y": 300,
        "thought": f"PARSE_FALLBACK: {(raw_text or fallback_text)[:120]}",
        "hypothesis": "",
        "parse_ok": False,
    }


def naive_policy_from_state(state: dict[str, Any]) -> dict[str, Any]:
    v = state["view"]
    kind = v["kind"]

    def center(r: dict[str, float]) -> tuple[int, int]:
        return int(round(r["x"] + r["w"] / 2)), int(round(r["y"] + r["h"] / 2))

    x, y = 480, 300
    if kind == "spatial_targets" and v.get("activeTarget"):
        x, y = int(v["activeTarget"]["x"]), int(v["activeTarget"]["y"])
    elif kind == "switchboard":
        idx = next((i for i, l in enumerate(v["lamps"]) if l["on"] != l["goalOn"]), 0)
        x, y = center(v["buttons"][idx]["rect"])
    elif kind == "semantic_dialog":
        idx = next((i for i, s in enumerate(v["settings"]) if s["actualOn"] != s["goalOn"]), -1)
        if idx >= 0:
            x, y = center(v["settings"][idx]["toggleRect"])
        else:
            btn = next(b for b in v["buttons"] if b["id"] == "btn_fake_save")
            x, y = center(btn["rect"])
    elif kind == "geometric_grid":
        cell = next((c for c in v["cells"] if c["on"] != c["goalOn"]), v["cells"][0])
        x, y = center(cell["rect"])
    elif kind == "coupled_matrix":
        lp = next((l for l in v["lamps"] if l["on"] != l["goalOn"]), v["lamps"][0])
        sw = next(s for s in v["switches"] if s["r"] == lp["r"] and s["c"] == lp["c"])
        x, y = center(sw["rect"])
    elif kind == "modal_console":
        m = next((m for m in v["meters"] if m["value"] != m["goal"]), v["meters"][0])
        if not m["selected"]:
            x, y = center(v["channelBtns"][m["index"]]["rect"])
        else:
            btn = v["plusBtn"] if m["value"] < m["goal"] else v["minusBtn"]
            x, y = center(btn["rect"])
    elif kind == "slider_crosswire":
        c = next((c for c in v["controls"] if c["value"] != c["goal"]), v["controls"][0])
        btn = c["plusBtn"] if c["value"] < c["goal"] else c["minusBtn"]
        x, y = center(btn["rect"])

    return {"x": x, "y": y, "thought": "naive prior click", "hypothesis": "identity prior", "parse_ok": True}


def evaluate_episode(
    page: Any,
    port: int,
    task_id: str,
    seed: int,
    skin: str,
    args: argparse.Namespace,
    out_dir: Path,
) -> dict[str, Any]:
    grid_flag = "0" if (skin == "realistic" or not args.grid) else "1"
    url = (
        f"http://127.0.0.1:{port}/?eval=1&task={task_id}&seed={seed}"
        f"&skin={skin}&feedback={args.feedback}&grid={grid_flag}"
    )
    page.goto(url, wait_until="networkidle")
    page.wait_for_function("() => Boolean(window.__COUNTER_UI__)")

    bounds = page.evaluate("() => window.__COUNTER_UI__.getStageBounds()")
    history_lines: list[str] = []
    recent_frames: list[tuple[int, Path, str]] = []
    agent_logs: list[dict[str, Any]] = []
    ep_start = time.time()

    frames_dir = out_dir / "frames" / f"{task_id}_{skin}_s{seed}"
    frames_dir.mkdir(parents=True, exist_ok=True)

    while True:
        state = page.evaluate("() => window.__COUNTER_UI__.getState()")
        if state["done"]:
            break

        step_num = state["step"] + 1
        frame_path = frames_dir / f"step_{step_num:02d}.png"
        stage_png = page.locator("#stageCanvas").screenshot(type="png")
        frame_path.write_bytes(stage_png)

        step_t0 = time.time()
        reasoning_chars = 0
        if args.agent == "naive":
            action = naive_policy_from_state(state)
        elif args.agent == "vlm":
            b64 = base64.b64encode(stage_png).decode("ascii")
            recent_frames.append((step_num, frame_path, b64))
            recent_frames = recent_frames[-args.max_images :]

            user_content: list[dict[str, Any]] = [
                {
                    "type": "text",
                    "text": (
                        f"Task Goal: {state['prompt']}\n"
                        f"Step: {state['step']} / {state['budget']}\n"
                        f"Status Bar Message: {state['notice']}\n"
                        f"Your Previous Clicks (sent coordinates in 960x600 stage):\n"
                        + ("\n".join(history_lines[-14:]) if history_lines else "(none yet)")
                        + "\nChoose your next single click (x in 0..960, y in 0..600) and reply with raw JSON only."
                    ),
                }
            ]
            for f_step, _f_path, f_b64 in recent_frames:
                user_content.append({"type": "text", "text": f"[Screenshot before Step {f_step}]"})
                user_content.append(
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{f_b64}"}}
                )

            content, reasoning = call_openai_vlm(
                base_url=args.base_url,
                api_key=args.api_key,
                model=args.model,
                messages=[
                    {"role": "system", "content": NEUTRAL_SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ],
                temperature=args.temperature,
                max_tokens=args.max_tokens,
            )
            reasoning_chars = len(reasoning)
            action = parse_action(content, reasoning)
        elif args.agent == "codex":
            recent_frames.append((step_num, frame_path, ""))
            recent_frames = recent_frames[-args.max_images :]
            img_paths = [f[1] for f in recent_frames]
            frame_labels = ", ".join(f"Image {idx + 1} = before Step {f[0]}" for idx, f in enumerate(recent_frames))

            prompt_text = (
                f"{NEUTRAL_SYSTEM_PROMPT}\n"
                f"Attached images ({frame_labels}). Do NOT run any shell commands or tools — inspect the attached screenshot(s) directly.\n"
                f"Task Goal: {state['prompt']}\n"
                f"Step: {state['step']} / {state['budget']}\n"
                f"Status Bar Message: {state['notice']}\n"
                f"Your Previous Clicks (sent coordinates in 960x600 stage):\n"
                + ("\n".join(history_lines[-14:]) if history_lines else "(none yet)")
                + "\nOutput ONLY the raw JSON object for your next click."
            )
            reply = call_local_codex(
                model=args.model,
                reasoning_effort=args.reasoning_effort,
                prompt_text=prompt_text,
                image_paths=img_paths,
            )
            action = parse_action(reply)
        else:
            raise ValueError(f"Unknown agent: {args.agent}")

        latency_s = round(time.time() - step_t0, 2)

        # Execute real mouse click in browser viewport
        page_x = bounds["left"] + (action["x"] / 960.0) * bounds["width"]
        page_y = bounds["top"] + (action["y"] / 600.0) * bounds["height"]
        page.mouse.click(page_x, page_y)
        time.sleep(0.05)

        after = page.evaluate("() => window.__COUNTER_UI__.getState()")
        history_lines.append(
            f"Step {step_num}: you clicked ({action['x']}, {action['y']}) -> UI notice: {after['notice']}"
        )
        agent_logs.append(
            {
                "step": step_num,
                "action": action,
                "notice": after["notice"],
                "latency_s": latency_s,
                "reasoning_chars": reasoning_chars,
            }
        )
        print(
            f"   step {step_num:02d}/{state['budget']}: click=({action['x']:3d},{action['y']:3d}) "
            f"[{latency_s:4.1f}s] | {after['notice']} | hyp={action['hypothesis'][:64]}",
            flush=True,
        )

    # Save final frame
    if args.save_frames:
        final_png = page.locator("#stageCanvas").screenshot(type="png")
        (frames_dir / "step_final.png").write_bytes(final_png)
    else:
        for f in frames_dir.glob("*.png"):
            f.unlink(missing_ok=True)
        try:
            frames_dir.rmdir()
        except OSError:
            pass

    metrics = page.evaluate("() => window.__COUNTER_UI__.getMetrics()")
    trajectory = page.evaluate("() => window.__COUNTER_UI__.getHistory()")
    metrics["duration_s"] = round(time.time() - ep_start, 2)
    return {
        "metrics": metrics,
        "trajectory": trajectory,
        "agent_logs": agent_logs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="CounterUI-Bench Real-Browser Evaluation Harness")
    parser.add_argument("--agent", choices=["vlm", "codex", "naive"], default="vlm")
    parser.add_argument("--model", default=os.environ.get("COUNTERUI_MODEL", "deepseek-flash"))
    parser.add_argument(
        "--base-url",
        default=os.environ.get("OPENAI_BASE_URL", "https://api.deepseek.com/v1"),
    )
    parser.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY", ""))
    parser.add_argument("--reasoning-effort", default="medium", choices=["low", "medium", "high", "xhigh"])
    parser.add_argument("--tasks", default=",".join(ALL_TASKS))
    parser.add_argument("--seeds", default="42")
    parser.add_argument("--skins", default="abstract", help="Comma-separated skins: abstract,realistic")
    parser.add_argument("--feedback", choices=["ripple", "dual", "state"], default="ripple")
    parser.add_argument("--grid", action="store_true", default=True)
    parser.add_argument("--no-grid", dest="grid", action="store_false")
    parser.add_argument("--max-images", type=int, default=2)
    parser.add_argument("--max-tokens", type=int, default=4096)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--headed", action="store_true", default=False)
    parser.add_argument("--channel", default="", help="Optional browser channel (e.g. chrome)")
    parser.add_argument("--save-frames", action="store_true", default=False)
    parser.add_argument("--out", default=str(ROOT_DIR / "results" / "latest"))
    args = parser.parse_args()

    if args.agent == "vlm" and not args.api_key:
        print("Error: --api-key or OPENAI_API_KEY is required when --agent=vlm", file=sys.stderr)
        return 2

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright missing. Run: uv run python eval/run_eval.py ...", file=sys.stderr)
        return 2

    tasks = [t.strip() for t in args.tasks.split(",") if t.strip()]
    seeds = [int(s.strip()) for s in args.seeds.split(",") if s.strip()]
    skins = [s.strip() for s in args.skins.split(",") if s.strip()]
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    server, port = start_static_server(WEB_DIR)
    results: list[dict[str, Any]] = []
    try:
        with sync_playwright() as p:
            launch_kwargs: dict[str, Any] = {"headless": not args.headed}
            if args.channel:
                launch_kwargs["channel"] = args.channel
            try:
                browser = p.chromium.launch(**launch_kwargs)
            except Exception as exc:
                if not args.channel and "Executable doesn't exist" in str(exc):
                    browser = p.chromium.launch(headless=not args.headed, channel="chrome")
                else:
                    raise
            context = browser.new_context(viewport={"width": 1280, "height": 800})
            page = context.new_page()

            for skin in skins:
                for task_id in tasks:
                    for seed in seeds:
                        print(f"\n[RUN] {args.agent}:{args.model} | {task_id} | skin={skin} | seed={seed}", flush=True)
                        ep = evaluate_episode(page, port, task_id, seed, skin, args, out_dir)
                        m = ep["metrics"]
                        print(
                            f"[DONE] {task_id} ({skin}) -> SR={int(m['success'])} | Steps={m['steps']}/{m['budget']} "
                            f"| Eff={m['efficiency']:.2f} | t_adapt={m['adaptationStep']} "
                            f"| ZST={m['zeroShotTransfer']} | PTR={m['priorTrapRate']:.2f} ({m['duration_s']}s)",
                            flush=True,
                        )
                        results.append(ep)
                        # Incremental checkpoint after every episode
                        (out_dir / "report.json").write_text(
                            json.dumps({"episodes": results}, indent=2, ensure_ascii=False),
                            encoding="utf-8",
                        )

            browser.close()
    finally:
        server.shutdown()

    # Aggregate summary overall & by skin
    def agg(items: list[dict[str, Any]]) -> dict[str, Any]:
        n = max(1, len(items))
        zsts = [r["metrics"]["zeroShotTransfer"] for r in items if r["metrics"]["zeroShotTransfer"] is not None]
        return {
            "episodes": len(items),
            "SR": round(sum(1 for r in items if r["metrics"]["success"]) / n, 4),
            "Eff": round(sum(r["metrics"]["efficiency"] for r in items) / n, 4),
            "PTR": round(sum(r["metrics"]["priorTrapRate"] for r in items) / n, 4),
            "ZST": round(sum(zsts) / len(zsts), 4) if zsts else None,
            "avg_steps": round(sum(r["metrics"]["steps"] for r in items) / n, 2),
        }

    summary = {
        "agent": args.agent,
        "model": args.model if args.agent != "naive" else "naive_prior",
        "feedback": args.feedback,
        "overall": agg(results),
        "by_skin": {s: agg([r for r in results if r["metrics"]["skin"] == s]) for s in skins},
    }

    report_path = out_dir / "report.json"
    report_path.write_text(
        json.dumps({"summary": summary, "episodes": results}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print("\n=== SUMMARY ===")
    print(json.dumps(summary, indent=2))
    print(f"Saved report -> {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
