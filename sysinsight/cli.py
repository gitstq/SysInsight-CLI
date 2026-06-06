#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SysInsight-CLI Command Line Interface
Main entry point and command handlers.
"""

import argparse
import json
import sys
import time
import os

from .core import SystemCollector
from .analyzer import SystemAnalyzer
from .tui import TerminalUI


def create_parser():
    parser = argparse.ArgumentParser(
        prog="sysinsight",
        description="🖥️ SysInsight-CLI - Lightweight Cross-Platform System Intelligence Monitoring Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  sysinsight                    Launch interactive TUI dashboard
  sysinsight --snapshot         Take a one-time system snapshot
  sysinsight --report           Generate a comprehensive health report
  sysinsight --json             Export metrics as JSON
  sysinsight --watch -n 5       Watch mode, refresh every 5 seconds
  sysinsight --export report.md Export report to Markdown file
        """
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )

    parser.add_argument(
        "--snapshot",
        action="store_true",
        help="Take a one-time system snapshot and exit"
    )

    parser.add_argument(
        "--report",
        action="store_true",
        help="Generate a comprehensive system health report"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Output metrics in JSON format"
    )

    parser.add_argument(
        "--watch",
        action="store_true",
        help="Watch mode: continuously display metrics"
    )

    parser.add_argument(
        "-n", "--interval",
        type=int,
        default=2,
        help="Refresh interval in seconds (default: 2)"
    )

    parser.add_argument(
        "--export",
        metavar="FILE",
        help="Export report to file (supports .md, .json, .html)"
    )

    parser.add_argument(
        "--no-tui",
        action="store_true",
        help="Disable TUI and use plain text output"
    )

    return parser


def format_snapshot(metrics):
    """Format a system snapshot for display."""
    sys_info = metrics.get("system", {})
    cpu = metrics.get("cpu", {})
    mem = metrics.get("memory", {})
    disk = metrics.get("disk", {})
    net = metrics.get("network", {})
    procs = metrics.get("processes", [])

    lines = []
    lines.append("=" * 70)
    lines.append("  🖥️  SYSTEM SNAPSHOT")
    lines.append("=" * 70)
    lines.append(f"  Hostname:    {sys_info.get('hostname', 'N/A')}")
    lines.append(f"  OS:          {sys_info.get('system', 'N/A')} {sys_info.get('release', '')}")
    lines.append(f"  Machine:     {sys_info.get('machine', 'N/A')}")
    lines.append(f"  Processor:   {sys_info.get('processor', 'N/A')}")
    lines.append(f"  Python:      {sys_info.get('python_version', 'N/A')}")
    lines.append("-" * 70)
    lines.append(f"  🔄 CPU:       {cpu.get('percent', 0):.1f}% (Cores: {cpu.get('cores', 0)})")
    lines.append(f"  🧠 Memory:    {mem.get('percent', 0):.1f}% ({_format_bytes(mem.get('used', 0))} / {_format_bytes(mem.get('total', 0))})")
    lines.append(f"  💿 Disk:      {disk.get('percent', 0):.1f}% ({_format_bytes(disk.get('free', 0))} free)")
    lines.append(f"  🌐 Network:   RX: {_format_bytes(net.get('rx_speed', 0))}/s, TX: {_format_bytes(net.get('tx_speed', 0))}/s")
    lines.append("-" * 70)
    lines.append("  🔥 Top Processes:")
    for i, proc in enumerate(procs[:5], 1):
        name = proc.get("name", "Unknown")
        pid = proc.get("pid", "N/A")
        lines.append(f"    {i}. {name:<20} (PID: {pid})")
    lines.append("=" * 70)

    return "\n".join(lines)


def format_report(report_data):
    """Format a comprehensive health report."""
    health = report_data.get("health", {})
    metrics = report_data.get("current_metrics", {})
    system = report_data.get("system", {})
    procs = report_data.get("top_processes", [])
    recs = health.get("recommendations", [])

    lines = []
    lines.append("# 🖥️ SysInsight-CLI System Health Report")
    lines.append("")
    lines.append(f"**Generated:** {report_data.get('generated_at', 'N/A')}")
    lines.append("")
    lines.append("## 📋 System Information")
    lines.append("")
    lines.append(f"- **Hostname:** {system.get('hostname', 'N/A')}")
    lines.append(f"- **OS:** {system.get('system', 'N/A')} {system.get('release', '')}")
    lines.append(f"- **Architecture:** {system.get('machine', 'N/A')}")
    lines.append(f"- **Processor:** {system.get('processor', 'N/A')}")
    lines.append("")
    lines.append("## 🏥 Health Score")
    lines.append("")
    score = health.get("overall_score", 0)
    level = health.get("overall_level", "normal")
    emoji = "🔴" if level == "critical" else ("🟡" if level == "warning" else "🟢")
    lines.append(f"**{emoji} Overall Score: {score:.0f}/100**")
    lines.append("")
    lines.append("### Component Breakdown")
    lines.append("")
    lines.append("| Component | Score | Status |")
    lines.append("|-----------|-------|--------|")
    for name, comp in health.get("components", {}).items():
        comp_score = comp.get("score", 0)
        comp_level = comp.get("level", "normal")
        status = "🔴 Critical" if comp_level == "critical" else ("🟡 Warning" if comp_level == "warning" else "🟢 Normal")
        lines.append(f"| {name.upper()} | {comp_score:.0f}/100 | {status} |")
    lines.append("")
    lines.append("## 📊 Current Metrics")
    lines.append("")
    lines.append(f"- **CPU Usage:** {metrics.get('cpu_percent', 0):.1f}%")
    lines.append(f"- **Memory Usage:** {metrics.get('memory_percent', 0):.1f}%")
    lines.append(f"- **Disk Usage:** {metrics.get('disk_percent', 0):.1f}%")
    lines.append(f"- **Network RX:** {_format_bytes(metrics.get('network_rx_speed', 0))}/s")
    lines.append(f"- **Network TX:** {_format_bytes(metrics.get('network_tx_speed', 0))}/s")
    lines.append("")
    lines.append("## 🔥 Top Processes")
    lines.append("")
    lines.append("| PID | Name | Command |")
    lines.append("|-----|------|---------|")
    for proc in procs:
        lines.append(f"| {proc.get('pid', 'N/A')} | {proc.get('name', 'Unknown')} | {proc.get('cmdline', '')[:30]} |")
    lines.append("")

    if recs:
        lines.append("## 📋 Recommendations")
        lines.append("")
        for rec in recs:
            prio = rec.get("priority", "info")
            icon = "🔴" if prio == "critical" else "🟡"
            lines.append(f"- {icon} **[{rec.get('component', 'System')}]** {rec.get('action', '')}")
        lines.append("")
    else:
        lines.append("## ✅ Status")
        lines.append("")
        lines.append("All systems operating normally. No action required.")
        lines.append("")

    lines.append("---")
    lines.append("*Generated by SysInsight-CLI v1.0.0*")

    return "\n".join(lines)


def export_html(report_data):
    """Generate HTML report."""
    health = report_data.get("health", {})
    metrics = report_data.get("current_metrics", {})
    system = report_data.get("system", {})
    score = health.get("overall_score", 0)
    level = health.get("overall_level", "normal")
    color = "#e74c3c" if level == "critical" else ("#f39c12" if level == "warning" else "#2ecc71")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SysInsight Report - {system.get('hostname', 'Unknown')}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; background: #f5f5f5; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 12px; margin-bottom: 20px; }}
        .score-card {{ background: white; padding: 20px; border-radius: 12px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .score {{ font-size: 48px; font-weight: bold; color: {color}; }}
        .metric-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; margin-bottom: 20px; }}
        .metric-card {{ background: white; padding: 20px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .metric-value {{ font-size: 32px; font-weight: bold; color: #333; }}
        .metric-label {{ color: #666; margin-top: 5px; }}
        .recommendation {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 10px 0; border-radius: 4px; }}
        .critical {{ background: #f8d7da; border-left-color: #dc3545; }}
        table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: #667eea; color: white; }}
        .footer {{ text-align: center; color: #999; margin-top: 30px; padding: 20px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🖥️ SysInsight-CLI System Report</h1>
        <p>{system.get('hostname', 'Unknown')} · {system.get('system', 'Unknown')} {system.get('release', '')}</p>
        <p>Generated: {report_data.get('generated_at', 'N/A')}</p>
    </div>

    <div class="score-card">
        <h2>🏥 Overall Health Score</h2>
        <div class="score">{score:.0f}/100</div>
        <p>Status: <strong>{level.upper()}</strong></p>
    </div>

    <div class="metric-grid">
        <div class="metric-card">
            <div class="metric-value">{metrics.get('cpu_percent', 0):.1f}%</div>
            <div class="metric-label">CPU Usage</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{metrics.get('memory_percent', 0):.1f}%</div>
            <div class="metric-label">Memory Usage</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{metrics.get('disk_percent', 0):.1f}%</div>
            <div class="metric-label">Disk Usage</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{_format_bytes(metrics.get('network_rx_speed', 0))}/s</div>
            <div class="metric-label">Network RX</div>
        </div>
    </div>

    <h2>🔥 Top Processes</h2>
    <table>
        <tr><th>PID</th><th>Name</th><th>Command</th></tr>
"""
    for proc in report_data.get("top_processes", []):
        html += f"<tr><td>{proc.get('pid', 'N/A')}</td><td>{proc.get('name', 'Unknown')}</td><td>{proc.get('cmdline', '')[:40]}</td></tr>\n"

    html += "</table>"

    recs = health.get("recommendations", [])
    if recs:
        html += "<h2>📋 Recommendations</h2>"
        for rec in recs:
            css_class = "recommendation critical" if rec.get("priority") == "critical" else "recommendation"
            html += f'<div class="{css_class}"><strong>[{rec.get("component", "System")}]</strong> {rec.get("action", "")}</div>'

    html += """
    <div class="footer">
        <p>Generated by SysInsight-CLI v1.0.0 🦞</p>
    </div>
</body>
</html>"""
    return html


def _format_bytes(size):
    if size < 0:
        return "0 B"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"


def run_tui(collector, analyzer, interval=2):
    """Run the interactive TUI dashboard."""
    ui = TerminalUI()
    start_time = time.time()

    def refresh():
        metrics = collector.get_all_metrics()
        history = collector.get_history()
        health = analyzer.calculate_health_score(metrics, history)
        ui.update_data({
            "metrics": metrics,
            "health": health,
            "history": history,
            "uptime": time.time() - start_time
        })

    ui.start(refresh, interval)


def run_watch(collector, analyzer, interval):
    """Run watch mode with plain text output."""
    try:
        while True:
            metrics = collector.get_all_metrics()
            history = collector.get_history()
            health = analyzer.calculate_health_score(metrics, history)

            os.system('cls' if os.name == 'nt' else 'clear')
            print(format_snapshot(metrics))
            print("\n🏥 Health Score:", f"{health['overall_score']:.0f}/100", f"({health['overall_level']})")
            if health.get("recommendations"):
                print("\n📋 Recommendations:")
                for rec in health["recommendations"][:3]:
                    print(f"  - [{rec['component']}] {rec['action']}")
            print(f"\n⏱️  Refreshing every {interval}s... (Ctrl+C to stop)")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n👋 Stopped.")


def main():
    parser = create_parser()
    args = parser.parse_args()

    collector = SystemCollector(history_size=300)
    analyzer = SystemAnalyzer()

    try:
        if args.snapshot:
            metrics = collector.get_all_metrics()
            if args.json:
                print(json.dumps(metrics, indent=2, default=str))
            else:
                print(format_snapshot(metrics))

        elif args.report:
            metrics = collector.get_all_metrics()
            history = collector.get_history()
            health = analyzer.calculate_health_score(metrics, history)
            report = analyzer.generate_report(metrics, health, history)

            if args.export:
                filepath = args.export
                if filepath.endswith('.json'):
                    with open(filepath, 'w') as f:
                        json.dump(report, f, indent=2, default=str)
                elif filepath.endswith('.html'):
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(export_html(report))
                else:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(format_report(report))
                print(f"✅ Report exported to: {filepath}")
            elif args.json:
                print(json.dumps(report, indent=2, default=str))
            else:
                print(format_report(report))

        elif args.watch:
            run_watch(collector, analyzer, args.interval)

        else:
            # Default: launch TUI
            if args.no_tui:
                run_watch(collector, analyzer, args.interval)
            else:
                run_tui(collector, analyzer, args.interval)

    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
