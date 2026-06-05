"""SHARE-based real Dobbs backtest — the structural fix for the differential.

Archetypes (k) get the LLM nudge (cheap); each archetype's shift is applied to
ALL its member agents (who carry their own real WVS seed stance). The readout is
the change in pro-choice SHARE (fraction above 0.5) per subgroup — which, unlike
a bounded mean, does not saturate, so the Dem-vs-Indep mobilization differential
can emerge. Prints one SCORE json line. Key from gitignored .env.
"""
import os, sys, json, argparse
import numpy as np, pandas as pd
from sklearn.cluster import KMeans

sys.path.insert(0, os.path.dirname(__file__))
from pwt_calib import make_nudge, KEYS  # reuse the MiniMax nudge

from pwt.wvs_loader import select_and_decode
from pwt.population_seeder import resample
from pwt.archetype_clusterer import _feature_matrix
from pwt.schema import Archetype
from pwt.codebook import WEIGHT_COL
from pwt.stance_seed import seed_stance
from pwt.subgroups import assign_subgroup
from pwt.social_graph import build_graph
from pwt.sim_engine import run_simulation, SimConfig
from pwt.share_readout import subgroup_share_deltas, share_above
from pwt.ground_truth import DOBBS
from pwt.scoring import directional_hit, hit_rate
from pwt.llm_nudge import clamp_stance

DOBBS_PRE_SHARE = {"All": 0.49, "Dem": 0.69, "Indep": 0.44}  # Gallup/Pew baseline


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--members", type=int, default=600)
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--epsilon", type=float, default=0.3)
    ap.add_argument("--gain", type=float, default=0.1)
    ap.add_argument("--mode", default="delta", choices=["delta", "absolute"])
    ap.add_argument("--cap", type=float, default=0.08)
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--thr", type=float, default=0.5)
    ap.add_argument("--seed-shift", dest="seed_shift", type=float, default=0.0,
                    help="subtract from every seed stance to lower the baseline pro-choice share toward Gallup")
    ap.add_argument("--seed-scale", dest="seed_scale", type=float, default=1.0,
                    help="scale seed deviation from 0.5 (spreads/compresses the distribution)")
    ap.add_argument("--label", default="share")
    a = ap.parse_args()

    def _calib(raw):
        return float(np.clip(0.5 + (raw - 0.5) * a.seed_scale - a.seed_shift, 0.0, 1.0))

    csv = os.path.join(os.path.dirname(__file__), "..", "data", "us_wave7.csv")
    frame = select_and_decode(pd.read_csv(csv))
    pop = resample(frame, n=a.members, seed=1).reset_index(drop=True)
    recs = pop.to_dict("records")

    member_pre = np.array([_calib(seed_stance(r)) for r in recs])
    member_sub = np.array([assign_subgroup(r) for r in recs])
    member_w = pop[WEIGHT_COL].to_numpy(dtype=float)

    # cluster members -> k archetypes (for the LLM nudge), keep labels
    X = _feature_matrix(pop)
    km = KMeans(n_clusters=a.k, random_state=0, n_init=10)
    labels = km.fit_predict(X, sample_weight=member_w)
    arcs = []
    for cid in range(a.k):
        m = labels == cid
        members = pop[m]
        d = np.linalg.norm(X[m] - km.cluster_centers_[cid], axis=1)
        rep = members.iloc[int(np.argmin(d))]
        arcs.append(Archetype(archetype_id=cid, size=int(m.sum()),
                              weight=float(member_w[m].sum()), representative=rep.to_dict()))
    arc_pre = np.array([_calib(seed_stance(x.representative)) for x in arcs])

    rep_deltas = []
    for r in range(a.reps):
        adj = build_graph(arcs, k_neighbors=3, weak_ties=2, seed=r + 1)
        traj = run_simulation(arcs, adj, make_nudge(a.mode, a.cap), DOBBS.event,
                              SimConfig(rounds=a.rounds, epsilon=a.epsilon, polarization_gain=a.gain))
        arc_post = np.array([s.stance for s in traj.final_states])
        delta_arc = arc_post - arc_pre                       # mobilization shift per archetype
        member_post = np.clip(member_pre + delta_arc[labels], 0.0, 1.0)
        rep_deltas.append(subgroup_share_deltas(member_sub, member_pre, member_post, member_w, a.thr))

    d = {k: float(np.mean([rd[k] for rd in rep_deltas if k in rd])) for k in set().union(*rep_deltas)}
    gt = DOBBS.deltas()
    hits = [directional_hit(d[s], gt[s]) for s in gt if s in d]
    mag_err = float(np.mean([abs(d[s] - gt[s]) for s in gt if s in d]))
    diff = d.get("Dem", 0) - d.get("Indep", 0)
    # baseline shares (sanity: should roughly track Gallup pre)
    base = {s: round(share_above(member_pre[member_sub == s], member_w[member_sub == s], a.thr), 3)
            for s in ("Dem", "Indep") if (member_sub == s).any()}
    out = {"label": a.label, "readout": "share",
           "cfg": {"k": a.k, "members": a.members, "rounds": a.rounds, "epsilon": a.epsilon,
                   "gain": a.gain, "mode": a.mode, "cap": a.cap, "reps": a.reps, "thr": a.thr,
                   "seed_shift": a.seed_shift, "seed_scale": a.seed_scale},
           "All": round(d.get("All", float("nan")), 3), "Dem": round(d.get("Dem", float("nan")), 3),
           "Indep": round(d.get("Indep", float("nan")), 3),
           "diff_DemMinusIndep": round(diff, 3), "diff_ok": bool(diff > 0),
           "hit_rate": round(hit_rate(hits), 3), "mag_err": round(mag_err, 3),
           "baseline_share": base, "calls": a.k * a.rounds * a.reps}
    print("SCORE " + json.dumps(out))


if __name__ == "__main__":
    main()
