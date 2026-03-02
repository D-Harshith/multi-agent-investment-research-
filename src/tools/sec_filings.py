"""SEC EDGAR filings retrieval tool."""

import httpx
import json
from datetime import datetime, timedelta

SEC_HEADERS = {"User-Agent": "InvestmentResearch research@example.com"}


async def fetch_sec_filings(ticker: str, filing_type: str = "all", count: int = 3) -> dict:
    """Fetch recent SEC filing metadata from EDGAR."""
    try:
        async with httpx.AsyncClient() as client:
            tickers_resp = await client.get(
                "https://www.sec.gov/files/company_tickers.json",
                headers=SEC_HEADERS
            )
            tickers_data = tickers_resp.json()

            cik = None
            for entry in tickers_data.values():
                if entry["ticker"].upper() == ticker.upper():
                    cik = str(entry["cik_str"]).zfill(10)
                    break

            if not cik:
                return {"error": f"CIK not found for {ticker}"}

            filings_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
            filings_resp = await client.get(filings_url, headers=SEC_HEADERS)
            filings_data = filings_resp.json()

            recent = filings_data.get("filings", {}).get("recent", {})
            forms = recent.get("form", [])
            dates = recent.get("filingDate", [])
            descriptions = recent.get("primaryDocDescription", [])
            accessions = recent.get("accessionNumber", [])

            results = []
            found = 0
            for i, form in enumerate(forms):
                if filing_type != "all" and form != filing_type:
                    continue
                if form in ["10-K", "10-Q", "8-K"]:
                    results.append({
                        "form": form,
                        "filing_date": dates[i] if i < len(dates) else "N/A",
                        "description": descriptions[i] if i < len(descriptions) else "N/A",
                        "accession": accessions[i] if i < len(accessions) else "N/A",
                        "url": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type={form}"
                    })
                    found += 1
                    if found >= count:
                        break

            return {"ticker": ticker, "filings": results}

    except Exception as e:
        return {"error": str(e)}


def fetch_sec_filings_sync(ticker: str, filing_type: str = "all", count: int = 3) -> dict:
    """Synchronous wrapper around the async filing fetcher."""
    import asyncio
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(
                    asyncio.run, fetch_sec_filings(ticker, filing_type, count)
                ).result()
            return result
        else:
            return loop.run_until_complete(fetch_sec_filings(ticker, filing_type, count))
    except RuntimeError:
        return asyncio.run(fetch_sec_filings(ticker, filing_type, count))
