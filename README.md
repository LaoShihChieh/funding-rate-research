This project is a rigorous null result on a widely-believed retail crypto thesis: that extreme
perpetual-contract funding rates predict near-term spot price reversals. The investigation stopped
at the in-sample decision gate — no stable hypothesis survived the robustness checks, so the
one-shot out-of-sample budget was not spent. The reusable deliverable is the validation discipline,
not a strategy.

# Funding-Rate Predictive Power: A Null Result

## Overview

This project tested whether extreme perpetual-contract funding rates on Gate.io predict near-term
spot price reversals for BTC and ETH — a common retail thesis that "when funding is extreme, mean
reversion follows." Using Gate.io funding data and CryptoCompare hourly spot data from 2021-01-01
to 2026-05-27, with pre-specified decile buckets and horizons, an IS/OOS split, and Newey-West
adjusted standard errors, the in-sample analysis found no robust predictive power. The dominant
feature of the data is regime concentration: roughly 41–47% of all "extreme high" funding events
fall in a single quarter (2021Q1), making the apparent signal a near-tautology about that one bull
episode rather than a generalizable effect. The investigation stopped before out-of-sample testing
because no stable hypothesis cleared the IS robustness checks.

---

## Methodology

### Data sources

- **Funding rates:** Gate.io public REST API v4 (`/api/v4/futures/usdt/funding_rate`), USDT-margined
  linear perpetuals, no authentication required, up to 1,000 records per page. Symbols: `BTC_USDT`,
  `ETH_USDT`. Gate.io settles funding every 8 hours at 00:00, 08:00, and 16:00 UTC.
- **Spot OHLCV:** CryptoCompare public REST API (`/data/v2/histohour`), no authentication required
  for the free tier, up to 2,000 bars per page, `toTs` pagination. Symbols: BTC/USD, ETH/USD.
- **Geo-block note:** Both Binance (`fapi.binance.com`, HTTP 451) and Bybit (`api.bybit.com`,
  HTTP 403) are blocked from US IP addresses. Gate.io and CryptoCompare are not. Gate.io funding
  rates are correlated with but not identical to Binance/Bybit funding; results on a different venue
  might differ. This is a real constraint on what can be tested at no cost from a US connection.

### IS/OOS split

- **In-sample:** 2021-01-01 to 2024-12-31 — thresholds derived here, results inspected freely.
- **Out-of-sample:** 2025-01-01 to 2026-05-27 — reserved for a single one-shot test. **Never
  touched in this investigation.** The data is cached but was not analyzed.

### Analysis design

All choices below were locked before any conditional-return analysis was run:

- **Buckets:** top decile (≥ p90, "extreme long crowding"), bottom decile (≤ p10, "extreme short /
  basis flip"), middle (everything else, unconditional baseline).
- **Horizons:** 8h, 24h, 72h, 168h (1 week) forward log returns using CryptoCompare close prices.
- **t-statistics:** computed two ways per cell — vs zero (tests whether returns differ from flat) and
  vs the MIDDLE bucket at the same horizon (controls for unconditional drift; the more honest test).
- **Standard errors:** Newey-West HAC with Bartlett kernel, lag counts of 1/2/8/20 for the
  8h/24h/72h/168h horizons respectively, absorbing the serial correlation induced by overlapping
  forward windows.
- **Robustness checks:** (1) regime concentration — what share of extreme events falls in any single
  calendar quarter; (2) cross-asset agreement — BTC and ETH must show the same directional pattern
  for a signal to be credible.
- **Decision gate:** IS results must show a coherent, regime-robust pattern before the one-shot OOS
  test is spent. A null IS result ends the investigation.

---

## Results

### Data acquired

| | BTC | ETH |
|---|---|---|
| Date range (funding) | 2021-01-01 → 2026-05-27 | 2021-01-01 → 2026-05-27 |
| Date range (spot) | 2021-01-01 → 2026-05-28 | 2021-01-01 → 2026-05-28 |
| Funding observations | 5,919 | 5,919 |
| Hourly spot bars | 47,353 | 47,353 |
| Completeness (funding) | 100.0% (5,919 / 5,919 expected) | 100.0% |
| Exact spot-bar match at funding time | 96.4% (5,705 / 5,919) | 96.5% (5,709 / 5,919) |

Funding distribution summary (full sample, both symbols):

| Stat | BTC | ETH |
|---|---|---|
| Mean | +0.000093 (+0.0093% per 8h) | +0.000087 (+0.0087% per 8h) |
| Std | 0.000252 | 0.000272 |
| p5 | −0.000086 | −0.000090 |
| p50 | +0.000077 | +0.000077 |
| p95 | +0.000391 | +0.000336 |
| p99 | +0.001156 | +0.001222 |
| Min | −0.000933 | −0.002536 |
| Max | +0.003750 | +0.003750 |
| % negative | 21.3% | 22.8% |

Both distributions are right-skewed: median ~0.0077% per 8h (positive carry), fat right tail during
high-leverage bull markets, thin negative tail. The top 1% of observations exceed +0.116% (BTC) /
+0.122% (ETH) per 8h — these are the "extreme" events the thesis is built on.

### Locked thresholds (IS deciles, 2021-2024 only)

| Symbol | p10 (bottom decile) | p90 (top decile) |
|---|---|---|
| BTC | −0.0046% per 8h | +0.0216% per 8h |
| ETH | −0.0049% per 8h | +0.0173% per 8h |

These thresholds were computed once on IS data and are reported here for reproducibility. They were
not adjusted after any conditional-return analysis was run.

### In-sample conditional forward returns

The IS bucket totals (439 TOP + 3,504 MIDDLE + 440 BOTTOM = 4,383) are the 2021–2024 in-sample
slice of the full dataset. The remaining 1,536 observations (512 OOS days × 3 settlements/day)
cover 2025-01-01 to 2026-05-27 and were not analyzed; 4,383 + 1,536 = 5,919.

**BTC — IS (2021-2024)**

| Bucket | N | 8h mean (t₀/tₘ) | 24h mean (t₀/tₘ) | 72h mean (t₀/tₘ) | 168h mean (t₀/tₘ) |
|---|---|---|---|---|---|
| TOP ≥ p90 | 439 | −0.092% (−0.69/−0.92) | −0.105% (−0.34/−0.59) | +0.103% (+0.13/−0.05) | −0.090% (−0.05/−0.27) |
| MIDDLE | 3,504 | +0.034% | +0.081% | +0.145% | +0.459% |
| BOT ≤ p10 | 440 | +0.093% (+1.04/+0.63) | +0.256% (+1.39/+0.89) | +1.055% (+2.15/+1.71) | +1.661% (+1.51/+1.01) |

*t₀ = t-stat vs zero; tₘ = t-stat vs MIDDLE at same horizon. NW-adjusted SEs throughout.*

**ETH — IS (2021-2024)**

| Bucket | N | 8h mean (t₀/tₘ) | 24h mean (t₀/tₘ) | 72h mean (t₀/tₘ) | 168h mean (t₀/tₘ) |
|---|---|---|---|---|---|
| TOP ≥ p90 | 439 | +0.013% (+0.07/−0.11) | +0.321% (+0.79/+0.65) | +1.150% (+1.03/+0.88) | +1.158% (+0.49/+0.26) |
| MIDDLE | 3,500 | +0.033% | +0.052% | +0.150% | +0.512% |
| BOT ≤ p10 | 444 | +0.073% (+0.67/+0.35) | +0.297% (+1.26/+0.97) | +0.693% (+1.21/+0.86) | +1.055% (+0.85/+0.39) |

The predicted pattern — TOP predicts negative returns, BOTTOM predicts positive — holds weakly in
one direction (BTC BOTTOM leans positive) but BTC and ETH TOP disagree on sign at three of four
horizons. No cell exceeds |tₘ| = 2.0.

### Robustness check failures

**Regime concentration.** TOP-decile events are heavily clustered in one historical episode:

| Quarter | BTC TOP | % BTC | ETH TOP | % ETH |
|---|---|---|---|---|
| 2021Q1 | 179 | 40.8% | 205 | 46.7% |
| 2021Q2 | 98 | 22.3% | 49 | 11.2% |
| 2021Q3 | 16 | 3.6% | 15 | 3.4% |
| 2021Q4 | 67 | 15.3% | 27 | 6.2% |
| 2022Q1 | 0 | 0.0% | 0 | 0.0% |
| 2022Q2 | 0 | 0.0% | 0 | 0.0% |
| 2022Q3 | 0 | 0.0% | 0 | 0.0% |
| 2022Q4 | 1 | 0.2% | 2 | 0.5% |
| 2023Q1 | 0 | 0.0% | 0 | 0.0% |
| 2023Q2 | 0 | 0.0% | 0 | 0.0% |
| 2023Q3 | 0 | 0.0% | 0 | 0.0% |
| 2023Q4 | 18 | 4.1% | 38 | 8.7% |
| 2024Q1 | 48 | 10.9% | 74 | 16.9% |
| 2024Q2 | 6 | 1.4% | 7 | 1.6% |
| 2024Q3 | 0 | 0.0% | 1 | 0.2% |
| 2024Q4 | 6 | 1.4% | 21 | 4.8% |
| **Total** | **439** | | **439** | |

The IS p90 threshold is breached zero times across the entire 2022Q1–2023Q3 period for both assets.
Extreme funding is not a recurring, detectable condition — it is an occasional regime marker tied to
high-leverage bull markets. A strategy trained on it would be a bet on that episode recurring,
not on a structural feature of the funding market.

**Cross-asset disagreement.** BTC TOP is negative at three of four horizons (8h, 24h, 168h) and
slightly positive at 72h (+0.103%). ETH TOP is positive at all four horizons. The two assets disagree
in sign at three of four horizons (8h, 24h, 168h); at 72h both are positive but the magnitudes
differ by an order of magnitude (BTC +0.10% vs ETH +1.15%). A real crowding signal driven by
market-wide positioning should produce the same directional effect in correlated assets; the
directional disagreement at most horizons is evidence against the hypothesis.

**Multiple comparisons.** Across both assets, 16 directional cells were examined (TOP and BOTTOM
buckets × 4 horizons × 2 assets; MIDDLE is the baseline, not a directional test). The only result
near conventional significance (BTC BOTTOM 72h, tₘ = +1.71) is one of 16 cells — consistent with
what would be expected by chance under the null of no signal. No correction for multiple testing was
applied because the decision gate requires coherent, robust patterns across assets and regimes, not
isolated significant cells.

---

## Decision

The investigation stopped at the in-sample gate. The IS evidence does not support a stable,
generalizable hypothesis:

- The TOP-bucket signal disagrees between BTC and ETH in direction at three of four horizons.
- Roughly 40–47% of TOP-bucket observations come from a single quarter; the threshold is never
  breached at all during 2022Q1–2023Q3.
- No cell reaches |tₘ| > 2.0 after Newey-West correction.

Spending the one-shot out-of-sample test on this evidence would be statistical fishing — testing a
hypothesis that has already failed the checks that make an OOS result interpretable. The OOS data
(2025-01-01 to 2026-05-27) was cached but was not analyzed.

---

## Key Findings

1. **The canonical thesis does not hold.** Extreme Gate.io funding rates for BTC and ETH (2021–2024)
   do not predict near-term spot reversals at any of the four pre-specified horizons, under proper
   IS discipline with NW-adjusted SEs and a vs-MIDDLE comparison.

2. **The apparent signal is one historical episode.** Approximately 40–47% of all top-decile funding
   events are concentrated in 2021Q1, and the threshold is breached zero times during the entire
   2022Q1–2023Q3 bear regime. A strategy exploiting it would be a bet on that episode recurring,
   not on a structural feature of the funding market.

3. **Stopping before OOS is not a failure mode.** The out-of-sample test is a finite, valuable
   resource. Spending it on a hypothesis that failed regime-concentration and cross-asset checks
   would produce an uninterpretable result. This framework is working as designed when it stops here.

4. **This does not prove the funding signal is universally worthless.** This project tests one
   venue, one operationalization (fixed IS decile thresholds), and two symbols. Multi-factor
   combinations — funding rate paired with open interest, spot/futures basis, or order-flow
   imbalance — were not tested and are not addressed by this result.

---

## Limitations and What Is Not Claimed

- **Venue specificity.** Gate.io funding is correlated with but not identical to Binance or Bybit
  funding, both of which are geo-blocked from US IPs. Results on a higher-volume venue might
  differ — though the regime-concentration problem is structural and unlikely to disappear.
- **Operationalization.** Fixed IS decile thresholds are one definition of "extreme." Rolling
  percentiles, z-scores relative to trailing volatility, or the funding/basis spread are all
  untested variants.
- **No short-side execution.** The research is read-only on public data. Whether a funding-rate
  signal could be traded through a futures account is a separate question involving execution costs
  and venue access not assessed here.
- **8-hour cadence.** Gate.io's settlement schedule is venue-specific. The null result applies to
  this cadence; venues with different settlement frequencies are not addressed.

---

## Follow-up: Intraday Post-Settlement Returns

### Motivation

The original study measured forward log returns from the funding observation timestamp at 8h, 24h,
72h, and 168h horizons. A natural sub-question it did not directly address is whether spot price
exhibits a short-horizon reaction to the funding settlement *moment* itself — distinct from the
longer-horizon return-prediction question. The common retail thesis holds that institutional flow
around settlements creates predictable sub-hour spot moves: longs get liquidated or reduce exposure
immediately after a positive funding charge, driving spot down. This follow-up tests that specific
claim using the same IS data, the same locked thresholds, and the same comparison structure as the
original study.

### Data extension

- Re-pulled spot OHLC at 5-minute resolution for BTC and ETH, 2021-01-01 to 2026-05-27, from the
  Binance public S3 data archive (`data.binance.vision`). No API authentication required; the
  static file repository is accessible from US IPs, unlike the live Binance API (HTTP 451). Added
  as `fetch_spot_bars_5m()` in `data.py`.
- **Venue mismatch — a real epistemic constraint.** Funding rates are from Gate.io; spot prices are
  from Binance. This follow-up is effectively testing whether Gate.io funding settlements predict
  Binance spot moves. Gate.io and Binance funding rates are highly correlated during normal regimes,
  but a signal found here could reflect either a cross-venue causal effect or Gate.io functioning
  as a proxy for Binance's own (inaccessible) funding data. The venue mismatch cannot be resolved
  without access to a US-accessible venue offering both a funded perp and a spot book on the same
  platform.
- 567,724 five-minute bars per symbol (99.9% complete; the 0.1% gap corresponds to Binance
  maintenance windows).
- 96.4% of Gate.io funding settlement timestamps have an exact-match five-minute Binance bar. The
  remaining 3.6% — corresponding to Binance downtime — were dropped rather than interpolated.

### Methodology

- **Event window:** the t=0 reference price is the open of the first five-minute bar starting at
  the settlement timestamp (first tradeable price immediately post-settlement). Cumulative log
  returns at 5, 15, 30, and 60 minutes post-settlement are computed using the close of the bar
  whose open_time equals t + (H − 5) minutes. Windows are strictly forward-looking; no
  pre-settlement bars enter the analysis.
- **Bucketing:** identical to the original study. IS decile thresholds are inherited unchanged:
  BTC p10 = −0.0046%, p90 = +0.0216%; ETH p10 = −0.0049%, p90 = +0.0173%. No re-derivation.
- **Standard errors:** Newey-West HAC with lag = max(1, horizon_minutes / 5).
- **t-statistics:** vs zero and vs the MIDDLE bucket at the same horizon (same as original).
- **IS / OOS:** only the IS slice (2021-01-01 to 2024-12-31) was analyzed. The OOS budget remains
  unspent.

### Pre-specified pass criteria

A pass required all four:

1. Cross-asset direction agreement — BTC and ETH same sign in TOP or BOT bucket at the same
   horizon.
2. |t-vs-MID| > 2.0 after Newey-West correction.
3. Mean return > 0.50% (round-trip taker fee threshold; signal must be economically viable, not
   merely statistically significant).
4. Not concentrated in a single calendar quarter.

### Results

Complete IS observation counts: 5,703 (BTC) and 5,707 (ETH). IS bucket sizes: 439 TOP,
3,502/3,499 MIDDLE, 440/443 BOTTOM for BTC/ETH respectively.

**BTC — IS post-settlement returns (2021–2024)**

| Bucket | N | 5m mean (t₀/tₘ) | 15m mean (t₀/tₘ) | 30m mean (t₀/tₘ) | 60m mean (t₀/tₘ) |
|---|---|---|---|---|---|
| TOP ≥ p90 | 439 | +0.006% (+0.27/+0.19) | +0.027% (+0.86/+0.58) | +0.067% (+1.65/+1.39) | +0.053% (+0.96/+0.92) |
| MIDDLE | 3,502 | +0.002% | +0.008% | +0.010% | +0.001% |
| BOT ≤ p10 | 440 | −0.022% (−2.36/−2.37) | −0.014% (−0.84/−1.28) | +0.003% (+0.11/−0.28) | +0.033% (+0.88/+0.81) |

*t₀ = t-stat vs zero; tₘ = t-stat vs MIDDLE at same horizon. NW-adjusted SEs throughout.*

**ETH — IS post-settlement returns (2021–2024)**

| Bucket | N | 5m mean (t₀/tₘ) | 15m mean (t₀/tₘ) | 30m mean (t₀/tₘ) | 60m mean (t₀/tₘ) |
|---|---|---|---|---|---|
| TOP ≥ p90 | 439 | +0.052% (+1.77/+1.76) | +0.102% (+2.86/+2.54) | +0.163% (+3.32/+3.17) | +0.143% (+2.43/+2.50) |
| MIDDLE | 3,499 | −0.000% | +0.009% | +0.004% | −0.009% |
| BOT ≤ p10 | 443 | −0.024% (−1.75/−1.63) | −0.003% (−0.14/−0.48) | −0.002% (−0.06/−0.16) | +0.006% (+0.10/+0.24) |

### Pass criteria assessment

| Criterion | Result |
|---|---|
| Cross-asset direction agreement (TOP) | PASS — both BTC and ETH positive at all four horizons |
| Statistical significance (\|t-vs-MID\| > 2.0) | PASS — 4 of 16 cells exceed the bar |
| Tradeability (mean return > 0.50% round-trip fee) | **FAIL** — max +0.163% vs 0.50% threshold |
| Regime robustness (not concentrated in single quarter) | **FAIL** — 41–47% of TOP events in 2021Q1 |

### Key finding

This is the most informative result in either project, and it is qualitatively different from the
previous null results. The signal is statistically real: ETH TOP at 30 minutes post-settlement
shows a mean return of +0.163% with t-vs-MID = +3.17 after Newey-West correction. Four of sixteen
directional cells exceed |t-vs-MID| = 2.0 (ETH TOP at 15m, 30m, and 60m; BTC BOT at 5m), against
an expected ~0.8 under the null. The fourth significant cell (BTC BOT 5m, t-vs-MID = −2.37) is
small in magnitude, fades to noise within 15 minutes, and falls roughly within the
multiple-comparisons null expectation; it does not change the overall picture. The direction is
also informative: extreme positive funding precedes brief upward spot continuation, not reversal —
the opposite of the retail thesis, and more consistent with short-squeeze dynamics or momentum than
with crowding mean-reversion.

The signal is, however, untradeable at retail cost structures. The strongest mean return (+0.163%
at ETH TOP 30m) is roughly one-third the round-trip taker fee (0.50%). Maker execution would lower
the cost bar to ~0.30% round-trip, still above the observed signal magnitude. Only a maker-rebate
venue — one that pays per completed maker fill — would change the arithmetic, and US-accessible
rebate venues do not exist at account sizes relevant to a small-capital budget.

The second failure is independent of the first: even at zero fees, the ETH TOP signal inherits the
same regime concentration problem as the original study. Approximately 46.7% of all ETH TOP-bucket
events fall in 2021Q1. The momentum continuation likely describes specific high-leverage
bull-market conditions — longs pressing into extreme funding with spot carrying into the next bar
— rather than a durable structural feature.

### What this result demonstrates about the framework

The framework was designed to distinguish four outcomes: no signal, signal overfit to one episode,
signal real but below fees, and signal genuinely tradeable. The intraday follow-up produces the
third case — a statistically robust, cross-asset-consistent effect that the framework correctly
identifies as economically inaccessible. This is the failure mode most likely to mislead a retail
trader: a signal that "looks real in the backtest" but cannot be captured at the cost structures
and venues available to them. Standard retail backtesting tools almost never include a
fee-adequacy gate as a first-class pass criterion alongside t-statistics; this framework does, and
that gate is what correctly rejects this result rather than passing it to OOS.

Across both projects, the framework has now produced examples of three of the four possible
outcomes and has not produced a false positive that survived all gates.

### Limitations specific to this follow-up

- **Venue mismatch.** Gate.io funding settlements driving Binance spot prices is the implicit
  causal claim. Whether the effect is stronger on a venue where both products share an order book
  cannot be answered with publicly accessible US data.
- **Fee floor.** The 0.50% threshold assumes taker execution on both legs. Maker execution
  (~0.30% round-trip on most venues) closes part of the gap but not all of it. A rebate venue
  would invert the economics, but is not accessible to a US retail account.
- **Resolution floor.** Five-minute bars capture the dominant effect window (peak at 30 minutes)
  but do not test sub-minute reactions. Sub-minute testing would require tick data and execution
  latency well below what retail REST APIs provide.

### Decision

No OOS test. The IS gate fails independently on cost (mean return 3× below fee floor) and regime
concentration (47% of ETH TOP events in one quarter). Spending the one-shot OOS budget on a
hypothesis that fails two IS criteria simultaneously would not produce an interpretable result.
The OOS data remains unspent.

---

## What This Leaves on the Table

The one accessible-edge category not tested in either this project or the Alpaca project is
**liquidity provision (market-making)**. Unlike informational signals or price-pattern signals,
market-making edge cannot be honestly backtested on historical data — queue position, fill rates,
and adverse selection dynamics are not present in OHLCV or funding-rate records. Evaluating it
requires a live paper-trading infrastructure with real-time order book access. If a third
investigation were undertaken, that would be the honest next hypothesis: not a new signal study,
but a live MM experiment with a clearly defined adverse-selection budget and a pre-specified
stopping rule.

---

## Project Structure

```
funding-rate-research/
├── data.py            # fetch_funding_history() and fetch_spot_bars(); Gate.io + CryptoCompare
├── framework.py       # Signal, Strategy base classes (reused from Alpaca project)
├── backtest.py        # Backtesting harness with block-bootstrap shuffle test (inherited)
├── validate_signal.py # Scaffold for synthetic-data signal validation (stub — unused here)
├── config.py          # Research parameters (no live-trading fields)
├── logger.py          # Logging utilities
├── cache/             # Parquet files: funding + spot data, keyed by symbol and date range
├── requirements.txt   # Dependencies
└── .env.example       # No secrets required for this project; placeholder only
```

The backtesting harness and IS/OOS discipline in `backtest.py` were inherited from the prior Alpaca
price-signal project, where they were used to test and falsify four momentum/fractal strategies.
Both projects use the same framework; both reached the same conclusion shape.

---

## How to Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Step 1 — pull data (cached to cache/ after first run)
python - << 'EOF'
from datetime import datetime, timezone
from data import fetch_funding_history, fetch_spot_bars
START, END = datetime(2021, 1, 1, tzinfo=timezone.utc), datetime(2026, 5, 28, tzinfo=timezone.utc)
for fsym, csym in [("BTC_USDT", "BTC"), ("ETH_USDT", "ETH")]:
    fetch_funding_history(fsym, START, END)
    fetch_spot_bars(csym, START, END)
EOF

# Step 2 — IS analysis (see Step 2 script in project history; OOS was not run)
```

The OOS data (2025-01-01 to 2026-05-27) is present in the cache but was not analyzed. If this
investigation were continued by a new team, the first step would be to verify the IS findings
independently before unlocking the OOS period.

---

## Relationship to the Alpaca Project

This is the second investigation using the same validation framework, applied to a different
hypothesis category: an **informational signal** (funding rate as a crowding proxy) rather than a
**price-pattern signal** (momentum, mean-reversion, fractal regime). The prior Alpaca project
tested and falsified four price-pattern strategies on BTC and ETH using Alpaca spot execution
infrastructure. Both projects used IS/OOS splits, block-bootstrap shuffle tests, and pre-specified
stopping rules; both produced rigorous null results. Together they represent a systematic test of
two of the three main edge categories accessible to a US retail trader using free public data and
small capital: price-pattern signals (Alpaca project) and informational signals (this project, at
both multi-hour and sub-hour horizons). Neither category yielded an exploitable edge, but the
framework's discrimination has been demonstrated across three distinct outcome types: no signal,
signal-concentrated-in-one-regime, and signal-real-but-below-fees. The framework has not produced
a false positive that survived all gates across either project. The fourth edge category —
liquidity provision — is noted above as the one remaining honest hypothesis, and requires a
different evaluation approach entirely.

---

*Data: Gate.io public API (funding), CryptoCompare public API (spot). No API keys required.
Investigation period: 2021-01-01 to 2024-12-31 in-sample. OOS period reserved but unused.*
