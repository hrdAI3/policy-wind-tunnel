# tests/test_cost_estimator.py
import math
from pwt.cost_estimator import estimate_cost, ModelRate

def test_matches_hand_computed_figure():
    # 25 archetypes x 6 rounds x 1 interaction = 150 calls
    # 800 in + 200 out tokens each; Haiku 4.5 $1/$5 per 1M
    # batch halves both; 90% of input is cached (0.1x on the cached part)
    rate = ModelRate(in_per_m=1.0, out_per_m=5.0)
    est = estimate_cost(
        archetypes=25, rounds=6, interactions=1,
        in_tokens=800, out_tokens=200,
        rate=rate, batch=True, cached_fraction=0.9,
    )
    calls = 25 * 6 * 1
    in_cost = calls * (800 * (0.1 * 0.9 + 1.0 * 0.1)) / 1e6 * 1.0
    out_cost = calls * 200 / 1e6 * 5.0
    expected = (in_cost + out_cost) * 0.5  # batch 50%
    assert math.isclose(est.usd, expected, rel_tol=1e-9)
    assert est.calls == calls

def test_zero_cache_no_batch_is_plain_product():
    rate = ModelRate(in_per_m=3.0, out_per_m=15.0)
    est = estimate_cost(archetypes=10, rounds=1, interactions=1,
                        in_tokens=1000, out_tokens=1000,
                        rate=rate, batch=False, cached_fraction=0.0)
    expected = 10 * ((1000 / 1e6 * 3.0) + (1000 / 1e6 * 15.0))
    assert math.isclose(est.usd, expected, rel_tol=1e-9)

def test_over_ceiling_flag():
    rate = ModelRate(in_per_m=5.0, out_per_m=25.0)
    est = estimate_cost(archetypes=50, rounds=20, interactions=4,
                        in_tokens=2000, out_tokens=800,
                        rate=rate, batch=False, cached_fraction=0.0, ceiling_usd=1.0)
    assert est.over_ceiling is True
