# pwt/stance_seed.py
"""Map an archetype's WVS seed vector to an initial abortion stance in [0,1].

Direction: 1.0 = pro-choice, 0.0 = pro-life. Each contributing item is
normalized to a pro-choice-pointing [0,1] sub-score; the stance is the mean of
the available sub-scores (missing items skipped). With no usable item, defaults
to 0.5 (center). This is a deterministic projection for MVP seeding; the exact
weighting is a calibration target in Plan 3.
"""
from __future__ import annotations

import math


def _ok(v) -> bool:
    return v is not None and not (isinstance(v, float) and math.isnan(v))


def seed_stance(rep: dict) -> float:
    subs: list[float] = []

    # ideology Q240: 1=left .. 10=right ; pro-choice points left
    if _ok(rep.get("Q240")):
        subs.append(1.0 - (float(rep["Q240"]) - 1) / 9.0)
    # attendance Q171: 1=weekly+ .. 7=never ; more secular = more pro-choice
    if _ok(rep.get("Q171")):
        subs.append((float(rep["Q171"]) - 1) / 6.0)
    # prayer Q172: 1=daily .. 8=never ; more secular = more pro-choice
    if _ok(rep.get("Q172")):
        subs.append((float(rep["Q172"]) - 1) / 7.0)
    # Q22 unwanted neighbor 'homosexuals': 1=mentioned(intolerant),2=not ; tolerant=pro-choice
    if _ok(rep.get("Q22")):
        subs.append((float(rep["Q22"]) - 1) / 1.0)
    # Q239 religious-law state: 1=very good .. 4=very bad ; secular(bad)=pro-choice
    if _ok(rep.get("Q239")):
        subs.append((float(rep["Q239"]) - 1) / 3.0)

    if not subs:
        return 0.5
    return float(min(1.0, max(0.0, sum(subs) / len(subs))))
