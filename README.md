<div align="center">

# 🖥️ SysInsight-CLI

**Lightweight Cross-Platform System Intelligence Monitoring Engine**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)](https://github.com/gitstq/SysInsight-CLI)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)](requirements.txt)

[简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english)

</div>

---

## 简体中文

### 🎉 项目介绍

SysInsight-CLI 是一款**轻量级跨平台系统智能监控与可观测性引擎**，专为开发者、运维工程师和系统管理员打造。在 AI 时代，系统监控不应只是数据的堆砌，而应具备**智能分析**和**主动洞察**的能力。

**灵感来源**：受 [tw93/Mole](https://github.com/tw93/Mole)（Mac 终端系统优化工具）和可观测性领域趋势的启发，我们打造了这款零依赖、AI 驱动的系统监控工具。

**核心价值**：
- 🚀 **零依赖设计** —— 核心功能仅使用 Python 标准库，无需额外安装
- 🤖 **AI 智能分析** —— 基于统计模型的异常检测与健康评分
- 📊 **实时可视化** —— 终端 TUI 仪表盘，支持 sparkline 趋势图
- 🌍 **跨平台支持** —— 完美支持 Linux、macOS、Windows
- 📄 **多格式导出** —— Markdown / JSON / HTML 报告一键生成

**解决的用户痛点**：
- 传统监控工具（如 htop、glances）依赖重、安装复杂
- 系统异常发现滞后，缺乏智能预警
- 跨平台工具兼容性差，Windows 支持薄弱
- 缺乏美观的终端可视化界面

**自研差异化亮点**：
- ✅ 纯 Python 标准库实现核心采集，真正零依赖
- ✅ 内置 AI 分析引擎，无需调用外部 AI API
- ✅ 自适应终端宽度，支持各种终端尺寸
- ✅ 历史趋势追踪，支持异常波动检测（Z-Score 算法）
- ✅ 一键生成专业级健康报告

---

### ✨ 核心特性

| 特性 | 说明 | 状态 |
|------|------|------|
| 🔄 **CPU 监控** | 实时使用率、核心数、频率、负载均衡 | ✅ |
| 🧠 **内存监控** | 物理内存、交换分区使用率、可用空间 | ✅ |
| 💿 **磁盘监控** | 多分区监控、读写 IO 统计、空间预警 | ✅ |
| 🌐 **网络监控** | 接口状态、实时收发速率、流量统计 | ✅ |
| 🔥 **进程监控** | Top 进程 CPU/内存占用排序 | ✅ |
| 🏥 **健康评分** | 加权综合评分（CPU 30% / 内存 30% / 磁盘 25% / 网络 15%） | ✅ |
| 📈 **趋势分析** | Sparkline 迷你图、历史数据追踪、异常检测 | ✅ |
| 💡 **智能建议** | 基于规则引擎的自动化运维建议 | ✅ |
| 📄 **报告导出** | Markdown / JSON / HTML 三种格式 | ✅ |
| 🎨 **TUI 仪表盘** | 彩色终端界面、自适应布局、Unicode 图表 | ✅ |

---

### 🚀 快速开始

#### 环境要求

- **Python**: 3.8 或更高版本
- **操作系统**: Linux / macOS / Windows
- **权限**: 普通用户权限即可（无需 root）

#### 安装步骤

```bash
# 方式一：从 PyPI 安装（推荐）
pip install sysinsight-cli

# 方式二：从源码安装
git clone https://github.com/gitstq/SysInsight-CLI.git
cd SysInsight-CLI
pip install -e .
```

#### 基本用法

```bash
# 🎨 启动交互式 TUI 仪表盘（默认）
sysinsight

# 📸 获取一次性系统快照
sysinsight --snapshot

# 📊 生成详细健康报告
sysinsight --report

# 👀 持续监控模式（纯文本）
sysinsight --watch -n 5

# 💾 导出报告到文件
sysinsight --report --export report.md
sysinsight --report --export report.json
sysinsight --report --export report.html

# 📤 JSON 格式输出
sysinsight --snapshot --json
```

---

### 📖 详细使用指南

#### TUI 仪表盘操作

启动 `sysinsight` 后，你将看到以下界面：

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  🖥️  SysInsight-CLI  │  my-server            │  Linux 6.5 x86_64   │  ⏱️ 2h 15m  ║
╚══════════════════════════════════════════════════════════════════════════════╝

┌─ 🏥 System Health ──────────────────────────────────────────────────────────┐
│                                                                              │
│   🟢 Overall Score: 92/100        █████████████████████████░░░░░░░░░░░░░░░░  │
│                                                                              │
│   CPU      92/100  ████████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │
│   MEMORY   88/100  ██████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │
│   DISK     95/100  █████████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░  │
│   NETWORK  100/100 ████████████████████████████████████████████████████████  │
└──────────────────────────────────────────────────────────────────────────────┘

┌─ 📊 Real-time Metrics ───────────────────────────────────────────────────────┐
│                                                                              │
│  🔄 CPU    34.5%  ████████████████░░░░░░░░░░░░░░░░  Cores: 8   ▃▄▅▆▇█▇▆▅▄▃  │
│  🧠 Memory 45.2%  ████████████████████░░░░░░░░░░░░  7.2 GB / 16 GB           │
│  💿 Disk   62.1%  █████████████████████████████░░░  380 GB free             │
│  🌐 Net    RX: 1.2 MB/s  TX: 856 KB/s                                       │
└──────────────────────────────────────────────────────────────────────────────┘
```

**按键说明**：
- `Ctrl+C` —— 退出程序

#### 高级用法

```bash
# 自定义刷新间隔（秒）
sysinsight --watch -n 10

# 禁用 TUI，使用纯文本模式
sysinsight --no-tui

# 组合命令：生成 JSON 报告并通过管道处理
sysinsight --snapshot --json | jq '.cpu.percent'
```

#### 典型使用场景

1. **服务器日常巡检**
   ```bash
   sysinsight --report --export daily-check-$(date +%Y%m%d).md
   ```

2. **性能瓶颈排查**
   ```bash
   sysinsight --watch -n 1  # 每秒刷新，观察实时变化
   ```

3. **CI/CD 集成**
   ```bash
   sysinsight --snapshot --json > system-metrics.json
   ```

---

### 💡 设计思路与迭代规划

#### 技术选型原因

| 技术 | 选择理由 |
|------|----------|
| **Python 标准库** | 零依赖，跨平台兼容性强，部署简单 |
| **统计模型（Z-Score）** | 无需外部 AI API，本地实时计算异常 |
| **Unicode 图表** | 终端原生支持，无需额外渲染库 |
| **多线程采集** | 避免阻塞，保证 TUI 流畅度 |

#### 后续功能迭代计划

- [ ] **v1.1.0** —— 增加 GPU 监控支持（NVIDIA/AMD）
- [ ] **v1.2.0** —— 增加容器监控（Docker/Podman）
- [ ] **v1.3.0** —— Web 远程监控面板
- [ ] **v1.4.0** —— 告警通知（Webhook/Email/钉钉）
- [ ] **v2.0.0** —— 分布式集群监控

#### 社区贡献方向

- 增加更多平台支持（FreeBSD、WSL）
- 优化 TUI 主题和配色方案
- 扩展插件系统，支持自定义指标
- 多语言本地化改进

---

### 📦 打包与部署指南

#### 作为 Python 包安装

```bash
pip install sysinsight-cli
sysinsight --version
```

#### 独立可执行文件（PyInstaller）

```bash
pip install pyinstaller
pyinstaller --onefile --name sysinsight sysinsight/cli.py
# 可执行文件位于 dist/sysinsight
```

#### Docker 部署

```dockerfile
FROM python:3.11-slim
RUN pip install sysinsight-cli
ENTRYPOINT ["sysinsight"]
```

```bash
docker build -t sysinsight .
docker run --rm -it sysinsight --snapshot
```

---

### 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

**提交规范**：
- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

**Issue 反馈规则**：
- 请提供操作系统版本和 Python 版本
- 附上错误日志（如有）
- 描述复现步骤

---

### 📄 开源协议说明

本项目采用 [MIT License](LICENSE) 开源协议，您可以自由使用、修改和分发。

---

## 繁體中文

### 🎉 專案介紹

SysInsight-CLI 是一款**輕量級跨平台系統智能監控與可觀測性引擎**，專為開發者、維運工程師和系統管理員打造。在 AI 時代，系統監控不應只是數據的堆砌，而應具備**智能分析**和**主動洞察**的能力。

**核心價值**：
- 🚀 **零依賴設計** —— 核心功能僅使用 Python 標準庫
- 🤖 **AI 智能分析** —— 基於統計模型的異常檢測與健康評分
- 📊 **即時視覺化** —— 終端 TUI 儀表板，支援 sparkline 趨勢圖
- 🌍 **跨平台支援** —— 完美支援 Linux、macOS、Windows
- 📄 **多格式匯出** —— Markdown / JSON / HTML 報告一鍵生成

---

### ✨ 核心特性

| 特性 | 說明 | 狀態 |
|------|------|------|
| 🔄 **CPU 監控** | 即時使用率、核心數、頻率、負載均衡 | ✅ |
| 🧠 **記憶體監控** | 物理記憶體、交換分區使用率 | ✅ |
| 💿 **磁碟監控** | 多分割區監控、讀寫 IO 統計 | ✅ |
| 🌐 **網路監控** | 介面狀態、即時收發速率 | ✅ |
| 🔥 **行程監控** | Top 行程 CPU/記憶體占用排序 | ✅ |
| 🏥 **健康評分** | 加權綜合評分系統 | ✅ |
| 📈 **趨勢分析** | Sparkline 迷你圖、異常檢測 | ✅ |
| 💡 **智能建議** | 基於規則引擎的自動化維運建議 | ✅ |
| 📄 **報告匯出** | Markdown / JSON / HTML 三種格式 | ✅ |
| 🎨 **TUI 儀表板** | 彩色終端介面、自適應佈局 | ✅ |

---

### 🚀 快速開始

#### 環境要求

- **Python**: 3.8 或更高版本
- **作業系統**: Linux / macOS / Windows

#### 安裝步驟

```bash
# 從 PyPI 安裝（推薦）
pip install sysinsight-cli

# 從原始碼安裝
git clone https://github.com/gitstq/SysInsight-CLI.git
cd SysInsight-CLI
pip install -e .
```

#### 基本用法

```bash
# 🎨 啟動互動式 TUI 儀表板（預設）
sysinsight

# 📸 取得一次性系統快照
sysinsight --snapshot

# 📊 生成詳細健康報告
sysinsight --report

# 👀 持續監控模式
sysinsight --watch -n 5

# 💾 匯出報告到檔案
sysinsight --report --export report.md
sysinsight --report --export report.json
sysinsight --report --export report.html
```

---

### 📖 詳細使用指南

#### TUI 儀表板操作

啟動 `sysinsight` 後，您將看到精美的終端儀表板，包含：
- 🏥 系統健康評分卡
- 📊 即時指標監控（含 sparkline 趨勢圖）
- 🔥 Top 行程列表
- 💡 AI 智能洞察與建議

**按鍵說明**：
- `Ctrl+C` —— 退出程式

#### 典型使用場景

1. **伺服器日常巡檢**
   ```bash
   sysinsight --report --export daily-check-$(date +%Y%m%d).md
   ```

2. **效能瓶頸排查**
   ```bash
   sysinsight --watch -n 1
   ```

---

### 💡 設計思路與迭代規劃

#### 技術選型原因

| 技術 | 選擇理由 |
|------|----------|
| **Python 標準庫** | 零依賴，跨平台相容性強 |
| **統計模型（Z-Score）** | 無需外部 AI API，本地即時計算 |
| **Unicode 圖表** | 終端原生支援，無需額外渲染庫 |

#### 後續功能迭代計劃

- [ ] **v1.1.0** —— 增加 GPU 監控支援
- [ ] **v1.2.0** —— 增加容器監控（Docker/Podman）
- [ ] **v1.3.0** —— Web 遠端監控面板
- [ ] **v1.4.0** —— 告警通知（Webhook/Email）
- [ ] **v2.0.0** —— 分散式叢集監控

---

### 📦 打包與部署指南

#### 作為 Python 套件安裝

```bash
pip install sysinsight-cli
sysinsight --version
```

#### Docker 部署

```dockerfile
FROM python:3.11-slim
RUN pip install sysinsight-cli
ENTRYPOINT ["sysinsight"]
```

---

### 🤝 貢獻指南

歡迎提交 Issue 和 Pull Request！

**提交規範**：
- `feat:` 新增功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構

---

### 📄 開源協議說明

本專案採用 [MIT License](LICENSE) 開源協議。

---

## English

### 🎉 Project Introduction

SysInsight-CLI is a **lightweight cross-platform system intelligence monitoring engine** built for developers, DevOps engineers, and system administrators. In the AI era, system monitoring should not just be a pile of data — it should have **intelligent analysis** and **proactive insights**.

**Inspiration**: Inspired by [tw93/Mole](https://github.com/tw93/Mole) (a Mac terminal system optimization tool) and observability trends, we built this zero-dependency, AI-driven system monitoring tool.

**Core Value**:
- 🚀 **Zero Dependencies** — Core functionality uses only Python standard library
- 🤖 **AI-Powered Analysis** — Statistical model-based anomaly detection and health scoring
- 📊 **Real-time Visualization** — Terminal TUI dashboard with sparkline trend charts
- 🌍 **Cross-Platform** — Full support for Linux, macOS, and Windows
- 📄 **Multi-format Export** — One-click Markdown / JSON / HTML report generation

**Pain Points Solved**:
- Traditional monitoring tools (htop, glances) are heavy and complex to install
- System anomalies are discovered too late, lacking intelligent alerts
- Cross-platform tools have poor compatibility, especially on Windows
- Lack of beautiful terminal visualization interfaces

**Differentiation Highlights**:
- ✅ Pure Python standard library implementation, truly zero dependencies
- ✅ Built-in AI analysis engine, no external AI API calls needed
- ✅ Adaptive terminal width, supports all terminal sizes
- ✅ Historical trend tracking with anomaly detection (Z-Score algorithm)
- ✅ One-click professional health report generation

---

### ✨ Core Features

| Feature | Description | Status |
|---------|-------------|--------|
| 🔄 **CPU Monitoring** | Real-time usage, core count, frequency, load average | ✅ |
| 🧠 **Memory Monitoring** | Physical RAM, swap usage, available space | ✅ |
| 💿 **Disk Monitoring** | Multi-partition monitoring, read/write IO stats | ✅ |
| 🌐 **Network Monitoring** | Interface status, real-time RX/TX rates | ✅ |
| 🔥 **Process Monitoring** | Top processes sorted by CPU/memory usage | ✅ |
| 🏥 **Health Score** | Weighted composite score (CPU 30% / Memory 30% / Disk 25% / Network 15%) | ✅ |
| 📈 **Trend Analysis** | Sparkline mini-charts, historical tracking, anomaly detection | ✅ |
| 💡 **Smart Recommendations** | Rule-engine based automated ops suggestions | ✅ |
| 📄 **Report Export** | Markdown / JSON / HTML formats | ✅ |
| 🎨 **TUI Dashboard** | Colorful terminal UI, adaptive layout, Unicode charts | ✅ |

---

### 🚀 Quick Start

#### Requirements

- **Python**: 3.8 or higher
- **OS**: Linux / macOS / Windows
- **Permissions**: Regular user (no root required)

#### Installation

```bash
# Option 1: Install from PyPI (recommended)
pip install sysinsight-cli

# Option 2: Install from source
git clone https://github.com/gitstq/SysInsight-CLI.git
cd SysInsight-CLI
pip install -e .
```

#### Basic Usage

```bash
# 🎨 Launch interactive TUI dashboard (default)
sysinsight

# 📸 Take a one-time system snapshot
sysinsight --snapshot

# 📊 Generate detailed health report
sysinsight --report

# 👀 Watch mode with continuous monitoring
sysinsight --watch -n 5

# 💾 Export report to file
sysinsight --report --export report.md
sysinsight --report --export report.json
sysinsight --report --export report.html

# 📤 JSON output
sysinsight --snapshot --json
```

---

### 📖 Detailed Usage Guide

#### TUI Dashboard

After launching `sysinsight`, you will see:

```
╔══════════════════════════════════════════════════════════════════════════════╗
║  🖥️  SysInsight-CLI  │  my-server            │  Linux 6.5 x86_64   │  ⏱️ 2h 15m  ║
╚══════════════════════════════════════════════════════════════════════════════╝

┌─ 🏥 System Health ──────────────────────────────────────────────────────────┐
│                                                                              │
│   🟢 Overall Score: 92/100        █████████████████████████░░░░░░░░░░░░░░░░  │
│                                                                              │
│   CPU      92/100  ████████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │
│   MEMORY   88/100  ██████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │
│   DISK     95/100  █████████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░  │
│   NETWORK  100/100 ████████████████████████████████████████████████████████  │
└──────────────────────────────────────────────────────────────────────────────┘
```

**Controls**:
- `Ctrl+C` — Exit the program

#### Advanced Usage

```bash
# Custom refresh interval (seconds)
sysinsight --watch -n 10

# Disable TUI, use plain text mode
sysinsight --no-tui

# Pipe JSON output to jq
sysinsight --snapshot --json | jq '.cpu.percent'
```

#### Typical Use Cases

1. **Daily Server Inspection**
   ```bash
   sysinsight --report --export daily-check-$(date +%Y%m%d).md
   ```

2. **Performance Bottleneck Investigation**
   ```bash
   sysinsight --watch -n 1  # Refresh every second
   ```

3. **CI/CD Integration**
   ```bash
   sysinsight --snapshot --json > system-metrics.json
   ```

---

### 💡 Design Philosophy & Roadmap

#### Technology Choices

| Technology | Rationale |
|------------|-----------|
| **Python Standard Library** | Zero dependencies, strong cross-platform compatibility |
| **Statistical Models (Z-Score)** | No external AI API needed, real-time local computation |
| **Unicode Charts** | Native terminal support, no extra rendering libraries |
| **Multi-threaded Collection** | Non-blocking, ensures smooth TUI experience |

#### Future Roadmap

- [ ] **v1.1.0** — GPU monitoring support (NVIDIA/AMD)
- [ ] **v1.2.0** — Container monitoring (Docker/Podman)
- [ ] **v1.3.0** — Web remote monitoring dashboard
- [ ] **v1.4.0** — Alert notifications (Webhook/Email/Slack)
- [ ] **v2.0.0** — Distributed cluster monitoring

#### Community Contributions

- Add more platform support (FreeBSD, WSL)
- Optimize TUI themes and color schemes
- Extend plugin system for custom metrics
- Improve localization

---

### 📦 Packaging & Deployment

#### As Python Package

```bash
pip install sysinsight-cli
sysinsight --version
```

#### Standalone Executable (PyInstaller)

```bash
pip install pyinstaller
pyinstaller --onefile --name sysinsight sysinsight/cli.py
# Executable at dist/sysinsight
```

#### Docker Deployment

```dockerfile
FROM python:3.11-slim
RUN pip install sysinsight-cli
ENTRYPOINT ["sysinsight"]
```

```bash
docker build -t sysinsight .
docker run --rm -it sysinsight --snapshot
```

---

### 🤝 Contributing

Issues and Pull Requests are welcome!

**Commit Convention**:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test-related changes

**Issue Guidelines**:
- Provide OS version and Python version
- Attach error logs (if any)
- Describe reproduction steps

---

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

**Made with ❤️ by gitstq**

⭐ Star this repo if you find it helpful!

</div>
