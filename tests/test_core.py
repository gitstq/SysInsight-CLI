#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SysInsight-CLI Core Module Tests
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sysinsight.core import SystemCollector
from sysinsight.analyzer import SystemAnalyzer


class TestSystemCollector(unittest.TestCase):
    """Test cases for SystemCollector."""

    def setUp(self):
        self.collector = SystemCollector(history_size=10)

    def test_get_system_info(self):
        """Test system info collection."""
        info = self.collector.get_system_info()
        self.assertIn("hostname", info)
        self.assertIn("system", info)
        self.assertIn("machine", info)
        self.assertIsNotNone(info["hostname"])

    def test_get_cpu_info(self):
        """Test CPU metrics collection."""
        cpu = self.collector.get_cpu_info()
        self.assertIn("percent", cpu)
        self.assertIn("cores", cpu)
        self.assertIn("load_avg", cpu)
        self.assertIsInstance(cpu["percent"], (int, float))
        self.assertGreaterEqual(cpu["cores"], 1)

    def test_get_memory_info(self):
        """Test memory metrics collection."""
        mem = self.collector.get_memory_info()
        self.assertIn("total", mem)
        self.assertIn("used", mem)
        self.assertIn("percent", mem)
        self.assertGreaterEqual(mem["total"], 0)
        self.assertGreaterEqual(mem["used"], 0)

    def test_get_disk_info(self):
        """Test disk metrics collection."""
        disk = self.collector.get_disk_info()
        self.assertIn("partitions", disk)
        self.assertIn("percent", disk)
        self.assertIsInstance(disk["partitions"], list)

    def test_get_network_info(self):
        """Test network metrics collection."""
        net = self.collector.get_network_info()
        self.assertIn("interfaces", net)
        self.assertIn("rx_speed", net)
        self.assertIn("tx_speed", net)
        self.assertIsInstance(net["interfaces"], list)

    def test_get_process_info(self):
        """Test process collection."""
        procs = self.collector.get_process_info(top_n=5)
        self.assertIsInstance(procs, list)
        self.assertLessEqual(len(procs), 5)
        if procs:
            self.assertIn("pid", procs[0])
            self.assertIn("name", procs[0])

    def test_get_all_metrics(self):
        """Test comprehensive metrics collection."""
        metrics = self.collector.get_all_metrics()
        self.assertIn("timestamp", metrics)
        self.assertIn("system", metrics)
        self.assertIn("cpu", metrics)
        self.assertIn("memory", metrics)
        self.assertIn("disk", metrics)
        self.assertIn("network", metrics)
        self.assertIn("processes", metrics)

    def test_history(self):
        """Test history tracking."""
        for _ in range(5):
            self.collector.get_cpu_info()
            self.collector.get_memory_info()

        history = self.collector.get_history()
        self.assertIn("cpu", history)
        self.assertIn("memory", history)
        self.assertGreaterEqual(len(history["cpu"]), 1)


class TestSystemAnalyzer(unittest.TestCase):
    """Test cases for SystemAnalyzer."""

    def setUp(self):
        self.analyzer = SystemAnalyzer()

    def test_analyze_cpu_normal(self):
        """Test CPU analysis with normal values."""
        cpu_info = {"percent": 30, "cores": 4, "load_avg": [1.0, 0.8, 0.5]}
        history = {"cpu": [{"time": i, "value": 25 + i} for i in range(15)]}
        result = self.analyzer.analyze_cpu(cpu_info, history)
        self.assertIn("score", result)
        self.assertIn("level", result)
        self.assertIn("insights", result)
        self.assertGreaterEqual(result["score"], 80)

    def test_analyze_cpu_critical(self):
        """Test CPU analysis with critical values."""
        cpu_info = {"percent": 98, "cores": 2, "load_avg": [10.0, 8.0, 6.0]}
        history = {"cpu": []}
        result = self.analyzer.analyze_cpu(cpu_info, history)
        self.assertEqual(result["level"], "critical")
        self.assertLess(result["score"], 60)

    def test_analyze_memory_warning(self):
        """Test memory analysis with warning values."""
        mem_info = {"percent": 88, "total": 16*1024*1024*1024, "free": 2*1024*1024*1024,
                    "swap_total": 4*1024*1024*1024, "swap_used": 3*1024*1024*1024}
        history = {"memory": []}
        result = self.analyzer.analyze_memory(mem_info, history)
        self.assertEqual(result["level"], "warning")

    def test_health_score_calculation(self):
        """Test overall health score calculation."""
        metrics = {
            "cpu": {"percent": 40, "cores": 4, "load_avg": [1.0, 0.8, 0.5]},
            "memory": {"percent": 50, "total": 16*1024*1024*1024, "free": 8*1024*1024*1024,
                       "swap_total": 0, "swap_used": 0},
            "disk": {"percent": 30, "partitions": [], "total": 100*1024*1024*1024,
                     "used": 30*1024*1024*1024, "free": 70*1024*1024*1024},
            "network": {"interfaces": [{"name": "eth0", "rx": 1000, "tx": 500}],
                        "rx_speed": 100, "tx_speed": 50}
        }
        history = {"cpu": [], "memory": [], "disk": [], "network": []}
        health = self.analyzer.calculate_health_score(metrics, history)
        self.assertIn("overall_score", health)
        self.assertIn("overall_level", health)
        self.assertIn("components", health)
        self.assertGreaterEqual(health["overall_score"], 0)
        self.assertLessEqual(health["overall_score"], 100)

    def test_report_generation(self):
        """Test report generation."""
        metrics = {
            "system": {"hostname": "test", "system": "Linux"},
            "cpu": {"percent": 30, "cores": 4, "load_avg": [1.0, 0.8, 0.5]},
            "memory": {"percent": 50, "total": 16*1024*1024*1024, "free": 8*1024*1024*1024,
                       "swap_total": 0, "swap_used": 0},
            "disk": {"percent": 30, "partitions": [], "total": 100*1024*1024*1024,
                     "used": 30*1024*1024*1024, "free": 70*1024*1024*1024},
            "network": {"interfaces": [], "rx_speed": 0, "tx_speed": 0},
            "processes": [{"pid": 1, "name": "test", "cmdline": "test"}]
        }
        history = {"cpu": [], "memory": [], "disk": [], "network": []}
        health = self.analyzer.calculate_health_score(metrics, history)
        report = self.analyzer.generate_report(metrics, health, history)
        self.assertIn("generated_at", report)
        self.assertIn("health", report)
        self.assertIn("current_metrics", report)


if __name__ == "__main__":
    unittest.main()
