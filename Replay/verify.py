"""Offline reproduction from this directory. Run after installing requirements.txt."""
from pathlib import Path
import csv
import subprocess
import sys

root = Path(__file__).resolve().parent
if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for name in ("mechanisms","reconstruct","papermind","other_studies","replay",
                 "trace_checks","check_design","figure","application_figure","placement_plot"):
        subprocess.run([sys.executable, "-B", name+".py"], cwd=root, check=True)
    with (root/"output/metrics.csv").open() as f:
        actual = {r[0]: tuple(map(int,r[1:])) for r in list(csv.reader(f))[1:]}
    expected = {
        "fixed": (1,710,189,0,463,300), "target": (33,733,134,0,442,300),
        "threshold": (33,681,186,0,1103,300),"balance": (26,729,145,0,448,300),
        "look": (97,757,46,0,380,300),"full": (142,758,0,0,5400,300)}
    for policy in ("edge","ec","ig"):
        expected[policy] = (96,757,47,0,381,300)
    assert actual == expected
    print("PASS: offline mechanism checks, stored comparisons and plots")

