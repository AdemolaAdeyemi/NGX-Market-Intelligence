"""
NGX Data Pipeline — ETL Module
================================
Extract → Transform → Load pipeline for NGX market data.
Demonstrates data engineering skills critical for NGX's
market data solutions and analytics infrastructure.
"""

import csv
import json
import statistics
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any


class DataPipeline:
    """
    ETL pipeline that extracts raw market data, transforms it
    into clean analytics-ready format, and loads it to outputs.
    """

    def __init__(self, data_dir: str = "data", output_dir: str = "reports"):
        self.data_dir   = Path(data_dir)
        self.output_dir = Path(output_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._log: list = []

    # ── Extract ─────────────────────────────────────────────────────────────

    def extract_from_json(self, filepath: str) -> list:
        """Extract records from a JSON data file."""
        self._log_step("EXTRACT", f"Reading {filepath}")
        with open(filepath) as f:
            data = json.load(f)
        self._log_step("EXTRACT", f"Loaded {len(data) if isinstance(data, list) else 1} records")
        return data if isinstance(data, list) else [data]

    def extract_from_csv(self, filepath: str) -> list:
        """Extract records from a CSV data file."""
        self._log_step("EXTRACT", f"Reading CSV {filepath}")
        with open(filepath, newline="") as f:
            reader = csv.DictReader(f)
            records = list(reader)
        self._log_step("EXTRACT", f"Loaded {len(records)} rows")
        return records

    # ── Transform ───────────────────────────────────────────────────────────

    def transform_trade_records(self, raw: list) -> list:
        """
        Clean and enrich raw trade records:
        - Normalise field names
        - Calculate derived metrics (value, change %)
        - Flag anomalies
        - Standardise data types
        """
        self._log_step("TRANSFORM", f"Processing {len(raw)} trade records")
        cleaned = []

        for record in raw:
            try:
                close  = float(record.get("close", 0))
                open_  = float(record.get("open", close))
                vol    = int(record.get("volume", 0))

                change_pct = ((close - open_) / open_ * 100) if open_ > 0 else 0

                cleaned.append({
                    "symbol"       : str(record.get("symbol", "")).upper().strip(),
                    "name"         : str(record.get("name", "")).strip(),
                    "sector"       : str(record.get("sector", "Unknown")).strip(),
                    "open"         : round(open_, 2),
                    "close"        : round(close, 2),
                    "change_pct"   : round(change_pct, 2),
                    "volume"       : vol,
                    "trade_value"  : round(close * vol, 2),
                    "is_gainer"    : change_pct > 0,
                    "is_anomaly"   : abs(change_pct) > 9.0,
                    "processed_at" : datetime.now().isoformat(),
                })
            except (ValueError, TypeError) as e:
                self._log_step("TRANSFORM", f"Skipped malformed record: {e}")

        self._log_step("TRANSFORM", f"Cleaned {len(cleaned)} records successfully")
        return cleaned

    def compute_rolling_statistics(self, price_series: list, window: int = 20) -> list:
        """
        Compute rolling statistics for trend analysis:
        Moving average, volatility, and RSI approximation.
        """
        self._log_step("TRANSFORM", f"Computing {window}-day rolling stats")
        enriched = []

        for i, point in enumerate(price_series):
            window_data  = price_series[max(0, i - window + 1): i + 1]
            prices       = [p["close"] for p in window_data]

            ma    = round(statistics.mean(prices), 2) if prices else None
            vol   = round(statistics.stdev(prices), 4) if len(prices) > 1 else None
            trend = "UP" if len(prices) > 1 and prices[-1] > prices[0] else "DOWN"

            enriched.append({
                **point,
                f"ma_{window}"       : ma,
                f"volatility_{window}": vol,
                "trend"              : trend,
            })

        return enriched

    def aggregate_by_sector(self, trades: list) -> list:
        """Aggregate trade data by sector for sector-level analytics."""
        self._log_step("TRANSFORM", "Aggregating by sector")
        sector_map: dict = {}

        for t in trades:
            s = t["sector"]
            if s not in sector_map:
                sector_map[s] = {"sector": s, "companies": 0,
                                  "values": [], "changes": [], "volumes": []}
            sector_map[s]["companies"]  += 1
            sector_map[s]["values"].append(t["trade_value"])
            sector_map[s]["changes"].append(t["change_pct"])
            sector_map[s]["volumes"].append(t["volume"])

        result = []
        for s, d in sector_map.items():
            result.append({
                "sector"          : s,
                "company_count"   : d["companies"],
                "avg_change_pct"  : round(statistics.mean(d["changes"]), 2),
                "total_value_bn"  : round(sum(d["values"]) / 1e9, 3),
                "total_volume"    : sum(d["volumes"]),
                "volatility"      : round(statistics.stdev(d["changes"])
                                          if len(d["changes"]) > 1 else 0, 3),
            })

        return sorted(result, key=lambda x: x["avg_change_pct"], reverse=True)

    # ── Load ────────────────────────────────────────────────────────────────

    def load_to_json(self, data: Any, filename: str) -> str:
        """Write processed data to a JSON file."""
        filepath = self.output_dir / filename
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        self._log_step("LOAD", f"Wrote {filepath}")
        return str(filepath)

    def load_to_csv(self, records: list, filename: str) -> str:
        """Write processed records to a CSV file."""
        if not records:
            return ""
        filepath = self.output_dir / filename
        with open(filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)
        self._log_step("LOAD", f"Wrote {len(records)} rows → {filepath}")
        return str(filepath)

    # ── Orchestrator ────────────────────────────────────────────────────────

    def run_daily_pipeline(self, trades: list) -> dict:
        """
        Full daily ETL pipeline:
        Extract → Clean → Enrich → Aggregate → Export.
        """
        print("\n[DataPipeline] Starting daily ETL run...")
        print("─" * 50)

        # Transform
        cleaned   = self.transform_trade_records(trades)
        sectors   = self.aggregate_by_sector(cleaned)

        # Load
        t_path = self.load_to_csv(cleaned,  f"trades_{datetime.now().strftime('%Y%m%d')}.csv")
        s_path = self.load_to_json(sectors,  f"sectors_{datetime.now().strftime('%Y%m%d')}.json")

        self._print_log()

        return {
            "pipeline_id"    : f"ETL_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "records_in"     : len(trades),
            "records_out"    : len(cleaned),
            "outputs"        : [t_path, s_path],
            "sector_count"   : len(sectors),
            "completed_at"   : datetime.now().isoformat(),
        }

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _log_step(self, stage: str, msg: str):
        entry = f"[{stage:10s}] {msg}"
        self._log.append(entry)
        print(f"  {entry}")

    def _print_log(self):
        print(f"\n  Pipeline completed — {len(self._log)} steps logged.")


# ── Entry Point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    from src.analytics.market_engine import MarketDataEngine

    engine = MarketDataEngine()
    trades = engine.simulate_today_trades()

    pipeline = DataPipeline()
    result   = pipeline.run_daily_pipeline(trades)

    print(f"\n  ✅ Pipeline done. Outputs: {result['outputs']}")
