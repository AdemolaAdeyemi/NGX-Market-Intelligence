"""
NGX Market Intelligence System — Main Entry Point
===================================================
Runs the complete analytics, automation, and pipeline suite.

Usage:
    python main.py              # full run
    python main.py --analytics  # analytics only
    python main.py --automate   # automation only
    python main.py --pipeline   # ETL pipeline only
"""

import sys
from datetime import datetime

from src.analytics.market_engine   import MarketDataEngine
from src.analytics.data_pipeline   import DataPipeline
from src.automation.process_automator import (
    ReportAutomator, SurveillanceEngine, ComplianceAutomator
)


def banner():
    print("""
╔══════════════════════════════════════════════════════════╗
║        NGX MARKET INTELLIGENCE SYSTEM  v1.0              ║
║        Nigerian Exchange Group — Automated Analytics     ║
║        Portfolio Project · Computer Science Graduate     ║
╚══════════════════════════════════════════════════════════╝
""")


def run_analytics(engine: MarketDataEngine):
    print("━"*52)
    print("  [1/3] MARKET ANALYTICS ENGINE")
    print("━"*52)
    report   = engine.generate_daily_report()
    filepath = engine.save_report(report)
    engine.print_summary(report)
    print(f"\n  Report saved → {filepath}")
    return report


def run_automation(trades: list, companies: list):
    print("\n" + "━"*52)
    print("  [2/3] PROCESS AUTOMATION ENGINE")
    print("━"*52)

    # Report batch
    automator = ReportAutomator()
    automator.run_report_batch()

    # Surveillance
    print("\n  [Surveillance] Scanning all trades for anomalies...")
    surv   = SurveillanceEngine()
    alerts = surv.scan_trades(trades)
    print(surv.generate_alert_report())

    # Compliance
    print("\n  [Compliance] Checking RegCo filing deadlines...")
    comp = ComplianceAutomator()
    print(comp.generate_compliance_summary(companies))


def run_pipeline(trades: list):
    print("\n" + "━"*52)
    print("  [3/3] ETL DATA PIPELINE")
    print("━"*52)
    pipeline = DataPipeline()
    result   = pipeline.run_daily_pipeline(trades)
    print(f"\n  Pipeline ID : {result['pipeline_id']}")
    print(f"  Records In  : {result['records_in']}")
    print(f"  Records Out : {result['records_out']}")
    print(f"  Outputs     : {len(result['outputs'])} files written")


def main():
    banner()
    print(f"  Run started: {datetime.now().strftime('%A, %d %B %Y %H:%M:%S')}\n")

    engine    = MarketDataEngine()
    companies = engine.companies

    args = sys.argv[1:]

    if "--analytics" in args:
        run_analytics(engine)
    elif "--automate" in args:
        trades = engine.simulate_today_trades()
        run_automation(trades, companies)
    elif "--pipeline" in args:
        trades = engine.simulate_today_trades()
        run_pipeline(trades)
    else:
        # Full run
        report = run_analytics(engine)
        trades = report["top_gainers"] + report["top_losers"] + report["most_active"]
        run_automation(trades, companies)
        run_pipeline(engine.simulate_today_trades())

    print("\n" + "━"*52)
    print("  ✅  NGX Market Intelligence System — Run Complete")
    print(f"  ✅  Finished: {datetime.now().strftime('%H:%M:%S')}")
    print("━"*52 + "\n")


if __name__ == "__main__":
    main()
