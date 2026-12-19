# Financial Data Vendor Landscape & Dataset Evaluation

**Harshit Kumar** · MBA (Finance & Analytics), University of Delhi · Self-initiated research project, December 2026

Map the datasets an investment firm actually buys — who sells them, how they are delivered, and what
licensing and compliance questions decide whether they can be used — then test a public dataset
(SEC EDGAR) with the same evaluation framework I would apply to a vendor trial.

## Contents

| File | What it is |
|---|---|
| `data/vendor_landscape.csv` | 32 vendor/dataset entries across 6 categories, with coverage, delivery, investment use case, licensing/compliance watch-outs and trial-evaluation focus |
| `data/evaluation_scorecard.csv` | Weighted trial-evaluation framework (data quality 20%, coverage 15%, licensing 15%, compliance 10%, …) with a concrete trial test per criterion |
| `data/subscription_tracker_template.csv` | Template for recording subscriptions, owners, users, licence type, renewal and notice dates |
| `edgar_data_quality_checks.py` | Python script running data-quality checks on SEC EDGAR's public JSON APIs |
| `data/edgar_dq_results.csv` | Results of the EDGAR checks (10 large US filers, 19 Dec 2026) |

## Landscape in brief (32 entries, 6 categories)

- **Market data & terminals** — Bloomberg, LSEG, FactSet, ICE, Nasdaq Data Link, Cboe. Terminals bundle
  data with workflow; feeds/APIs unbundle it for systematic use. Licence rights (display vs non-display,
  derived data, redistribution) differ sharply between the two and drive cost more than coverage does.
- **Fundamentals, estimates & research** — S&P Capital IQ, Morningstar, Visible Alpha, LSEG I/B/E/S,
  AlphaSense. Differentiators: standardisation of reported financials, estimate-revision history,
  point-in-time integrity.
- **Private markets** — PitchBook, Crunchbase, CB Insights, Preqin, Tracxn. Coverage claims need
  sample-based verification; entity deduplication and update lag are the usual failure points.
- **Alternative data** — Second Measure, YipitData, Sensor Tower, Similarweb, Placer.ai, RavenPack,
  LinkUp/Revelio, Planet Labs. Value concentrates in panels that cannot be replicated (card
  transactions, geolocation, satellite); web-scraped data can often be built in-house. Consent,
  privacy and MNPI diligence is a gating item.
- **ESG, credit & risk** — MSCI, Sustainalytics, Moody's, Fitch. Methodology changes and restated
  scores must be tracked like restated financials.
- **Filings, public data & marketplaces** — SEC EDGAR, FRED, CMIE Prowess, Eagle Alpha/Neudata.
  Public data is the benchmark every paid dataset should beat; marketplaces speed up discovery but the
  underlying vendor licence still governs use.

## Hands-on check: SEC EDGAR data quality

Python checks on 10 large US filers (AAPL, MSFT, AMZN, GOOGL, META, NVDA, JPM, XOM, WMT, TSLA),
following SEC fair-access rules (declared User-Agent, <10 requests/sec):

- **Integrity is strong:** 0 duplicate accession numbers across 34,507 recent filings — filing IDs
  are reliable keys.
- **Point-in-time risk is the real issue:** of 7,546 XBRL facts (Assets, Revenues, Net Income,
  Diluted EPS), grouped by unit+start+end (so 3-month vs 9-month values in a 10-Q are not conflated),
  4,324 were repeat reports of the same period in later filings and 292 periods showed a changed
  value across filings. Without as-reported vs revised storage and filing timestamps, backtests
  embed look-ahead bias. Note the filing count is JPMorgan-heavy (26,436 of 34,507, mostly
  prospectus filings; the other nine filers contribute ~1,000 each).
- **Taxonomy inconsistency:** the standard `Revenues` tag is absent for Amazon and sparse for
  Apple/Microsoft, so single-tag pulls silently under-cover — exactly the standardisation paid
  fundamentals vendors sell.
- **Identifier continuity:** ticker XOM currently resolves to a recently formed holding entity
  (60 filings vs 1,000+ for peers), so ticker-based history joins break on entity changes.

## What this means in practice

Dataset onboarding should be treated as a controls process, not a purchase: documented evaluation
scorecard, licence and compliance sign-off, identifier/point-in-time tests during trial, and a
subscription register tracking owner, users, renewal and notice dates so renewals are negotiated
from usage evidence. That is the workflow this project prototypes.

## Method & limits

Public sources only (vendor pages and industry comparisons, Dec 2026); no vendor contacted, no trial
run, no pricing quoted (institutional data is quote-based). Coverage/licence details require vendor
confirmation during trial. EDGAR sample is 10 large-cap US filers, not the full universe.

## Run the checks

```bash
pip install requests
python edgar_data_quality_checks.py   # writes edgar_dq_results.csv
```
