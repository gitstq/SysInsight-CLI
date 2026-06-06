#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SysInsight-CLI Terminal User Interface
Cross-platform TUI dashboard with zero external dependencies.
"""

import os
import sys
import time
import shutil
import threading


class TerminalUI:
    """Lightweight terminal UI renderer."""

    def __init__(self):
        self.width = 80
        self.height = 24
        self._running = False
        self._update_event = threading.Event()
        self._data = {}
        self._lock = threading.Lock()

    def _get_terminal_size(self):
        try:
            size = shutil.get_terminal_size()
            return size.columns, size.lines
        except Exception:
            return 80, 24

    def _clear(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def _color(self, text, color):
        colors = {
            "red": "\033[91m", "green": "\033[92m", "yellow": "\033[93m",
            "blue": "\033[94m", "magenta": "\033[95m", "cyan": "\033[96m",
            "white": "\033[97m", "bold": "\033[1m", "dim": "\033[2m",
            "reset": "\033[0m"
        }
        return f"{colors.get(color, '')}{text}{colors['reset']}"

    def _bar(self, percent, width=20):
        filled = int(width * percent / 100)
        bar = "█" * filled + "░" * (width - filled)
        if percent >= 90:
            return self._color(bar, "red")
        elif percent >= 70:
            return self._color(bar, "yellow")
        return self._color(bar, "green")

    def _sparkline(self, values, width=30):
        if not values:
            return " " * width
        max_val = max(values) if max(values) > 0 else 1
        blocks = " ▁▂▃▄▅▆▇█"
        result = []
        step = max(1, len(values) // width)
        for i in range(0, min(len(values), width * step), step):
            chunk = values[i:i+step]
            avg = sum(chunk) / len(chunk)
            idx = int((avg / max_val) * (len(blocks) - 1))
            result.append(blocks[min(idx, len(blocks) - 1)])
        return "".join(result).ljust(width)

    def _format_bytes(self, size):
        if size < 0:
            return "0 B"
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"

    def update_data(self, data):
        with self._lock:
            self._data = data

    def render_header(self, system_info):
        hostname = system_info.get("hostname", "Unknown")
        system = system_info.get("system", "Unknown")
        release = system_info.get("release", "")
        machine = system_info.get("machine", "")
        uptime = system_info.get("uptime", 0)

        hours = int(uptime // 3600)
        minutes = int((uptime % 3600) // 60)

        header = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  🖥️  SysInsight-CLI  │  {hostname:<20}  │  {system} {release} {machine:<8}  │  ⏱️ {hours}h {minutes}m  ║
╚══════════════════════════════════════════════════════════════════════════════╝"""
        return header

    def render_health_card(self, health):
        score = health.get("overall_score", 0)
        level = health.get("overall_level", "normal")

        if level == "critical":
            color = "red"
            emoji = "🔴"
        elif level == "warning":
            color = "yellow"
            emoji = "🟡"
        else:
            color = "green"
            emoji = "🟢"

        bar = self._bar(score, 25)
        card = f"""
┌─ 🏥 System Health ──────────────────────────────────────────────────────────┐
│                                                                              │
│   {emoji} Overall Score: {self._color(f'{score:.0f}/100', color):<15}  {bar}                    │
│                                                                              │"""

        components = health.get("components", {})
        for name, comp in components.items():
            comp_score = comp.get("score", 0)
            comp_level = comp.get("level", "normal")
            comp_color = "red" if comp_level == "critical" else ("yellow" if comp_level == "warning" else "green")
            comp_bar = self._bar(comp_score, 15)
            card += f"\n│   {name.upper():<8}  {self._color(f'{comp_score:.0f}', comp_color):>4}/100  {comp_bar}                          │"

        card += "\n└──────────────────────────────────────────────────────────────────────────────┘"
        return card

    def render_metrics(self, metrics, history):
        cpu = metrics.get("cpu", {})
        mem = metrics.get("memory", {})
        disk = metrics.get("disk", {})
        net = metrics.get("network", {})

        cpu_hist = [h["value"] for h in history.get("cpu", [])]
        mem_hist = [h["value"] for h in history.get("memory", [])]

        section = f"""
┌─ 📊 Real-time Metrics ───────────────────────────────────────────────────────┐
│                                                                              │
│  🔄 CPU    {cpu.get('percent', 0):>5.1f}%  {self._bar(cpu.get('percent', 0), 20)}  Cores: {cpu.get('cores', 0):>2}  {self._sparkline(cpu_hist[-30:], 20)}  │
│  🧠 Memory {mem.get('percent', 0):>5.1f}%  {self._bar(mem.get('percent', 0), 20)}  {self._format_bytes(mem.get('used', 0)):>10}/{self._format_bytes(mem.get('total', 0)):<10}  │
│  💿 Disk   {disk.get('percent', 0):>5.1f}%  {self._bar(disk.get('percent', 0), 20)}  {self._format_bytes(disk.get('free', 0)):>10} free               │
│  🌐 Net    RX: {self._format_bytes(net.get('rx_speed', 0)):>8}/s  TX: {self._format_bytes(net.get('tx_speed', 0)):>8}/s                        │
└──────────────────────────────────────────────────────────────────────────────┘"""
        return section

    def render_processes(self, processes):
        section = """
┌─ 🔥 Top Processes ───────────────────────────────────────────────────────────┐
│  PID      Name                 CPU%    Memory      Command                   │
├──────────────────────────────────────────────────────────────────────────────┤"""

        for proc in processes[:8]:
            pid = str(proc.get("pid", "N/A"))[:8]
            name = proc.get("name", "Unknown")[:18]
            cpu = proc.get("cpu_percent", 0) if "cpu_percent" in proc else 0
            mem = self._format_bytes(proc.get("mem_rss", 0))
            cmd = proc.get("cmdline", "")[:25]
            section += f"\n│  {pid:<8} {name:<18} {cpu:>5.1f}%  {mem:>10}  {cmd:<25}  │"

        section += "\n└──────────────────────────────────────────────────────────────────────────────┘"
        return section

    def render_insights(self, health):
        section = """
┌─ 💡 AI Insights ─────────────────────────────────────────────────────────────┐"""

        components = health.get("components", {})
        has_insights = False
        for name, comp in components.items():
            for insight in comp.get("insights", [])[:2]:
                has_insights = True
                icon = insight.get("icon", "•")
                msg = insight.get("message", "")[:55]
                section += f"\n│  {icon} [{name.upper():<6}] {msg:<55}  │"

        recommendations = health.get("recommendations", [])
        if recommendations:
            section += "\n├──────────────────────────────────────────────────────────────────────────────┤"
            section += "\n│  📋 Recommendations:                                                         │"
            for rec in recommendations[:3]:
                prio = "🔴" if rec.get("priority") == "critical" else "🟡"
                action = rec.get("action", "")[:50]
                section += f"\n│     {prio} {action:<50}  │"

        if not has_insights and not recommendations:
            section += "\n│  ✅ All systems operating normally                                           │"

        section += "\n└──────────────────────────────────────────────────────────────────────────────┘"
        return section

    def render_footer(self):
        return """
╭──────────────────────────────────────────────────────────────────────────────╮
│  Press Ctrl+C to exit  │  SysInsight-CLI v1.0.0  │  🦞 Powered by AI Analytics  │
╰──────────────────────────────────────────────────────────────────────────────╯"""

    def render(self):
        with self._lock:
            data = self._data.copy()

        self.width, self.height = self._get_terminal_size()
        self._clear()

        metrics = data.get("metrics", {})
        health = data.get("health", {})
        history = data.get("history", {})
        system_info = metrics.get("system", {})
        system_info["uptime"] = data.get("uptime", 0)

        output = []
        output.append(self.render_header(system_info))
        output.append(self.render_health_card(health))
        output.append(self.render_metrics(metrics, history))
        output.append(self.render_processes(metrics.get("processes", [])))
        output.append(self.render_insights(health))
        output.append(self.render_footer())

        print("\n".join(output))

    def start(self, refresh_callback, interval=2.0):
        """Start the TUI loop."""
        self._running = True
        try:
            while self._running:
                refresh_callback()
                self.render()
                time.sleep(interval)
        except KeyboardInterrupt:
            self._running = False
            self._clear()
            print("\n👋 SysInsight-CLI stopped. Goodbye!")

    def stop(self):
        self._running = False
