# pwt/ground_truth.py
"""Real Dobbs (abortion) before/after public-opinion ground truth (spec §2).

Pro-choice share, read as a mean-stance proxy in [0,1]:
- Aggregate (Gallup Values & Beliefs, May 2022, poll #393104): 0.49 → 0.55
- By party (Pew): Democrats 0.69 → 0.82 ; Independents 0.44 → 0.51

Honest framing (spec §2): the Gallup window is a POST-LEAK snapshot vs the 2021
baseline, not an instantaneous within-survey pre/post split.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class GroundTruth:
    issue: str
    event: str
    framing: str
    by_subgroup: dict[str, tuple[float, float]]  # subgroup -> (pre, post)

    def deltas(self) -> dict[str, float]:
        return {k: round(post - pre, 10) for k, (pre, post) in self.by_subgroup.items()}


DOBBS = GroundTruth(
    issue="abortion",
    event="SCOTUS Dobbs draft leak, 2022-05-02",
    framing="post-leak snapshot vs 2021 baseline (not an instantaneous pre/post split)",
    by_subgroup={
        "All":   (0.49, 0.55),
        "Dem":   (0.69, 0.82),
        "Indep": (0.44, 0.51),
    },
)
