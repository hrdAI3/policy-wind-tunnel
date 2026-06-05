# tests/test_scoring.py
import math
from pwt.scoring import mae, directional_hit, hit_rate, normalized_accuracy

def test_mae_over_shared_keys():
    pred = {"Dem": 0.10, "Indep": 0.05}
    actual = {"Dem": 0.13, "Indep": 0.07}
    assert math.isclose(mae(pred, actual), (0.03 + 0.02) / 2, abs_tol=1e-9)

def test_directional_hit_same_sign():
    assert directional_hit(0.1, 0.13) is True
    assert directional_hit(-0.1, 0.13) is False
    assert directional_hit(0.0, 0.13) is False  # no movement is not a directional hit

def test_hit_rate():
    assert math.isclose(hit_rate([True, True, False]), 2 / 3, abs_tol=1e-9)
    assert hit_rate([]) == 0.0

def test_normalized_accuracy_vs_noise_floor():
    # 1 - mae/noise, clamped to [0,1]
    assert math.isclose(normalized_accuracy(0.025, 0.1), 0.75, abs_tol=1e-9)
    assert normalized_accuracy(0.5, 0.1) == 0.0   # error >> noise → clamped
    assert normalized_accuracy(0.0, 0.1) == 1.0
