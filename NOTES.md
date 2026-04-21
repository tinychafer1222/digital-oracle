# Optimization Notes

Changes are recorded in reverse chronological order.

---

## 2026-04-21 — Iteration 3 (commit `TBD`)

**Motivation**: iter2 validation exposed two problems:
1. Pricing channel criterion (Step 2 pre-step) was too narrow — required a direct prediction market contract, causing NVDA scenarios (China market zero, US tariffs, earnings, FOMC) to be incorrectly rejected as "not qualifying" Event Anchors
2. When ATM IV bid/ask = 0 (after-hours data), the skill silently fell back to RV-based GBM without declaring the methodology switch in the report, causing a +15pp probability jump (33% → 48%) that appeared unexplained

**Files modified**: `SKILL.md`

**Changes made**:

| Location | Change |
|----------|--------|
| Step 2 pre-step, criterion (c) | Expanded Pricing channel from a single condition ("prediction market / options / futures / price move") to 4 enumerated observable linkages (i) price move in underlying or related instrument, (ii) scheduled follow-up disclosures priced via IV or futures term structure, (iii) prediction market with non-trivial volume, (iv) regulatory/competitive event with measurable sector reaction within 5 days. Added explicit instruction not to narrow to "direct prediction market contract only." |
| Step 2 pre-step, FAQ | Added 3 pricing channel examples illustrating conditions (i), (ii), and (iv) with concrete scenarios |
| Step 4, after YFinanceProvider code block | New "IV Reliability Check" block: 3 unreliability triggers (IV < 10%, bid/ask = 0, spread > 20% of mid), mandatory RV fallback procedure, and required in-report disclosure language |

**Expected impact**:
- Event Anchors should now correctly recognize NVDA's China market zero, tariff executive orders, upcoming earnings, and FOMC as qualifying events under conditions (i), (ii), and (iv)
- Any probability derived from RV-based GBM (instead of options IV) will be explicitly flagged in the report with the reason and a 10–20pp uncertainty caveat

---

## 2026-04-21 — Iteration 2 (commit `2f2c6a1`)

**Motivation**: Comparison of two NVDA analysis reports (2026-04-20 vs 2026-04-21) showed the optimized version lost two structural components that materially improve report quality:
1. Hard event anchors were absent or mixed with soft signals (analyst targets, PEG/PE)
2. Risk appetite regime was not systematically derived from proxies — proxies existed in signal menus but were optional and unstructured

**Files modified**: `SKILL.md` only

**Changes made** (6 insertions across 4 sections):

| Location | Change |
|----------|--------|
| Step 2 pre-step | New "⚑ Pre-step: Catalog Hard Event Anchors" block with 3-criteria definition, 5+5 Qualifies/Does-NOT-qualify FAQ, mandatory Layer 1 requirement |
| Step 3 opening | Criterion 0 (event anchor override): event-driven signals are retained regardless of criteria 1–3, marked `[Event-driven, low-weight]` if failing; highest priority rule |
| Step 5 dimensions | Changed "Four" to "Five"; added 5th dimension: Event→Signal transmission chain with format template and N/A fallback |
| Step 6 Layer 1 | Fixed format: Event Anchors table (Event / Primary Source / Date / Pricing Channel / Market Response); cap at 5–7 events; explicit N/A declaration when no hard events qualify |
| Step 6 Analysis | New "Event → Signal Transmission Chain" section between Key Divergences and Time Stratification |
| Step 6 Sub-conclusions | New mandatory "Risk Appetite Regime" row (4-tier: Risk-on / Neutral / Risk-off / Transitional); ≥2/3 proxy rule; requires ≥2 of: BTC futures basis, HY OAS, Copper/Gold; >7-day staleness down-weight rule |

**Expected impact on output structure**:
- Reports now have a fixed Layer 1 that distinguishes hard catalysts from market-wide signals
- Analysts cannot silently omit event→signal causality — it must be traced explicitly
- Risk appetite regime is machine-readable (4 fixed values) rather than free prose
- Prevents conflation of "analyst thinks X" with "the market has priced X"

---

## 2026-04-20 — Iteration 1 (commit `93fed03`)

**Motivation**: Baseline SKILL.md used web search for structured data (VIX, OAS, MOVE) and lacked explicit Step 1–3 methodology output, path-dependent probability corrections, and options analytics structure.

**Files modified**: `SKILL.md`, `digital_oracle/__init__.py`, `digital_oracle/providers/__init__.py`, `digital_oracle/providers/fred.py`, `references/providers.md`, `tests/test_fred_provider.py`

**Changes made**:
- Added FredProvider (15th provider) replacing web search for VIX/OAS/MOVE
- Explicit Step 1–3 output in workflow
- Path-dependent probability correction (touch prob ≈ 1.5–1.8 × terminal delta)
- IV skew / term structure explicit calculation requirement
- Insider data specificity (shares + USD amount)
- Scenario threshold hardened (-20% as hard boundary)
- Per-window delta in time stratification
