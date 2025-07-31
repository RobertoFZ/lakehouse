"""
Setup for shared utilities package
"""

from setuptools import setup, find_packages

setup(
    name="shared-utils",
    version="0.1.0",
    description="Shared utilities for lakehouse services",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.68.0",
        "redis>=4.0.0",
        "tenacity>=8.0.0",
        "pybreaker>=1.0.0",
    ],
    python_requires=">=3.8",
)
