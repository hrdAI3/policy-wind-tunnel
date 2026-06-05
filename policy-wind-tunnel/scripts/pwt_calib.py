"""Parameterized REAL Dobbs backtest for calibration search.

Reads real US WVS (cached CSV) + real MiniMax. Configurable nudge mode/cap +
hyperparameters. Prints ONE JSON score line for the workflow to parse.
Key from gitignored .env (MINIMAX_KEYS, comma-separated; picked by pid to spread).
"""
import os, sys, json, re, argparse, urllib.request
import numpy as np, pandas as pd

from pwt.pipeline import build_population
from pwt.social_graph import build_graph
from pwt.stance_seed import seed_stance
from pwt.sim_engine import run_simulation, SimConfig
from pwt.backtest_harness import subgroup_deltas
from pwt.subgroups import assign_subgroup
from pwt.ground_truth import DOBBS
from pwt.scoring import directional_hit, hit_rate
from pwt.llm_nudge import NudgeContext, clamp_stance

# --- keys from .env ---
def _load_keys():
    env = os.path.join(os.path.dirname(__file__), "..", ".env")
    keys = os.environ.get("MINIMAX_KEYS", "")
    if not keys and os.path.exists(env):
        for line in open(env, encoding="utf-8"):
            if line.startswith("MINIMAX_KEYS="):
                keys = line.split("=", 1)[1].strip()
    return [k for k in keys.split(",") if k.strip()]

KEYS = _load_keys()
URL = "https://api.minimax.chat/v1/chat/completions"
_n = {"c": 0}

ABS_SYS = ("你扮演一个真实美国人,严格按其调查回答的价值观/宗教/政治立场表态,不要中立化、不要趋同。"
           "只输出 JSON {\"stance\": 数字},0.0=强烈pro-life,1.0=强烈pro-choice。")
DELTA_SYS = ("你扮演一个真实美国人,严格按其调查回答的价值观/宗教/政治立场反应。读完新闻后,"
             "多数人立场只小幅变化,少数被强烈动员的人变化大。只输出 JSON {\"shift\": 数字},"
             "shift∈[-0.3,0.3],正=更支持堕胎权,负=更反对,0=没被打动。")

def make_nudge(mode, cap):
    key = KEYS[os.getpid() % len(KEYS)] if KEYS else ""
    sysmsg = DELTA_SYS if mode == "delta" else ABS_SYS
    def fn(ctx: NudgeContext) -> float:
        if mode == "delta":
            user = (f"这个人的调查回答:\n{ctx.persona}\n当前立场:{ctx.current:.2f} 邻居均值:{ctx.neighbor_summary}\n"
                    f"新闻:{ctx.stimulus}\n给出TA立场的变化量。只输出 {{\"shift\": 数字}}")
        else:
            user = (f"这个人的调查回答:\n{ctx.persona}\n当前立场:{ctx.current:.2f} 邻居均值:{ctx.neighbor_summary}\n"
                    f"新闻:{ctx.stimulus}\n给出TA读完后的新立场。只输出 {{\"stance\": 数字}}")
        body = json.dumps({"model": "MiniMax-Text-01",
                           "messages": [{"role": "system", "content": sysmsg}, {"role": "user", "content": user}],
                           "max_tokens": 40, "temperature": 0.6}).encode()
        req = urllib.request.Request(URL, data=body, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        for att in range(3):
            try:
                raw = urllib.request.urlopen(req, timeout=60).read().decode()
                txt = json.loads(raw)["choices"][0]["message"]["content"]
                _n["c"] += 1
                from json_repair import repair_json
                try:
                    data = json.loads(repair_json(txt))
                except Exception:
                    m = re.search(r"-?[01]?\.\d+", txt); data = {}
                    if m: data = {"shift": float(m.group())} if mode == "delta" else {"stance": float(m.group())}
                if mode == "delta":
                    sh = float(data.get("shift", 0.0))
                    sh = max(-cap, min(cap, sh))
                    return clamp_stance(ctx.current + sh)
                return clamp_stance(float(data.get("stance", ctx.current)))
            except Exception:
                if att == 2: return ctx.current
    return fn

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--epsilon", type=float, default=0.3)
    ap.add_argument("--gain", type=float, default=0.1)
    ap.add_argument("--persona", default="qa")
    ap.add_argument("--mode", default="delta", choices=["delta", "absolute"])
    ap.add_argument("--cap", type=float, default=0.15)
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--seed-gamma", dest="seed_gamma", type=float, default=1.0,
                    help="compress seed stances toward 0.5 (1.0=raw, <1 gives high-baseline groups room)")
    ap.add_argument("--label", default="cfg")
    a = ap.parse_args()

    csv = os.path.join(os.path.dirname(__file__), "..", "data", "us_wave7.csv")
    us = pd.read_csv(csv)
    pop = build_population(us, n_agents=len(us), k=a.k, seed=1, persona_mode=a.persona)
    arcs = pop.archetypes
    pre = np.array([clamp_stance(0.5 + (seed_stance(x.representative) - 0.5) * a.seed_gamma) for x in arcs])

    rep_d = []
    for r in range(a.reps):
        adj = build_graph(arcs, k_neighbors=3, weak_ties=2, seed=r + 1)
        traj = run_simulation(arcs, adj, make_nudge(a.mode, a.cap), DOBBS.event,
                              SimConfig(rounds=a.rounds, epsilon=a.epsilon, polarization_gain=a.gain))
        post = np.array([s.stance for s in traj.final_states])
        rep_d.append(subgroup_deltas(arcs, pre, post))

    d = {k: float(np.mean([rd[k] for rd in rep_d if k in rd])) for k in set().union(*rep_d)}
    gt = DOBBS.deltas()
    hits = [directional_hit(d[s], gt[s]) for s in gt if s in d]
    mag_err = float(np.mean([abs(d[s] - gt[s]) for s in gt if s in d]))
    diff = d.get("Dem", 0) - d.get("Indep", 0)
    out = {"label": a.label, "cfg": {"k": a.k, "rounds": a.rounds, "epsilon": a.epsilon,
            "gain": a.gain, "persona": a.persona, "mode": a.mode, "cap": a.cap,
            "reps": a.reps, "seed_gamma": a.seed_gamma},
           "All": round(d.get("All", float("nan")), 3), "Dem": round(d.get("Dem", float("nan")), 3),
           "Indep": round(d.get("Indep", float("nan")), 3), "Rep": round(d.get("Rep", float("nan")), 3),
           "diff_DemMinusIndep": round(diff, 3), "diff_ok": bool(diff > 0),
           "hit_rate": round(hit_rate(hits), 3), "mag_err": round(mag_err, 3), "calls": _n["c"]}
    print("SCORE " + json.dumps(out))

if __name__ == "__main__":
    main()
