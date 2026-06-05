"""One-off REAL-LLM run: MiniMax as the nudge, fixture population.

NOT committed / not part of the package. Key is read from env (never hardcoded).
Tests the core question: does a real LLM, role-playing each value profile, move
pro-choice on the Dobbs leak — and move Dem-leaning more than Indep?
Population is the synthetic fixture (NOT real WVS), so this proves real MODEL
behavior, not real prediction accuracy.
"""
import os, json, re, urllib.request, numpy as np

from tests.fixtures.mini_wvs import make_mini_wvs
from pwt.pipeline import build_population
from pwt.social_graph import build_graph
from pwt.stance_seed import seed_stance
from pwt.sim_engine import run_simulation, SimConfig
from pwt.backtest_harness import subgroup_deltas
from pwt.ground_truth import DOBBS
from pwt.llm_nudge import NudgeContext, clamp_stance

KEY = os.environ["MINIMAX_API_KEY"]
URL = "https://api.minimax.chat/v1/chat/completions"
SYS = ("你在扮演一个真实的美国人,依据其调查回答的价值观行事。"
       "只输出 JSON,形如 {\"stance\": 0.73}。stance 是 0.0(强烈反对堕胎权/pro-life)到 "
       "1.0(强烈支持堕胎权/pro-choice)之间的一个数字。不要输出任何别的文字。")

_calls = {"n": 0}

def minimax_nudge(ctx: NudgeContext) -> float:
    user = (f"这个人的画像(WVS 调查回答):\n{ctx.persona}\n\n"
            f"TA当前对堕胎的立场(0-1): {ctx.current:.2f}\n"
            f"周围邻居的平均立场: {ctx.neighbor_summary}\n\n"
            f"刚刚发生的新闻:{ctx.stimulus}\n\n"
            f'根据这个人的价值观,给出TA读完新闻后对堕胎议题的新立场。只输出 {{"stance": 数字}}')
    body = json.dumps({"model": "MiniMax-Text-01",
                       "messages": [{"role": "system", "content": SYS},
                                    {"role": "user", "content": user}],
                       "max_tokens": 40, "temperature": 0.7}).encode()
    req = urllib.request.Request(URL, data=body,
                                 headers={"Authorization": f"Bearer {KEY}",
                                          "Content-Type": "application/json"})
    raw = urllib.request.urlopen(req, timeout=60).read().decode()
    txt = json.loads(raw)["choices"][0]["message"]["content"]
    _calls["n"] += 1
    try:
        from json_repair import repair_json
        return clamp_stance(float(json.loads(repair_json(txt))["stance"]))
    except Exception:
        m = re.search(r"[01]?\.\d+|\b[01]\b", txt)
        return clamp_stance(float(m.group())) if m else ctx.current

# --- build a small synthetic population ---
raw = make_mini_wvs(n=500, seed=3)
pop = build_population(raw, n_agents=1500, k=8, seed=1)
arcs = pop.archetypes
pre = np.array([seed_stance(a.representative) for a in arcs])
adj = build_graph(arcs, k_neighbors=3, weak_ties=2, seed=1)

STIM = ("突发:美国最高法院一份泄露的判决草案显示,法院将推翻 Roe v. Wade,"
        "取消堕胎的宪法保护,把堕胎合法性交还各州决定,预计多个州将立即全面禁止堕胎。")

print(f"种群: {len(arcs)} archetypes | 子群: "
      f"{[__import__('pwt.subgroups', fromlist=['assign_subgroup']).assign_subgroup(a.representative) for a in arcs]}")
print(f"初始立场(seed): {np.round(pre,2).tolist()}\n刺激: {STIM}\n")
print("跑真 MiniMax 模拟(k=8 × 3 轮)...")

cfg = SimConfig(rounds=3, epsilon=0.3, polarization_gain=0.1)
traj = run_simulation(arcs, adj, minimax_nudge, STIM, cfg)
post = np.array([s.stance for s in traj.final_states])

d = subgroup_deltas(arcs, pre, post)
f = lambda v: ("+" if v >= 0 else "") + f"{v:.3f}"
print(f"\n=== 真 LLM 结果({_calls['n']} 次 MiniMax 调用)===")
print(f"初始立场: {np.round(pre,2).tolist()}")
print(f"最终立场: {np.round(post,2).tolist()}")
print(f"\n净漂移 (post - pre):")
gt = DOBBS.deltas()
for sub in ("All", "Dem", "Indep", "Rep"):
    if sub in d:
        tgt = f"  (Dobbs 真值 {f(gt[sub])})" if sub in gt else ""
        print(f"  {sub:6s}: {f(d[sub])}{tgt}")
print(f"\n方向: {'pro-choice ↑' if d['All']>0 else 'pro-life ↓ / 无动'}  "
      f"差异 Dem-vs-Indep: {f(d.get('Dem',0)-d.get('Indep',0))} (真值 +0.06)")
