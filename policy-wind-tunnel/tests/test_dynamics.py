# tests/test_dynamics.py
import numpy as np
from pwt.dynamics import (
    bounded_confidence_step, widen_polarization, undecided_share, weighted_mean,
)

def test_full_confidence_complete_graph_reaches_consensus():
    x = np.array([0.1, 0.4, 0.6, 0.9])
    adj = np.ones((4, 4))
    for _ in range(50):
        x = bounded_confidence_step(x, adj, epsilon=1.0)
    assert x.std() < 1e-6
    assert np.allclose(x, np.full(4, 0.5), atol=1e-6)

def test_zero_confidence_freezes_opinions():
    x = np.array([0.1, 0.4, 0.9])
    adj = np.ones((3, 3))
    out = bounded_confidence_step(x, adj, epsilon=0.0)
    assert np.allclose(out, x)  # only self within bound → unchanged

def test_bcm_respects_graph_edges():
    # node 0 connected only to 1; node 2 isolated (self only)
    x = np.array([0.0, 1.0, 0.5])
    adj = np.array([[1, 1, 0], [1, 1, 0], [0, 0, 1]], dtype=float)
    out = bounded_confidence_step(x, adj, epsilon=1.0)
    assert np.isclose(out[0], 0.5) and np.isclose(out[1], 0.5)  # 0&1 average
    assert np.isclose(out[2], 0.5)  # isolated unchanged

def test_widen_polarization_increases_spread():
    x = np.array([0.2, 0.5, 0.8])
    out = widen_polarization(x, center=0.5, gamma=0.5)
    assert out.std() > x.std()
    assert out.min() >= 0.0 and out.max() <= 1.0  # clipped

def test_widen_clips_at_bounds():
    x = np.array([0.0, 1.0])
    out = widen_polarization(x, center=0.5, gamma=2.0)
    assert out.min() >= 0.0 and out.max() <= 1.0

def test_undecided_share_counts_center_band_weighted():
    x = np.array([0.5, 0.5, 0.9])
    w = np.array([1.0, 1.0, 2.0])
    # two of weight-1 are undecided (0.5), the weight-2 is decided
    assert np.isclose(undecided_share(x, w, band=0.05), 2.0 / 4.0)

def test_weighted_mean():
    assert np.isclose(weighted_mean(np.array([0.0, 1.0]), np.array([1.0, 3.0])), 0.75)

def test_partial_rate_moves_only_fraction():
    x = np.array([0.0, 1.0])
    adj = np.ones((2, 2))
    out = bounded_confidence_step(x, adj, epsilon=1.0, rate=0.5)
    assert np.allclose(out, [0.25, 0.75])  # each moves halfway to the mean 0.5
