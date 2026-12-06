"""
check_numbers.py - recompute the key numbers in REPORT.md from the raw Locust CSVs.

Run:  python check_numbers.py
Then compare each line with the number shown in REPORT.md.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WORKERS = 10
WORK = {"GET /items": 0.05, "GET /items/[id]": 0.05, "GET /search": 0.30}
THINK = 1.0


def load(users):
    path = os.path.join(HERE, "results", f"users_{users}_stats.csv")
    with open(path, newline="") as f:
        return {row["Name"]: row for row in csv.DictReader(f)}


print("CHECK 1 - predicted capacity (REPORT.md section 4)")
avg = 0.6 * 0.05 + 0.3 * 0.05 + 0.1 * 0.30
print(f"  average work per request = {avg:.3f} s     (report: 0.075 s)")
print(f"  capacity = {WORKERS} / {avg:.3f} = {WORKERS / avg:.1f} req/s   (report: 133.3)")

print("\nCHECK 2 - actual mix at 200 users (REPORT.md section 6, point 1)")
rows = load(200)
total = int(rows["Aggregated"]["Request Count"])
work = 0.0
for name, sec in WORK.items():
    n = int(rows[name]["Request Count"])
    work += n * sec
    print(f"  {name:16} {n:5} requests = {100 * n / total:4.1f}%")
avg_real = work / total
cap_real = WORKERS / avg_real
measured = float(rows["Aggregated"]["Requests/s"])
print(f"  average work per request = {avg_real:.4f} s   (report: 0.0741 s)")
print(f"  real capacity = {cap_real:.1f} req/s              (report: 135.0)")
print(f"  measured {measured:.1f} = {100 * measured / cap_real:.1f}% of real capacity (report: 98.9%)")

print("\nCHECK 3 - Little's Law: mean = users / throughput - think time (section 6)")
for users in (160, 200):
    a = load(users)["Aggregated"]
    x = float(a["Requests/s"])
    pred = 1000 * (users / x - THINK)
    mean = float(a["Average Response Time"])
    print(f"  {users} users: {users} / {x:.1f} - {THINK} = {pred:.0f} ms   measured mean = {mean:.0f} ms")