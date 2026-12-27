"""PaperMind offline policy replay. No network, database or model required."""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def decide(policy, cutoff, codes, options, response, read):
    valid = re.fullmatch("[AB]{2}", response)
    if policy == "proposal":
        return response if valid else ""
    candidates = [list(values) for values in options]
    if policy == "full":
        candidates = [[read(i)] for i in range(2)]

    def code(year):
        return codes[int(year < cutoff)]

    disputed = [
        i for i, values in enumerate(candidates) if len(set(map(code, values))) > 1
    ]
    if policy == "bounds":
        disputed = [
            i
            for i, values in enumerate(candidates)
            if min(values) < cutoff <= max(values)
        ]
    if disputed:
        i = 0 if policy == "fixed" else disputed[0]
        candidates[i] = [read(i)]
    effects = {code(a) + code(b) for a in candidates[0] for b in candidates[1]}
    if len(effects) != 1 or response == "ASK":
        return ""
    action = effects.pop()
    if policy == "verify" and action != response:
        return ""
    return action if valid or policy == "direct" else ""


def main():
    trials = json.loads((ROOT / "paired.json").read_text())
    assert len(trials) == 48
    with (ROOT / "application.csv").open() as f:
        arms = [r for r in csv.DictReader(f) if r["study"] == "paired"]
    for arm in arms:
        counts = [0] * 5
        for cutoff, codes, options, response, years in trials:

            def read(i):
                counts[4] += 1
                return years[i]

            action = decide(arm["policy"], cutoff, codes, options, response, read)
            target = [year >= cutoff for year in years]
            if not action:
                counts[3] += 1
            elif [c == codes[0] for c in action] != target:
                counts[2] += 1
            else:
                counts[int(not any(target))] += 1
        assert counts == [
            int(arm[k])
            for k in ("positive", "negative_or_empty", "wrong", "held", "reads")
        ]
        print(arm["policy"], counts)


if __name__ == "__main__":
    main()
