"""Convenience test runner: python run_tests.py"""
import subprocess
import sys
raise SystemExit(subprocess.call([sys.executable, "-m", "pytest", "-q"]))
