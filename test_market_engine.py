"""
Unit Tests — NGX Market Intelligence System
============================================
Tests for analytics engine, automation, and data pipeline.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import json
import unittest
from datetime import datetime

from src.analytics.market_engine import MarketDataEngine
from src.analytics.data_pipeline import DataPipeline
from src.automation.process_automator import (
    SurveillanceEngine, ComplianceAutomator, ReportAutomator
)


class TestMarketEngine(unittest.TestCase):

    def setUp(self):
        self.engine = MarketDataEngine()

    def test_simulate_today_trades_returns_correct_count(self):
        trades = self.engine.simulate_today_trades()
        self.assertEqual(len(trades), len(self.engine.companies))

    def test_trade_has_required_fields(self):
        trades = self.engine.simulate_today_trades()
        required = {"symbol", "name", "sector", "open", "close", "change_pct", "volume"}
        for trade in trades:
            self.assertTrue(required.issubset(trade.keys()),
                            f"Missing fields in trade: {required - trade.keys()}")

    def test_sector_analysis_returns_all_sectors(self):
        trades  = self.engine.simulate_today_trades()
        sectors = self.engine.sector_analysis(trades)
        self.assertGreater(len(sectors), 0)
        for s in sectors:
            self.assertIn("avg_change_pct", s)
            self.assertIn("total_value_bn", s)

    def test_market_breadth_counts_add_up(self):
        trades  = self.engine.simulate_today_trades()
        breadth = self.engine.market_breadth(trades)
        total   = breadth["advances"] + breadth["declines"] + breadth["unchanged"]
        self.assertEqual(total, len(trades))

    def test_asi_value_is_positive(self):
        trades = self.engine.simulate_today_trades()
        asi    = self.engine.compute_asi(trades)
        self.assertGreater(asi["asi_value"], 0)

    def test_generate_daily_report_structure(self):
        report = self.engine.generate_daily_report()
        self.assertIn("metadata",         report)
        self.assertIn("market_summary",   report)
        self.assertIn("sector_analysis",  report)
        self.assertIn("top_gainers",      report)
        self.assertIn("top_losers",       report)
        self.assertIn("process_efficiency", report)

    def test_efficiency_metrics_keys(self):
        eff = self.engine.efficiency_metrics()
        self.assertIn("settlement_time_sec",      eff)
        self.assertIn("reports_automated_day",    eff)
        self.assertIn("system_uptime_pct",        eff)
        self.assertIn("manual_tasks_reduced_pct", eff)

    def test_price_is_always_positive(self):
        trades = self.engine.simulate_today_trades()
        for t in trades:
            self.assertGreater(t["close"], 0,
                               f"{t['symbol']} has non-positive price")


class TestSurveillanceEngine(unittest.TestCase):

    def setUp(self):
        self.surv   = SurveillanceEngine()
        self.engine = MarketDataEngine()

    def test_circuit_breaker_triggers_on_10pct_move(self):
        trades = [{"symbol": "TESTCO", "change_pct": 10.5, "volume": 1_000_000}]
        alerts = self.surv.scan_trades(trades)
        types  = [a["type"] for a in alerts]
        self.assertIn("CIRCUIT_BREAKER_UPPER", types)

    def test_no_alerts_on_normal_trades(self):
        trades = [{"symbol": "NORMCO", "change_pct": 1.2, "volume": 500_000}]
        alerts = self.surv.scan_trades(trades)
        cb_alerts = [a for a in alerts if "CIRCUIT_BREAKER" in a["type"]]
        self.assertEqual(len(cb_alerts), 0)

    def test_alert_has_required_fields(self):
        trades = [{"symbol": "BOOM", "change_pct": 11.0, "volume": 2_000_000}]
        alerts = self.surv.scan_trades(trades)
        for alert in alerts:
            self.assertIn("type",      alert)
            self.assertIn("severity",  alert)
            self.assertIn("symbol",    alert)
            self.assertIn("message",   alert)
            self.assertIn("timestamp", alert)

    def test_generate_alert_report_returns_string(self):
        report = self.surv.generate_alert_report()
        self.assertIsInstance(report, str)


class TestDataPipeline(unittest.TestCase):

    def setUp(self):
        self.pipeline = DataPipeline(data_dir="/tmp/ngx_test_data",
                                      output_dir="/tmp/ngx_test_output")

    def test_transform_cleans_records(self):
        raw = [
            {"symbol": "TESTCO", "name": "Test Co", "sector": "Banking",
             "open": "50.0", "close": "52.5", "volume": "1000000"}
        ]
        cleaned = self.pipeline.transform_trade_records(raw)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned[0]["symbol"], "TESTCO")
        self.assertAlmostEqual(cleaned[0]["change_pct"], 5.0)
        self.assertTrue(cleaned[0]["is_gainer"])

    def test_transform_skips_malformed_records(self):
        raw = [
            {"symbol": "GOOD", "open": "10.0", "close": "11.0", "volume": "100"},
            {"symbol": "BAD",  "open": "abc",  "close": "xyz",  "volume": "??"},
        ]
        cleaned = self.pipeline.transform_trade_records(raw)
        self.assertEqual(len(cleaned), 1)

    def test_aggregate_by_sector_groups_correctly(self):
        trades = [
            {"sector": "Banking",    "trade_value": 1e9, "change_pct": 2.0, "volume": 10_000},
            {"sector": "Banking",    "trade_value": 2e9, "change_pct": 4.0, "volume": 20_000},
            {"sector": "Oil & Gas",  "trade_value": 5e8, "change_pct": -1.0,"volume": 5_000},
        ]
        sectors = self.pipeline.aggregate_by_sector(trades)
        names   = [s["sector"] for s in sectors]
        self.assertIn("Banking",   names)
        self.assertIn("Oil & Gas", names)
        banking = next(s for s in sectors if s["sector"] == "Banking")
        self.assertEqual(banking["company_count"], 2)


class TestComplianceAutomator(unittest.TestCase):

    def setUp(self):
        self.comp = ComplianceAutomator()
        self.companies = [
            {"symbol": "CO1", "name": "Company One"},
            {"symbol": "CO2", "name": "Company Two"},
        ]

    def test_check_filing_deadlines_returns_list(self):
        result = self.comp.check_filing_deadlines(self.companies)
        self.assertIsInstance(result, list)

    def test_compliance_summary_returns_string(self):
        summary = self.comp.generate_compliance_summary(self.companies)
        self.assertIsInstance(summary, str)
        self.assertIn("NGX REGCO", summary)


if __name__ == "__main__":
    print("\n[NGX Market Intelligence] Running test suite...\n")
    loader = unittest.TestLoader()
    suite  = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestMarketEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestSurveillanceEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestDataPipeline))
    suite.addTests(loader.loadTestsFromTestCase(TestComplianceAutomator))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
