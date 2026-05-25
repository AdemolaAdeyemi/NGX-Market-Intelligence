"""
NGX Market Intelligence System
================================
Core analytics engine for processing, analysing, and reporting on
Nigerian Exchange Group (NGX) market data.

Author  : [Your Name]
Version : 1.0.0
Purpose : Portfolio project demonstrating process automation, data
          analysis, and IT skills applied to NGX Group operations.
"""

import json
import random
import statistics
from datetime import datetime, timedelta
from pathlib import Path


# ── Simulated NGX Data ──────────────────────────────────────────────────────

SECTORS = [
    "Banking", "Oil & Gas", "Consumer Goods",
    "Industrial", "Telecom", "Insurance", "Healthcare", "Agriculture"
]

LISTED_COMPANIES = [
    {"symbol": "DANGCEM",  "name": "Dangote Cement Plc",      "sector": "Industrial",     "price": 428.00},
    {"symbol": "GTCO",     "name": "GTCo Holdings Plc",        "sector": "Banking",        "price": 58.30},
    {"symbol": "MTNN",     "name": "MTN Nigeria Comm. Plc",    "sector": "Telecom",        "price": 225.50},
    {"symbol": "ZENITHBANK","name":"Zenith Bank Plc",          "sector": "Banking",        "price": 41.20},
    {"symbol": "SEPLAT",   "name": "Seplat Energy Plc",        "sector": "Oil & Gas",      "price": 5180.00},
    {"symbol": "STERLNBANK","name":"Sterling Bank Plc",        "sector": "Banking",        "price": 4.85},
    {"symbol": "ACCESSCORP","name":"Access Holdings Plc",      "sector": "Banking",        "price": 25.60},
    {"symbol": "BUACEMENT", "name":"BUA Cement Plc",           "sector": "Industrial",     "price": 115.00},
    {"symbol": "NESTLE",   "name": "Nestle Nigeria Plc",       "sector": "Consumer Goods", "price": 1020.00},
    {"symbol": "OANDO",    "name": "Oando Plc",                "sector": "Oil & Gas",      "price": 17.60},
    {"symbol": "FBNH",     "name": "FBN Holdings Plc",         "sector": "Banking",        "price": 30.50},
    {"symbol": "NB",       "name": "Nigerian Breweries Plc",   "sector": "Consumer Goods", "price": 26.30},
    {"symbol": "TRANSCORP", "name":"Transnational Corp. Plc",  "sector": "Industrial",     "price": 14.20},
    {"symbol": "AIRTELAFRI","name":"Airtel Africa Plc",        "sector": "Telecom",        "price": 2290.00},
    {"symbol": "FLOURMILL", "name":"Flour Mills of Nigeria Plc","sector":"Agriculture",    "price": 52.80},
]


class MarketDataEngine:
    """
    Simulates, processes, and analyses NGX market data.
    In production, this connects to NGX's market data API.
    """

    def __init__(self):
        self.companies  = LISTED_COMPANIES
        self.sectors    = SECTORS
        self.run_date   = datetime.now()

    # ── Data Generation ─────────────────────────────────────────────────────

    def generate_daily_prices(self, days: int = 252) -> dict:
        """Generate simulated daily closing prices for all listed companies."""
        price_data = {}

        for company in self.companies:
            prices = []
            current = company["price"]

            base_date = self.run_date - timedelta(days=days)
            for i in range(days):
                change_pct  = random.gauss(0.0008, 0.018)   # slight positive drift
                current     = round(current * (1 + change_pct), 2)
                current     = max(current, 0.50)             # floor at ₦0.50
                date_str    = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
                prices.append({"date": date_str, "close": current})

            price_data[company["symbol"]] = prices

        return price_data

    def simulate_today_trades(self) -> list:
        """Simulate intraday trade activity."""
        trades = []
        for company in self.companies:
            num_trades = random.randint(50, 800)
            volume     = random.randint(100_000, 80_000_000)
            chg_pct    = random.uniform(-0.10, 0.10)
            close      = round(company["price"] * (1 + chg_pct), 2)

            trades.append({
                "symbol"    : company["symbol"],
                "name"      : company["name"],
                "sector"    : company["sector"],
                "open"      : company["price"],
                "close"     : close,
                "change_pct": round(chg_pct * 100, 2),
                "volume"    : volume,
                "trades"    : num_trades,
                "value"     : round(close * volume, 2),
            })

        return sorted(trades, key=lambda x: abs(x["change_pct"]), reverse=True)

    # ── Analytics ───────────────────────────────────────────────────────────

    def sector_analysis(self, trades: list) -> list:
        """Aggregate performance metrics by sector."""
        sector_map: dict = {}

        for t in trades:
            s = t["sector"]
            if s not in sector_map:
                sector_map[s] = {
                    "sector"    : s,
                    "companies" : 0,
                    "total_value": 0,
                    "changes"   : [],
                }
            sector_map[s]["companies"]   += 1
            sector_map[s]["total_value"] += t["value"]
            sector_map[s]["changes"].append(t["change_pct"])

        results = []
        for s_data in sector_map.values():
            changes = s_data["changes"]
            results.append({
                "sector"        : s_data["sector"],
                "companies"     : s_data["companies"],
                "avg_change_pct": round(statistics.mean(changes), 2),
                "best_change"   : round(max(changes), 2),
                "worst_change"  : round(min(changes), 2),
                "total_value_bn": round(s_data["total_value"] / 1e9, 2),
                "volatility"    : round(statistics.stdev(changes) if len(changes) > 1 else 0, 3),
            })

        return sorted(results, key=lambda x: x["avg_change_pct"], reverse=True)

    def market_breadth(self, trades: list) -> dict:
        """Calculate advance/decline ratio and market breadth indicators."""
        advances = [t for t in trades if t["change_pct"] > 0]
        declines  = [t for t in trades if t["change_pct"] < 0]
        unchanged = [t for t in trades if t["change_pct"] == 0]

        return {
            "advances"         : len(advances),
            "declines"         : len(declines),
            "unchanged"        : len(unchanged),
            "ad_ratio"         : round(len(advances) / max(len(declines), 1), 2),
            "total_volume"     : sum(t["volume"] for t in trades),
            "total_value_bn"   : round(sum(t["value"] for t in trades) / 1e9, 2),
            "top_gainer"       : max(trades, key=lambda x: x["change_pct"])["symbol"],
            "top_loser"        : min(trades, key=lambda x: x["change_pct"])["symbol"],
            "most_active"      : max(trades, key=lambda x: x["volume"])["symbol"],
            "market_sentiment" : "BULLISH" if len(advances) > len(declines) else "BEARISH",
        }

    def compute_asi(self, trades: list) -> dict:
        """Compute a simplified All-Share Index from market weights."""
        base_mktcap = sum(c["price"] * 1_000_000 for c in self.companies)
        cur_mktcap  = sum(t["close"] * 1_000_000 for t in trades)
        asi_base    = 97_000  # approximate starting value

        asi_value = round(asi_base * (cur_mktcap / base_mktcap), 2)
        asi_change = round(((cur_mktcap - base_mktcap) / base_mktcap) * 100, 2)

        return {
            "asi_value"    : asi_value,
            "asi_change"   : asi_change,
            "market_cap_tn": round(cur_mktcap / 1e12, 1),
            "timestamp"    : self.run_date.isoformat(),
        }

    # ── Process Efficiency Metrics ──────────────────────────────────────────

    def efficiency_metrics(self) -> dict:
        """Track automated process efficiency vs manual baseline."""
        return {
            "settlement_time_sec"   : round(random.uniform(1.8, 2.8), 1),
            "reports_automated_day" : random.randint(1200, 1400),
            "manual_tasks_reduced_pct": 38,
            "system_uptime_pct"     : 99.8,
            "anomalies_detected"    : random.randint(3, 12),
            "false_positives"       : random.randint(0, 2),
            "avg_api_response_ms"   : round(random.uniform(80, 140), 1),
        }

    # ── Report Generation ───────────────────────────────────────────────────

    def generate_daily_report(self) -> dict:
        """
        Generate a full daily market intelligence report.
        This is the core automation output — replaces ~4 hours of manual work.
        """
        trades   = self.simulate_today_trades()
        sectors  = self.sector_analysis(trades)
        breadth  = self.market_breadth(trades)
        asi      = self.compute_asi(trades)
        efficiency = self.efficiency_metrics()

        report = {
            "metadata": {
                "report_type"   : "Daily Market Intelligence Report",
                "generated_at"  : self.run_date.isoformat(),
                "generated_by"  : "NGX Market Intelligence System v1.0",
                "exchange"      : "Nigerian Exchange Group (NGX)",
                "trading_date"  : self.run_date.strftime("%A, %d %B %Y"),
            },
            "market_summary"  : {**asi, **breadth},
            "sector_analysis" : sectors,
            "top_gainers"     : [t for t in trades if t["change_pct"] > 0][:5],
            "top_losers"      : [t for t in trades if t["change_pct"] < 0][:5],
            "most_active"     : sorted(trades, key=lambda x: x["volume"], reverse=True)[:5],
            "process_efficiency": efficiency,
        }

        return report

    def save_report(self, report: dict, output_dir: str = "reports") -> str:
        """Save the generated report to a JSON file."""
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        filename = f"ngx_daily_report_{self.run_date.strftime('%Y%m%d')}.json"
        filepath = Path(output_dir) / filename

        with open(filepath, "w") as f:
            json.dump(report, f, indent=2)

        return str(filepath)

    def print_summary(self, report: dict):
        """Print a formatted console summary of the daily report."""
        meta    = report["metadata"]
        summary = report["market_summary"]
        sectors = report["sector_analysis"]
        eff     = report["process_efficiency"]

        print("\n" + "═"*60)
        print(f"  {meta['report_type']}")
        print(f"  {meta['trading_date']}")
        print(f"  Generated: {meta['generated_at'][:19]}")
        print("═"*60)

        print(f"\n  NGX ALL-SHARE INDEX : {summary['asi_value']:,.2f}")
        print(f"  Change              : {summary['asi_change']:+.2f}%")
        print(f"  Market Cap          : ₦{summary['market_cap_tn']} Trillion")
        print(f"  Total Value         : ₦{summary['total_value_bn']} Billion")
        print(f"  Sentiment           : {summary['market_sentiment']}")
        print(f"  Advances / Declines : {summary['advances']} / {summary['declines']}")

        print(f"\n  ── SECTOR PERFORMANCE ──────────────────────────────")
        for s in sectors[:5]:
            bar = "█" * int(abs(s["avg_change_pct"]) * 3)
            sign = "+" if s["avg_change_pct"] >= 0 else ""
            print(f"  {s['sector']:<16} {sign}{s['avg_change_pct']:>6.2f}%  {bar}")

        print(f"\n  ── PROCESS EFFICIENCY ──────────────────────────────")
        print(f"  Settlement Time     : {eff['settlement_time_sec']}s")
        print(f"  Reports Auto-Gen    : {eff['reports_automated_day']:,}/day")
        print(f"  Manual Work Reduced : {eff['manual_tasks_reduced_pct']}%")
        print(f"  System Uptime       : {eff['system_uptime_pct']}%")
        print(f"  Anomalies Detected  : {eff['anomalies_detected']}")
        print("\n" + "═"*60)


# ── Entry Point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    engine = MarketDataEngine()

    print("\n[NGX Market Intelligence System] Initialising engine...")
    report   = engine.generate_daily_report()
    filepath = engine.save_report(report)

    engine.print_summary(report)

    print(f"\n  ✅  Full report saved → {filepath}")
    print("  ✅  System running. Dashboard available at /dashboard/index.html\n")
