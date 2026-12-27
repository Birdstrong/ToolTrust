# Frozen files and derived equivalents

| Internal name in lock.json | Public material | Scope |
|---|---|---|
| protocol.md | protocol.md | Verbatim local protocol |
| collect.py | sampling.json, check_design.py | Filtered candidate ranks, prior membership, shuffle and sample |
| block.json | features.json | Four extracted features per retained article |
| crossref.json, fresh.json | sampling.json | Prior membership in the union, no titles or DOI strings |
| multi.py | reconstruct.py, tasks.json | Feature perturbation, simulated account status and inactive inputs |
| held.py | replay.py | Bounded planner |
| confirm.py | replay.py, trace_checks.py, check_design.py | Decisions, paths, reads and interval checks. Source timings are separate. |
| proposals.jsonl | paired.json, papermind.py | Redacted response classes for paired HTTP replay. No original model text. |

The sampling ranks and feature hashes are retrospective derivatives. The nine original hashes are not checksums of these substitutes. The offline application replay does not run external enforcement software or recreate service traffic.
