#!/usr/bin/env python3
"""
Comprehensive test runner for emotion-site.
Runs:
- Python unit tests with coverage
- Frontend build
- Playwright E2E tests
Generates reports in ./reports directory.
"""
import subprocess
import sys
import os
from pathlib import Path
import shutil
import json

def run(cmd, cwd=None, check=True, env=None):
    """Run a command and stream output."""
    print(f"\n>>> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd or workspace, check=check, env=env, text=True)
    if result.stdout:
        print(result.stdout)
    return result

workspace = Path(__file__).parent
reports_dir = workspace / "reports"
reports_dir.mkdir(exist_ok=True)

# Set up environment
env = os.environ.copy()
env["PYTHONPATH"] = str(workspace)

print("=" * 60)
print("COMPREHENSIVE TEST SUITE")
print("=" * 60)

# Step 1: Install Python dependencies
print("\n[1/6] Installing Python dependencies...")
run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=False)

# Step 2: Install Playwright browsers
print("\n[2/6] Installing Playwright browsers...")
run([sys.executable, "-m", "playwright", "install", "chromium"], check=False)

# Step 3: Run Python unit tests with coverage
print("\n[3/6] Running Python unit tests with coverage...")
cov_report_dir = reports_dir / "coverage_html"
run([
    sys.executable, "-m", "pytest", "tests/",
    f"--cov=app",
    f"--cov-report=term-missing",
    f"--cov-report=html:{cov_report_dir}",
    f"--cov-report=json:{reports_dir / 'coverage.json'}"
], env=env)

# Step 4: Install npm dependencies
print("\n[4/6] Installing npm dependencies...")
run(["npm", "ci"], check=False)

# Step 5: Build frontend
print("\n[5/6] Building frontend for E2E tests...")
build_dir = workspace / "dist"
if build_dir.exists():
    shutil.rmtree(build_dir)
run(["npm", "run", "build"])

# Step 6: Run Playwright E2E tests against built frontend
print("\n[6/6] Running Playwright E2E tests...")
# Modify Playwright config to point to built files, or use a simple server
# For simplicity, start a static file server to serve dist/
# Using Python's http.server
server_proc = subprocess.Popen(
    [sys.executable, "-m", "http.server", "3000"],
    cwd=build_dir,
    env=env,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)
try:
    # Wait for server to start
    import time
    time.sleep(2)

    # Run Playwright tests
    e2e_report_dir = reports_dir / "e2e"
    e2e_report_dir.mkdir(exist_ok=True)
    run([
        sys.executable, "-m", "playwright", "test",
        "--output", str(e2e_report_dir),
        "--reporter", "html",
        "--reporter", "json",
        "--reporter-options", f"output={e2e_report_dir / 'e2e-report.json'}"
    ], env=env)
finally:
    server_proc.terminate()
    server_proc.wait(timeout=5)

# Generate summary report
print("\n" + "=" * 60)
print("TEST EXECUTION COMPLETE")
print("=" * 60)

# Collect results
coverage_file = reports_dir / "coverage.json"
coverage_data = {}
if coverage_file.exists():
    with open(coverage_file) as f:
        coverage_data = json.load(f)

e2e_report = e2e_report_dir / "e2e-report.json"
e2e_data = {}
if e2e_report.exists():
    with open(e2e_report) as f:
        e2e_data = json.load(f)

summary = {
    "python_unit_tests": {
        "coverage_percent": coverage_data.get("totals", {}).get("percent_covered", 0),
        "coverage": coverage_data.get("totals", {})
    },
    "e2e_tests": {
        "passed": e2e_data.get("passed", 0),
        "failed": e2e_data.get("failed", 0),
        "skipped": e2e_data.get("skipped", 0)
    },
    "reports_location": str(reports_dir)
}

print(f"\nSummary: {json.dumps(summary, indent=2)}")
print(f"\nDetailed reports saved to: {reports_dir}")

# Return exit code based on test success
unit_success = coverage_data.get("exit_code", 0) == 0 if coverage_data else False
e2e_success = e2e_data.get("exit_code", 0) == 0 if e2e_data else False

if unit_success and e2e_success:
    print("\nAll tests passed successfully!")
    sys.exit(0)
else:
    print("\nSome tests failed!")
    sys.exit(1)
