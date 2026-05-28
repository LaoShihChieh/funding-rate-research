"""Template for synthetic-data signal validation.

Adapted from validate_hurst.py in the Alpaca price-signal project. The
Hurst-specific content has been removed; what remains is the scaffold:
synthetic series generators, a trial loop, and a sanity-check block.

HOW TO USE:
  1. Replace the three generator functions below with generators that produce
     synthetic series representing your null hypothesis, a signal-present case,
     and a signal-absent case.
  2. Replace the `measure()` function with whatever statistic your signal
     computes (e.g. a normalised funding rate spread, a basis z-score).
  3. Adjust the sanity checks at the bottom to match what "working correctly"
     means for your signal.
  4. Run: python validate_signal.py

Expected output format:
    Signal validation (50 trials, 200-bar windows)

      null series     : stat = X.XXX +/- X.XXX
      signal present  : stat = X.XXX +/- X.XXX
      signal absent   : stat = X.XXX +/- X.XXX

    Sanity checks:
      signal_present > null ? PASS / FAIL
      signal_absent  < null ? PASS / FAIL
"""
import numpy as np


# ---------------------------------------------------------------------------
# Replace these generators with ones appropriate for your signal hypothesis.
# Each must return a 1-D numpy array of length n representing a price (or
# feature) series.
# ---------------------------------------------------------------------------

def null_series(n: int) -> np.ndarray:
    """Pure geometric Brownian motion — no signal."""
    rets = np.random.normal(0.0, 0.01, n)
    return 100 * np.exp(np.cumsum(rets))


def signal_present(n: int) -> np.ndarray:
    """Series where your signal SHOULD fire."""
    raise NotImplementedError("Replace with a generator that exhibits the signal you're testing.")


def signal_absent(n: int) -> np.ndarray:
    """Series where your signal SHOULD NOT fire."""
    raise NotImplementedError("Replace with a generator with no signal.")


# ---------------------------------------------------------------------------
# Replace this with the statistic your signal computes.
# ---------------------------------------------------------------------------

def measure(series: np.ndarray) -> float:
    """Compute the signal statistic on a single series.
    Should return a scalar. Replace entirely."""
    raise NotImplementedError("Replace with your signal measurement function.")


# ---------------------------------------------------------------------------
# Validation harness — edit N_TRIALS and WINDOW as needed; leave the
# structure intact.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    np.random.seed(42)
    N_TRIALS = 50
    WINDOW = 200

    print(f"Signal validation ({N_TRIALS} trials, {WINDOW}-bar windows)\n")

    results: dict[str, list[float]] = {}
    for name, gen in [("null series", null_series),
                      ("signal present", signal_present),
                      ("signal absent", signal_absent)]:
        vals = [measure(gen(WINDOW)) for _ in range(N_TRIALS)]
        results[name] = vals
        mean, std = np.mean(vals), np.std(vals)
        print(f"  {name:16s}: stat = {mean:.3f} +/- {std:.3f}  "
              f"(range {min(vals):.3f}–{max(vals):.3f})")

    null_mean   = np.mean(results["null series"])
    present_mean = np.mean(results["signal present"])
    absent_mean  = np.mean(results["signal absent"])

    print("\nSanity checks:")
    print(f"  signal_present separates from null ? "
          f"{'PASS' if present_mean != null_mean else 'FAIL'}")
    print(f"  signal_absent  similar to null     ? "
          f"{'PASS' if abs(absent_mean - null_mean) < np.std(results['null series']) else 'FAIL'}")
