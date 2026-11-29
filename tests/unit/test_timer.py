"""U13 — custo do cronômetro: 10⁵ medições vazias com perf_counter_ns, mediana < 2 µs (proposto; plano, §6.1)."""
import time

import numpy as np


def test_u13_custo_do_timer():
    n = 100_000
    d = np.empty(n, dtype=np.int64)
    for i in range(n):
        t0 = time.perf_counter_ns()
        d[i] = time.perf_counter_ns() - t0
    assert np.median(d) < 2000, f"mediana {np.median(d)} ns"
