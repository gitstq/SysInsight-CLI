#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SysInsight-CLI AI Intelligence Analysis Engine
Smart anomaly detection and health scoring without external AI APIs.
"""

import math
import time
from datetime import datetime


class SystemAnalyzer:
    """AI-powered system health analyzer using statistical models."""

    def __init__(self):
        self.baseline = {}
        self.anomaly_history = []
        self.max_history = 100

    def _mean(self, values):
        if not values:
            return 0
        return sum(values) / len(values)

    def _std(self, values):
        if len(values) < 2:
            return 0
        mean = self._mean(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return math.sqrt(variance)

    def _zscore(self, value, mean, std):
        if std == 0:
            return 0
        return (value - mean) / std

    def analyze_cpu(self, cpu_info, history):
        """Analyze CPU health and detect anomalies."""
        insights = []
        score = 100
        level = "normal"

        percent = cpu_info.get("percent", 0)
        load_avg = cpu_info.get("load_avg", [0, 0, 0])
        cores = cpu_info.get("cores", 1)

        # Current usage assessment
        if percent >= 95:
            insights.append({
                "type": "critical",
                "icon": "🔴",
                "message": f"CPU usage critically high: {percent}%"
            })
            score -= 40
            level = "critical"
        elif percent >= 80:
            insights.append({
                "type": "warning",
                "icon": "🟡",
                "message": f"CPU usage high: {percent}%"
            })
            score -= 20
            level = "warning"
        elif percent >= 50:
            insights.append({
                "type": "info",
                "icon": "🟢",
                "message": f"CPU usage moderate: {percent}%"
            })
            score -= 5

        # Load average analysis
        if cores > 0 and load_avg[0] > cores * 2:
            insights.append({
                "type": "warning",
                "icon": "⚠️",
                "message": f"Load average ({load_avg[0]}) exceeds 2x CPU cores ({cores})"
            })
            score -= 15
            level = "warning" if level == "normal" else level

        # Historical trend analysis
        if history and len(history) >= 10:
            recent = [h["value"] for h in history[-10:]]
            hist_mean = self._mean(recent)
            hist_std = self._std(recent)
            z = self._zscore(percent, hist_mean, hist_std)

            if z > 2.5:
                insights.append({
                    "type": "anomaly",
                    "icon": "📈",
                    "message": f"CPU spike detected: {percent}% (σ={z:.1f} above average)"
                })
                score -= 10
            elif z < -2:
                insights.append({
                    "type": "info",
                    "icon": "📉",
                    "message": f"CPU unusually low: {percent}% (σ={abs(z):.1f} below average)"
                })

            # Trend direction
            if len(recent) >= 5:
                first_half = self._mean(recent[:len(recent)//2])
                second_half = self._mean(recent[len(recent)//2:])
                if second_half > first_half * 1.3:
                    insights.append({
                        "type": "warning",
                        "icon": "📊",
                        "message": "CPU usage trending upward"
                    })

        if not insights:
            insights.append({
                "type": "healthy",
                "icon": "✅",
                "message": f"CPU healthy: {percent}% usage"
            })

        return {"score": max(0, score), "level": level, "insights": insights}

    def analyze_memory(self, mem_info, history):
        """Analyze memory health."""
        insights = []
        score = 100
        level = "normal"

        percent = mem_info.get("percent", 0)
        total = mem_info.get("total", 0)
        swap_used = mem_info.get("swap_used", 0)
        swap_total = mem_info.get("swap_total", 0)

        # Memory usage assessment
        if percent >= 95:
            insights.append({
                "type": "critical",
                "icon": "🔴",
                "message": f"Memory critically high: {percent}% ({self._format_bytes(total * percent / 100)} used)"
            })
            score -= 40
            level = "critical"
        elif percent >= 85:
            insights.append({
                "type": "warning",
                "icon": "🟡",
                "message": f"Memory usage high: {percent}%"
            })
            score -= 20
            level = "warning"
        elif percent >= 70:
            insights.append({
                "type": "info",
                "icon": "🟢",
                "message": f"Memory usage moderate: {percent}%"
            })
            score -= 5

        # Swap analysis
        if swap_total > 0:
            swap_percent = (swap_used / swap_total) * 100
            if swap_percent > 50:
                insights.append({
                    "type": "warning",
                    "icon": "💾",
                    "message": f"Heavy swap usage: {swap_percent:.1f}% ({self._format_bytes(swap_used)})"
                })
                score -= 15
                level = "warning" if level == "normal" else level

        # Historical analysis
        if history and len(history) >= 10:
            recent = [h["value"] for h in history[-10:]]
            hist_mean = self._mean(recent)
            z = self._zscore(percent, hist_mean, self._std(recent))

            if z > 2:
                insights.append({
                    "type": "anomaly",
                    "icon": "📈",
                    "message": f"Memory spike: {percent}% (σ={z:.1f} above average)"
                })
                score -= 10

        if not insights:
            insights.append({
                "type": "healthy",
                "icon": "✅",
                "message": f"Memory healthy: {percent}% used ({self._format_bytes(total - mem_info.get('free', 0))} / {self._format_bytes(total)})"
            })

        return {"score": max(0, score), "level": level, "insights": insights}

    def analyze_disk(self, disk_info, history):
        """Analyze disk health."""
        insights = []
        score = 100
        level = "normal"

        percent = disk_info.get("percent", 0)
        partitions = disk_info.get("partitions", [])

        # Overall disk usage
        if percent >= 95:
            insights.append({
                "type": "critical",
                "icon": "🔴",
                "message": f"Disk critically full: {percent}%"
            })
            score -= 40
            level = "critical"
        elif percent >= 85:
            insights.append({
                "type": "warning",
                "icon": "🟡",
                "message": f"Disk usage high: {percent}%"
            })
            score -= 20
            level = "warning"
        elif percent >= 70:
            insights.append({
                "type": "info",
                "icon": "🟢",
                "message": f"Disk usage moderate: {percent}%"
            })
            score -= 5

        # Per-partition analysis
        for part in partitions:
            if part.get("percent", 0) >= 95:
                insights.append({
                    "type": "critical",
                    "icon": "💿",
                    "message": f"Partition {part['mount']} critically full: {part['percent']}%"
                })
                score -= 10

        if not insights:
            free = disk_info.get("free", 0)
            total = disk_info.get("total", 0)
            insights.append({
                "type": "healthy",
                "icon": "✅",
                "message": f"Disk healthy: {self._format_bytes(free)} free of {self._format_bytes(total)}"
            })

        return {"score": max(0, score), "level": level, "insights": insights}

    def analyze_network(self, net_info, history):
        """Analyze network health."""
        insights = []
        score = 100

        rx_speed = net_info.get("rx_speed", 0)
        tx_speed = net_info.get("tx_speed", 0)
        interfaces = net_info.get("interfaces", [])

        if not interfaces:
            insights.append({
                "type": "warning",
                "icon": "🌐",
                "message": "No active network interfaces detected"
            })
            score -= 10
        else:
            insights.append({
                "type": "healthy",
                "icon": "🌐",
                "message": f"Network active: {len(interfaces)} interface(s), RX: {self._format_bytes(rx_speed)}/s, TX: {self._format_bytes(tx_speed)}/s"
            })

        return {"score": score, "level": "normal", "insights": insights}

    def calculate_health_score(self, metrics, history):
        """Calculate overall system health score."""
        cpu_analysis = self.analyze_cpu(metrics.get("cpu", {}), history.get("cpu", []))
        mem_analysis = self.analyze_memory(metrics.get("memory", {}), history.get("memory", []))
        disk_analysis = self.analyze_disk(metrics.get("disk", {}), history.get("disk", []))
        net_analysis = self.analyze_network(metrics.get("network", {}), history.get("network", []))

        # Weighted average
        weights = {"cpu": 0.30, "memory": 0.30, "disk": 0.25, "network": 0.15}
        overall = (
            cpu_analysis["score"] * weights["cpu"] +
            mem_analysis["score"] * weights["memory"] +
            disk_analysis["score"] * weights["disk"] +
            net_analysis["score"] * weights["network"]
        )

        # Determine overall level
        levels = [cpu_analysis["level"], mem_analysis["level"], disk_analysis["level"]]
        if "critical" in levels:
            overall_level = "critical"
        elif "warning" in levels:
            overall_level = "warning"
        else:
            overall_level = "normal"

        return {
            "overall_score": round(overall, 1),
            "overall_level": overall_level,
            "components": {
                "cpu": cpu_analysis,
                "memory": mem_analysis,
                "disk": disk_analysis,
                "network": net_analysis
            },
            "recommendations": self._generate_recommendations(
                cpu_analysis, mem_analysis, disk_analysis
            )
        }

    def _generate_recommendations(self, cpu, mem, disk):
        """Generate actionable recommendations."""
        recs = []

        for comp_name, comp in [("CPU", cpu), ("Memory", mem), ("Disk", disk)]:
            for insight in comp["insights"]:
                if insight["type"] in ["critical", "warning"]:
                    recs.append({
                        "priority": insight["type"],
                        "component": comp_name,
                        "action": self._suggest_action(comp_name, insight["message"])
                    })

        return recs

    def _suggest_action(self, component, message):
        """Suggest remediation actions."""
        suggestions = {
            "CPU": [
                "Identify and terminate high-CPU processes",
                "Consider upgrading CPU or scaling horizontally",
                "Check for runaway processes or infinite loops"
            ],
            "Memory": [
                "Close unnecessary applications",
                "Check for memory leaks in running processes",
                "Consider adding more RAM or enabling swap",
                "Restart memory-intensive services"
            ],
            "Disk": [
                "Clean up temporary files and caches",
                "Remove old logs and unused packages",
                "Consider expanding storage or archiving data",
                "Run disk cleanup utilities"
            ]
        }
        return suggestions.get(component, ["Monitor and investigate"])[0]

    def _format_bytes(self, size):
        """Format bytes to human-readable string."""
        if size < 0:
            return "0 B"
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"

    def generate_report(self, metrics, health, history):
        """Generate a comprehensive system report."""
        return {
            "generated_at": datetime.now().isoformat(),
            "system": metrics.get("system", {}),
            "health": health,
            "current_metrics": {
                "cpu_percent": metrics.get("cpu", {}).get("percent", 0),
                "memory_percent": metrics.get("memory", {}).get("percent", 0),
                "disk_percent": metrics.get("disk", {}).get("percent", 0),
                "network_rx_speed": metrics.get("network", {}).get("rx_speed", 0),
                "network_tx_speed": metrics.get("network", {}).get("tx_speed", 0)
            },
            "top_processes": metrics.get("processes", [])[:5]
        }
