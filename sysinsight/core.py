#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SysInsight-CLI Core Module
Lightweight Cross-Platform System Intelligence Monitoring Engine
"""

import os
import sys
import time
import json
import platform
import subprocess
import threading
from datetime import datetime
from collections import deque, defaultdict


class SystemCollector:
    """Zero-dependency cross-platform system metrics collector."""

    def __init__(self, history_size=300):
        self.history_size = history_size
        self.cpu_history = deque(maxlen=history_size)
        self.mem_history = deque(maxlen=history_size)
        self.disk_history = deque(maxlen=history_size)
        self.net_history = deque(maxlen=history_size)
        self.load_history = deque(maxlen=history_size)
        self._last_net = None
        self._lock = threading.Lock()

    def _read_file(self, path, default=""):
        try:
            with open(path, 'r') as f:
                return f.read()
        except Exception:
            return default

    def _run_cmd(self, cmd, shell=False):
        try:
            result = subprocess.run(
                cmd if shell else cmd.split(),
                capture_output=True, text=True, shell=shell, timeout=5
            )
            return result.stdout.strip()
        except Exception:
            return ""

    def get_cpu_info(self):
        """Collect CPU metrics."""
        info = {"percent": 0.0, "cores": 0, "freq": 0.0, "load_avg": [0.0, 0.0, 0.0]}
        system = platform.system()

        if system == "Linux":
            # CPU usage from /proc/stat
            stat1 = self._read_file("/proc/stat", "")
            if stat1:
                lines1 = stat1.strip().split('\n')
                cpu_line1 = lines1[0].split()
                total1 = sum(int(x) for x in cpu_line1[1:])
                idle1 = int(cpu_line1[4])
                time.sleep(0.1)
                stat2 = self._read_file("/proc/stat", "")
                lines2 = stat2.strip().split('\n')
                cpu_line2 = lines2[0].split()
                total2 = sum(int(x) for x in cpu_line2[1:])
                idle2 = int(cpu_line2[4])
                diff_total = total2 - total1
                diff_idle = idle2 - idle1
                if diff_total > 0:
                    info["percent"] = round((1 - diff_idle / diff_total) * 100, 1)

            # CPU cores
            cpuinfo = self._read_file("/proc/cpuinfo", "")
            info["cores"] = cpuinfo.count("processor\t:")
            if info["cores"] == 0:
                info["cores"] = os.cpu_count() or 1

            # CPU frequency
            freq = self._read_file("/proc/cpuinfo", "")
            for line in freq.split('\n'):
                if 'cpu MHz' in line:
                    try:
                        info["freq"] = round(float(line.split(':')[1].strip()), 1)
                        break
                    except Exception:
                        pass

            # Load average
            loadavg = self._read_file("/proc/loadavg", "")
            if loadavg:
                parts = loadavg.split()
                info["load_avg"] = [float(parts[0]), float(parts[1]), float(parts[2])]

        elif system == "Darwin":
            # macOS
            cpu_out = self._run_cmd("sysctl -n hw.ncpu")
            info["cores"] = int(cpu_out) if cpu_out.isdigit() else os.cpu_count() or 1

            freq_out = self._run_cmd("sysctl -n hw.cpufrequency")
            if freq_out.isdigit():
                info["freq"] = round(int(freq_out) / 1e6, 1)

            load_out = self._run_cmd("sysctl -n vm.loadavg")
            if load_out:
                parts = load_out.replace('{', '').replace('}', '').split()
                if len(parts) >= 3:
                    info["load_avg"] = [float(parts[0]), float(parts[1]), float(parts[2])]

            # CPU usage via top
            top_out = self._run_cmd("top -l 1 -n 0 | grep 'CPU usage'", shell=True)
            if top_out:
                try:
                    parts = top_out.split(',')
                    user = float(parts[0].split('%')[0].strip().split()[-1])
                    sys_val = float(parts[1].split('%')[0].strip().split()[-1])
                    info["percent"] = round(user + sys_val, 1)
                except Exception:
                    pass

        elif system == "Windows":
            info["cores"] = os.cpu_count() or 1
            # Use wmic for Windows
            wmic_out = self._run_cmd("wmic cpu get loadpercentage /value", shell=True)
            for line in wmic_out.split('\n'):
                if 'LoadPercentage' in line:
                    try:
                        info["percent"] = float(line.split('=')[1].strip())
                        break
                    except Exception:
                        pass

        with self._lock:
            self.cpu_history.append({"time": time.time(), "value": info["percent"]})
            self.load_history.append({"time": time.time(), "value": info["load_avg"][0]})
        return info

    def get_memory_info(self):
        """Collect memory metrics."""
        info = {"total": 0, "used": 0, "free": 0, "percent": 0.0, "swap_total": 0, "swap_used": 0}
        system = platform.system()

        if system == "Linux":
            mem = self._read_file("/proc/meminfo", "")
            values = {}
            for line in mem.split('\n'):
                if ':' in line:
                    key, val = line.split(':', 1)
                    values[key.strip()] = int(val.strip().split()[0]) * 1024

            info["total"] = values.get("MemTotal", 0)
            info["free"] = values.get("MemAvailable", values.get("MemFree", 0))
            info["used"] = info["total"] - info["free"]
            if info["total"] > 0:
                info["percent"] = round(info["used"] / info["total"] * 100, 1)

            info["swap_total"] = values.get("SwapTotal", 0)
            swap_free = values.get("SwapFree", 0)
            info["swap_used"] = info["swap_total"] - swap_free

        elif system == "Darwin":
            vm_out = self._run_cmd("vm_stat")
            page_size = 4096
            values = {}
            for line in vm_out.split('\n'):
                if ':' in line:
                    key = line.split(':')[0].strip()
                    val = line.split(':')[1].strip().replace('.', '').replace(',', '')
                    try:
                        values[key] = int(val) * page_size
                    except Exception:
                        pass

            info["total"] = int(self._run_cmd("sysctl -n hw.memsize") or 0)
            free = values.get("Pages free", 0) + values.get("Pages inactive", 0)
            info["used"] = info["total"] - free
            info["free"] = free
            if info["total"] > 0:
                info["percent"] = round(info["used"] / info["total"] * 100, 1)

        elif system == "Windows":
            wmic_out = self._run_cmd(
                "wmic ComputerSystem get TotalPhysicalMemory /value", shell=True
            )
            for line in wmic_out.split('\n'):
                if 'TotalPhysicalMemory' in line:
                    try:
                        info["total"] = int(line.split('=')[1].strip())
                        break
                    except Exception:
                        pass

            os_out = self._run_cmd("wmic OS get FreePhysicalMemory /value", shell=True)
            for line in os_out.split('\n'):
                if 'FreePhysicalMemory' in line:
                    try:
                        free_kb = int(line.split('=')[1].strip())
                        info["free"] = free_kb * 1024
                        break
                    except Exception:
                        pass

            info["used"] = info["total"] - info["free"]
            if info["total"] > 0:
                info["percent"] = round(info["used"] / info["total"] * 100, 1)

        with self._lock:
            self.mem_history.append({"time": time.time(), "value": info["percent"]})
        return info

    def get_disk_info(self):
        """Collect disk metrics."""
        info = {"partitions": [], "total_read": 0, "total_write": 0}
        system = platform.system()

        if system == "Linux":
            df_out = self._run_cmd("df -k", shell=True)
            for line in df_out.split('\n')[1:]:
                parts = line.split()
                if len(parts) >= 6 and not parts[0].startswith('tmpfs') and parts[0] != 'devtmpfs':
                    try:
                        total = int(parts[1]) * 1024
                        used = int(parts[2]) * 1024
                        free = int(parts[3]) * 1024
                        percent = round(used / total * 100, 1) if total > 0 else 0
                        info["partitions"].append({
                            "device": parts[0],
                            "mount": parts[5],
                            "total": total,
                            "used": used,
                            "free": free,
                            "percent": percent
                        })
                    except Exception:
                        pass

            # Disk IO
            diskstat = self._read_file("/proc/diskstats", "")
            read_sectors = 0
            write_sectors = 0
            for line in diskstat.split('\n'):
                parts = line.split()
                if len(parts) >= 10 and (parts[2].startswith('sd') or parts[2].startswith('nvme') or parts[2].startswith('xvd') or parts[2].startswith('vd')):
                    try:
                        read_sectors += int(parts[5])
                        write_sectors += int(parts[9])
                    except Exception:
                        pass
            info["total_read"] = read_sectors * 512
            info["total_write"] = write_sectors * 512

        elif system == "Darwin":
            df_out = self._run_cmd("df -k", shell=True)
            for line in df_out.split('\n')[1:]:
                parts = line.split()
                if len(parts) >= 9:
                    try:
                        total = int(parts[1]) * 1024
                        used = int(parts[2]) * 1024
                        free = int(parts[3]) * 1024
                        percent = int(parts[4].replace('%', ''))
                        info["partitions"].append({
                            "device": parts[0],
                            "mount": parts[8],
                            "total": total,
                            "used": used,
                            "free": free,
                            "percent": percent
                        })
                    except Exception:
                        pass

        elif system == "Windows":
            wmic_out = self._run_cmd(
                "wmic logicaldisk get size,freespace,caption /value", shell=True
            )
            disks = wmic_out.strip().split('\n\n')
            for disk in disks:
                vals = {}
                for line in disk.split('\n'):
                    if '=' in line:
                        k, v = line.split('=', 1)
                        vals[k.strip()] = v.strip()
                if 'Caption' in vals and vals.get('Size'):
                    try:
                        total = int(vals['Size'])
                        free = int(vals.get('FreeSpace', 0))
                        used = total - free
                        percent = round(used / total * 100, 1) if total > 0 else 0
                        info["partitions"].append({
                            "device": vals['Caption'],
                            "mount": vals['Caption'],
                            "total": total,
                            "used": used,
                            "free": free,
                            "percent": percent
                        })
                    except Exception:
                        pass

        # Calculate average disk usage
        if info["partitions"]:
            total_size = sum(p["total"] for p in info["partitions"])
            total_used = sum(p["used"] for p in info["partitions"])
            info["total"] = total_size
            info["used"] = total_used
            info["free"] = total_size - total_used
            info["percent"] = round(total_used / total_size * 100, 1) if total_size > 0 else 0
        else:
            info["total"] = info["used"] = info["free"] = 0
            info["percent"] = 0.0

        with self._lock:
            self.disk_history.append({"time": time.time(), "value": info["percent"]})
        return info

    def get_network_info(self):
        """Collect network metrics."""
        info = {"interfaces": [], "total_rx": 0, "total_tx": 0, "rx_speed": 0, "tx_speed": 0}
        system = platform.system()

        if system == "Linux":
            net = self._read_file("/proc/net/dev", "")
            current_net = {}
            for line in net.split('\n')[2:]:
                parts = line.split()
                if len(parts) >= 9 and ':' in parts[0]:
                    iface = parts[0].rstrip(':')
                    if iface == 'lo':
                        continue
                    try:
                        rx = int(parts[1])
                        tx = int(parts[9])
                        current_net[iface] = {"rx": rx, "tx": tx}
                        info["total_rx"] += rx
                        info["total_tx"] += tx
                        info["interfaces"].append({
                            "name": iface,
                            "rx": rx,
                            "tx": tx
                        })
                    except Exception:
                        pass

            if self._last_net and current_net:
                time_diff = 1.0
                rx_diff = sum(current_net[k]["rx"] - self._last_net.get(k, {}).get("rx", 0)
                             for k in current_net if k in self._last_net)
                tx_diff = sum(current_net[k]["tx"] - self._last_net.get(k, {}).get("tx", 0)
                             for k in current_net if k in self._last_net)
                info["rx_speed"] = max(0, int(rx_diff / time_diff))
                info["tx_speed"] = max(0, int(tx_diff / time_diff))

            self._last_net = current_net

        elif system == "Darwin":
            netstat = self._run_cmd("netstat -ib", shell=True)
            current_net = {}
            for line in netstat.split('\n')[1:]:
                parts = line.split()
                if len(parts) >= 10 and parts[0] not in ['lo0', 'gif', 'stf']:
                    try:
                        iface = parts[0]
                        rx = int(parts[6])
                        tx = int(parts[9])
                        current_net[iface] = {"rx": rx, "tx": tx}
                        info["total_rx"] += rx
                        info["total_tx"] += tx
                        info["interfaces"].append({
                            "name": iface,
                            "rx": rx,
                            "tx": tx
                        })
                    except Exception:
                        pass

            if self._last_net and current_net:
                time_diff = 1.0
                rx_diff = sum(current_net[k]["rx"] - self._last_net.get(k, {}).get("rx", 0)
                             for k in current_net if k in self._last_net)
                tx_diff = sum(current_net[k]["tx"] - self._last_net.get(k, {}).get("tx", 0)
                             for k in current_net if k in self._last_net)
                info["rx_speed"] = max(0, int(rx_diff / time_diff))
                info["tx_speed"] = max(0, int(tx_diff / time_diff))

            self._last_net = current_net

        return info

    def get_process_info(self, top_n=10):
        """Collect top processes by CPU usage."""
        processes = []
        system = platform.system()

        if system == "Linux":
            try:
                for pid in os.listdir('/proc'):
                    if not pid.isdigit():
                        continue
                    try:
                        stat = self._read_file(f"/proc/{pid}/stat", "")
                        if not stat:
                            continue
                        # Parse stat file
                        cmd_start = stat.find('(')
                        cmd_end = stat.rfind(')')
                        name = stat[cmd_start+1:cmd_end]
                        vals = stat[cmd_end+2:].split()
                        utime = int(vals[11])
                        stime = int(vals[12])
                        cpu_total = utime + stime

                        status = self._read_file(f"/proc/{pid}/status", "")
                        mem_rss = 0
                        for line in status.split('\n'):
                            if line.startswith('VmRSS:'):
                                mem_rss = int(line.split()[1]) * 1024
                                break

                        cmdline = self._read_file(f"/proc/{pid}/cmdline", "")
                        cmdline = cmdline.replace('\x00', ' ').strip() or name

                        processes.append({
                            "pid": int(pid),
                            "name": name[:20],
                            "cmdline": cmdline[:50],
                            "cpu_ticks": cpu_total,
                            "mem_rss": mem_rss
                        })
                    except Exception:
                        pass
            except Exception:
                pass

            # Sort by CPU ticks
            processes.sort(key=lambda x: x["cpu_ticks"], reverse=True)
            return processes[:top_n]

        elif system == "Darwin":
            ps_out = self._run_cmd("ps -axo pid,pcpu,pmem,comm,args", shell=True)
            for line in ps_out.split('\n')[1:]:
                parts = line.split(None, 4)
                if len(parts) >= 5:
                    try:
                        processes.append({
                            "pid": int(parts[0]),
                            "name": parts[3][:20],
                            "cmdline": parts[4][:50],
                            "cpu_percent": float(parts[1]),
                            "mem_percent": float(parts[2]),
                            "cpu_ticks": int(float(parts[1]) * 100),
                            "mem_rss": 0
                        })
                    except Exception:
                        pass
            processes.sort(key=lambda x: x["cpu_ticks"], reverse=True)
            return processes[:top_n]

        elif system == "Windows":
            wmic_out = self._run_cmd(
                "wmic process get processid,workingsetsize,name /value", shell=True
            )
            procs = wmic_out.strip().split('\n\n')
            for proc in procs:
                vals = {}
                for line in proc.split('\n'):
                    if '=' in line:
                        k, v = line.split('=', 1)
                        vals[k.strip()] = v.strip()
                if 'ProcessId' in vals:
                    try:
                        processes.append({
                            "pid": int(vals['ProcessId']),
                            "name": vals.get('Name', 'Unknown')[:20],
                            "cmdline": vals.get('Name', '')[:50],
                            "cpu_ticks": 0,
                            "mem_rss": int(vals.get('WorkingSetSize', 0))
                        })
                    except Exception:
                        pass
            processes.sort(key=lambda x: x["mem_rss"], reverse=True)
            return processes[:top_n]

        return processes

    def get_system_info(self):
        """Get general system information."""
        return {
            "hostname": platform.node(),
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor() or "Unknown",
            "python_version": platform.python_version(),
            "boot_time": self._get_boot_time()
        }

    def _get_boot_time(self):
        system = platform.system()
        if system == "Linux":
            stat = self._read_file("/proc/stat", "")
            for line in stat.split('\n'):
                if line.startswith('btime '):
                    return int(line.split()[1])
        elif system == "Darwin":
            out = self._run_cmd("sysctl -n kern.boottime")
            try:
                return int(out.split('=')[1].split(',')[0].strip())
            except Exception:
                pass
        return int(time.time())

    def get_all_metrics(self):
        """Collect all metrics in one call."""
        return {
            "timestamp": datetime.now().isoformat(),
            "system": self.get_system_info(),
            "cpu": self.get_cpu_info(),
            "memory": self.get_memory_info(),
            "disk": self.get_disk_info(),
            "network": self.get_network_info(),
            "processes": self.get_process_info()
        }

    def get_history(self):
        """Get historical data."""
        with self._lock:
            return {
                "cpu": list(self.cpu_history),
                "memory": list(self.mem_history),
                "disk": list(self.disk_history),
                "network": list(self.net_history),
                "load": list(self.load_history)
            }
