"""
run_tests.py - run the load test headless at several load levels, then summarise.

Start the target FIRST in another terminal:   python target.py
Then:                                          python run_tests.py

Options:
  --levels 40 80 120 160 200   user counts to test (default shown)
  --duration 60                seconds measured per level (default 60)

For each level it writes results/users_<N>_stats.csv (and _history, _failures),
records the environment to results/environment.txt, and finally runs
summarize.py to build results/summary.md.
"""
import argparse
import os
import platform
import subprocess
import sys
import time
import urllib.request
from datetime import datetime

HOST = "http://127.0.0.1:8000"
HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")


def target_is_up():
    try:
        urllib.request.urlopen(HOST + "/items", timeout=3)
        return True
    except Exception:
        return False


def record_environment(levels, duration):
    try:
        import locust
        locust_version = locust.__version__
    except Exception:
        locust_version = "unknown"
    lines = [
        f"date: {datetime.now().isoformat(timespec='seconds')}",
        f"os: {platform.platform()}",
        f"processor: {platform.processor() or platform.machine()}",
        f"logical CPUs: {os.cpu_count()}",
        f"python: {platform.python_version()}",
        f"locust: {locust_version}",
        f"target: {HOST} (same machine as the load generator)",
        f"levels (users): {levels}",
        f"measured duration per level: {duration}s (stats reset after ramp-up)",
        "think time: 0.5-1.5 s uniform; mix list:detail:search = 6:3:1",
        "data volume: none (no database; responses are ~60-byte JSON)",
        "RAM: fill in by hand in the README",
    ]
    with open(os.path.join(RESULTS, "environment.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--levels", type=int, nargs="+", default=[40, 80, 120, 160, 200])
    ap.add_argument("--duration", type=int, default=60)
    args = ap.parse_args()

    if not target_is_up():
        sys.exit(f"Target not reachable at {HOST}. Start it first: python target.py")

    os.makedirs(RESULTS, exist_ok=True)
    record_environment(args.levels, args.duration)

    for users in args.levels:
        spawn_rate = max(1, users // 5)           # ramp-up takes about 5 s
        ramp = users / spawn_rate
        run_time = int(args.duration + ramp + 2)  # measured window + ramp-up
        prefix = os.path.join(RESULTS, f"users_{users}")
        print(f"\n=== {users} users (spawn {spawn_rate}/s, run {run_time}s) ===", flush=True)
        cmd = [
            sys.executable, "-m", "locust",
            "-f", os.path.join(HERE, "locustfile.py"),
            "--host", HOST,
            "--headless",
            "--users", str(users),
            "--spawn-rate", str(spawn_rate),
            "--run-time", f"{run_time}s",
            "--reset-stats",          # throw away the ramp-up period
            "--csv", prefix,
            "--only-summary",
        ]
        subprocess.run(cmd, check=False)
        time.sleep(5)  # let the server drain its queue before the next level

    subprocess.run([sys.executable, os.path.join(HERE, "summarize.py")], check=True)


if __name__ == "__main__":
    main()
