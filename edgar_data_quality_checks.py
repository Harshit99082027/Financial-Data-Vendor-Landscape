"""
SEC EDGAR data-quality checks — Financial Data Vendor Landscape project.
Author: Harshit Kumar (self-initiated research project, December 2026)

Purpose: apply the dataset-evaluation scorecard to a public dataset (SEC EDGAR)
the way a Firmwide Data team would evaluate a vendor trial: coverage,
completeness, duplicates, restatements, timeliness and identifier integrity.

Data source: SEC EDGAR public JSON APIs (data.sec.gov), accessed under the
SEC fair-access policy (declared User-Agent, well under 10 requests/second).
No API key required. Output: edgar_dq_results.csv + printed summary.
"""

import csv
import time
from collections import Counter, defaultdict
from datetime import date, datetime

import requests

HEADERS = {
    "User-Agent": "Harshit Kumar research project vatsharsh1004@gmail.com",
    "Accept-Encoding": "gzip, deflate",
    "Host": "data.sec.gov",
}
TICKERS = ["AAPL", "MSFT", "AMZN", "GOOGL", "META", "NVDA", "JPM", "XOM", "WMT", "TSLA"]
CONCEPTS = ["Assets", "Revenues", "NetIncomeLoss", "EarningsPerShareDiluted"]


def get_json(url, host="data.sec.gov"):
    headers = dict(HEADERS, Host=host)
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    time.sleep(0.2)  # stay well under SEC fair-access limit
    return resp.json()


def main():
    # 1) Identifier mapping: ticker -> CIK
    tickers = get_json("https://www.sec.gov/files/company_tickers.json", host="www.sec.gov")
    cik_by_ticker = {row["ticker"]: row["cik_str"] for row in tickers.values()}
    print(f"EDGAR ticker->CIK mapping records: {len(cik_by_ticker):,}")

    rows = []
    today = date.today()
    for ticker in TICKERS:
        cik = str(cik_by_ticker[ticker]).zfill(10)
        sub = get_json(f"https://data.sec.gov/submissions/CIK{cik}.json")
        recent = sub["filings"]["recent"]
        n = len(recent["accessionNumber"])
        accessions = recent["accessionNumber"]
        forms = Counter(recent["form"])
        filing_dates = [d for d in recent["filingDate"] if d]
        latest = max(filing_dates) if filing_dates else None
        days_since_latest = (
            (today - datetime.strptime(latest, "%Y-%m-%d").date()).days if latest else None
        )
        dup_accessions = n - len(set(accessions))
        missing_primary_doc = sum(1 for d in recent["primaryDocument"] if not d)

        # 2) XBRL facts: duplicates, restatements, concept coverage
        facts = get_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json")
        gaap = facts.get("facts", {}).get("us-gaap", {})
        concept_stats = {}
        total_facts = 0
        duplicate_period_facts = 0
        restated_values = 0
        for concept in CONCEPTS:
            units = gaap.get(concept, {}).get("units", {})
            entries = [e for unit_entries in units.values() for e in unit_entries]
            total_facts += len(entries)
            # Group by unit + start + end: flow concepts legitimately report
            # 3-month and 9-month values for the same period-end in one 10-Q,
            # so period-end alone would over-count duplicates/restatements.
            by_period = defaultdict(set)
            seen = Counter()
            for unit, unit_entries in units.items():
                for e in unit_entries:
                    key = (unit, e.get("start"), e.get("end"))
                    seen[key] += 1
                    by_period[key].add(e.get("val"))
            duplicate_period_facts += sum(c - 1 for c in seen.values() if c > 1)
            restated_values += sum(1 for vals in by_period.values() if len(vals) > 1)
            concept_stats[concept] = len(entries)

        rows.append(
            {
                "ticker": ticker,
                "company": sub.get("name"),
                "cik": cik,
                "recent_filings_checked": n,
                "duplicate_accession_numbers": dup_accessions,
                "filings_missing_primary_document": missing_primary_doc,
                "latest_filing_date": latest,
                "days_since_latest_filing": days_since_latest,
                "top_forms": "; ".join(f"{f}:{c}" for f, c in forms.most_common(4)),
                "xbrl_facts_checked_4_concepts": total_facts,
                "repeat_reports_same_period": duplicate_period_facts,
                "periods_with_changed_values": restated_values,
                **{f"facts_{c}": concept_stats[c] for c in CONCEPTS},
            }
        )
        print(f"{ticker}: {n} filings, latest {latest}, "
              f"{total_facts:,} XBRL facts, {duplicate_period_facts} duplicate-period facts, "
              f"{restated_values} restated periods")

    out = "edgar_dq_results.csv"
    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print("\nSummary across", len(rows), "companies")
    print("Total recent filings checked:", sum(r["recent_filings_checked"] for r in rows))
    print("Duplicate accession numbers:", sum(r["duplicate_accession_numbers"] for r in rows))
    print("Total XBRL facts checked:", sum(r["xbrl_facts_checked_4_concepts"] for r in rows))
    print("Repeat reports of same unit+start+end period:",
          sum(r["repeat_reports_same_period"] for r in rows))
    print("Periods with changed values across filings:", sum(r["periods_with_changed_values"] for r in rows))
    print("Wrote", out)


if __name__ == "__main__":
    main()
