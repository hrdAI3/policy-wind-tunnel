# pwt/subgroups.py
"""Map archetypes to political subgroups (proxy from WVS Q240 ideology).

WVS Wave 7 has no party-ID in our seed set; subgroup is a left/center/right
proxy from Q240 (spec §2 MVP needs the Dem-vs-Indep differential).
"""
from __future__ import annotations

import math
import numpy as np


def assign_subgroup(rep: dict) -> str:
    q = rep.get("Q240")
    if q is None or (isinstance(q, float) and math.isnan(q)):
        return "Indep"
    q = float(q)
    if q <= 4:
        return "Dem"
    if q >= 7:
        return "Rep"
    return "Indep"


def weighted_subgroup_mean(archetypes, stances, subgroup: str) -> float:
    stances = np.asarray(stances, dtype=float)
    idx = [i for i, a in enumerate(archetypes) if assign_subgroup(a.representative) == subgroup]
    if not idx:
        return float("nan")
    w = np.array([archetypes[i].weight for i in idx], dtype=float)
    x = stances[idx]
    return float(np.average(x, weights=w))
