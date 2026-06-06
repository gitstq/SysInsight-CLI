#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SysInsight-CLI Setup Script
"""

from setuptools import setup, find_packages
import os

here = os.path.abspath(os.path.dirname(__file__))

with open(os.path.join(here, "README.md"), "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="sysinsight-cli",
    version="1.0.0",
    author="gitstq",
    author_email="",
    description="🖥️ SysInsight-CLI - Lightweight Cross-Platform System Intelligence Monitoring Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/SysInsight-CLI",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: System :: Monitoring",
        "Topic :: System :: Systems Administration",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "sysinsight=sysinsight.cli:main",
        ],
    },
    keywords="system monitoring cpu memory disk network health cli tui dashboard",
    project_urls={
        "Bug Reports": "https://github.com/gitstq/SysInsight-CLI/issues",
        "Source": "https://github.com/gitstq/SysInsight-CLI",
    },
)
