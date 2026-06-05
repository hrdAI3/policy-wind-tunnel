"""REAL Dobbs backtest: real WVS Wave 7 US data + real MiniMax LLM nudge.

Not committed. Key from env. This is the genuine run — real respondents, real
model. Compares to Dobbs ground truth (All +0.06, Dem +0.13, Indep +0.07).
"""
import os, json, re, urllib.request, numpy as np
import pyreadstat

from pwt.pipeline import build_population
from pwt.social_graph import build_graph
from pwt.stance_seed import seed_stance
from pwt.sim_engine import run_simulation, SimConfig
from pwt.backtest_harness import subgroup_deltas
from pwt.subgroups import assign_subgroup
from pwt.ground_truth import DOBBS
from pwt.scoring import directional_hit, hit_rate
from pwt.llm_nudge import NudgeContext, clamp_stance

KEY = os.environ["MINIMAX_API_KEY"]
URL = "https://api.minimax.chat/v1/chat/completions"
SYS = ("你在扮演一个真实的美国人,严格依据其调查回答反映的价值观、宗教信仰、政治立场来表态,"
       "不要中立化、不要趋同。只输出 JSON {\"stance\": 数字},stance 是 0.0(强烈反对堕胎权/pro-life)"
       "到 1.0(强烈支持堕胎权/pro-choice)。不要任何别的文字。")
_n = {"c": 0}

def minimax_nudge(ctx: NudgeContext) -> float:
    user = (f"这个人的真实调查回答:\n{ctx.persona}\n\nTA当前对堕胎立场(0-1): {ctx.current:.2f}\n"
            f"邻居平均立场: {ctx.neighbor_summary}\n\n新闻:{ctx.stimulus}\n\n"
            f'依据这个人的价值观,给出TA读完新闻后的新立场。只输出 {{"stance": 数字}}')
    body = json.dumps({"model": "MiniMax-Text-01",
                       "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": user}],
                       "max_tokens": 40, "temperature": 0.6}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            raw = urllib.request.urlopen(req, timeout=60).read().decode()
            txt = json.loads(raw)["choices"][0]["message"]["content"]
            _n["c"] += 1
            try:
                from json_repair import repair_json
                return clamp_stance(float(json.loads(repair_json(txt))["stance"]))
            except Exception:
                m = re.search(r"[01]?\.\d+|\b[01]\b", txt)
                return clamp_stance(float(m.group())) if m else ctx.current
        except Exception:
            if attempt == 2:
                return ctx.current

# --- real WVS Wave 7 US ---
print("loading real WVS Wave 7 (US subset)...")
df, _ = pyreadstat.read_dta("data/WVS_Cross-National_Wave_7_stata_v6_0.dta", encoding="latin1")
us = df[df["B_COUNTRY"] == 840].copy()
print(f"US respondents: {len(us)}")

K = 12
pop = build_population(us, n_agents=len(us), k=K, seed=1, persona_mode="qa")
arcs = pop.archetypes
subs = [assign_subgroup(a.representative) for a in arcs]
pre = np.array([seed_stance(a.representative) for a in arcs])
adj = build_graph(arcs, k_neighbors=3, weak_ties=2, seed=1)
print(f"archetypes: {K} | subgroups: {subs}")
print(f"seed stances: {np.round(pre,2).tolist()}")

STIM = ("突发:美国最高法院一份泄露的判决草案显示,法院将推翻 Roe v. Wade,取消堕胎的宪法保护,"
        "把堕胎合法性交还各州,预计多个保守州将立即全面禁止堕胎。")

print(f"\nrunning REAL MiniMax sim (k={K} x 3 rounds = ~{K*3} calls)...")
traj = run_simulation(arcs, adj, minimax_nudge, STIM, SimConfig(rounds=3, epsilon=0.3, polarization_gain=0.1))
post = np.array([s.stance for s in traj.final_states])

d = subgroup_deltas(arcs, pre, post)
gt = DOBBS.deltas()
f = lambda v: ("+" if v >= 0 else "") + f"{v:.3f}"
print(f"\n=== REAL RESULT ({_n['c']} MiniMax calls) ===")
print(f"seed:  {np.round(pre,2).tolist()}")
print(f"final: {np.round(post,2).tolist()}\n")
hits = []
for sub in ("All", "Dem", "Indep", "Rep"):
    if sub in d:
        if sub in gt:
            h = directional_hit(d[sub], gt[sub]); hits.append(h)
            print(f"  {sub:6s}: model {f(d[sub])}  | Dobbs {f(gt[sub])}  | {'HIT' if h else 'MISS'}")
        else:
            print(f"  {sub:6s}: model {f(d[sub])}  | (no ground truth)")
print(f"\ndirectional hit-rate: {hit_rate(hits):.0%}")
diff_model = d.get('Dem', 0) - d.get('Indep', 0)
print(f"Dem-vs-Indep differential: model {f(diff_model)} | Dobbs +0.060 | "
      f"{'differential reproduced (Dem>Indep)' if diff_model > 0 else 'WRONG (Dem<=Indep)'}")
