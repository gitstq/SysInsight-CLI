#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SysInsight-CLI
Lightweight Cross-Platform System Intelligence Monitoring Engine

A zero-dependency (core) Python CLI tool for real-time system monitoring
with AI-powered health analysis, anomaly detection, and beautiful TUI dashboard.

Author: gitstq
Version: 1.0.0
License: MIT
"""

__version__ = "1.0.0"
__author__ = "gitstq"
__license__ = "MIT"

from .core import SystemCollector
from .analyzer import SystemAnalyzer
from .tui import TerminalUI

__all__ = ["SystemCollector", "SystemAnalyzer", "TerminalUI"]
