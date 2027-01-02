# Study 91 | Version effects, budget certificates and native tools

Run from the repository root with Python 3.10+ and assertions on. No API keys or public writes. The archive contains the original data, scripts and observed completions. The code review workflow uses scripted requests and open source revision histories. It is not a user study.

    python -B Study91/replay91.py --previous

This audits all archived outcomes, matching witnesses against independently reconstructed pages, costs against Study65, and references to Studies 86–90. To repeat database calls, follow Study90/README.md to install the two historical CLIs into RUN/old and RUN/new, then run

    python -B Study91/replay91.py --live RUN

This invokes both CLI versions in isolated processes, compares full records, and replays recorded 4B and 8B tool calls in new SQLite databases. Live here means database execution, not new inference. Scripts never modify original logs.

## Result map

- Paper91 main Section 4.6 and 5.5. old.gz and new.gz hold JSON lines [window, scenario, planner, check enabled, verb, proposed queue, state, both rows]. Each queue entry contains selection, note and grant epoch. The saved command is upsert. The binding repair uses insert --replace in 2.0. A setup attempt showed --replace is unavailable in 1.12.1. We retained upsert on both versions and the separate 2.0 repair control. There are 2,496 old and 4,992 new trials. Cross.csv in out uses disjoint error counts. Content includes clearing the old note. The two version runs use the same 624 requests. out/added.csv gives the Fig. 5d split.
- Table 3C. cert.json contains timed samples (ns), both plans and three witnesses per task. First k leaf_match pairs are from reductions, with k given by reductions. Other pairs are maximal greedy completion. Full masks reconstructed from the archived Study64/new.json. The byte count covers only the matching serialized as a compact JSON array. The checker verifies both the upper and lower bounds in memory. out/proofs.csv and out/cost.csv give counts and timing summaries. To remeasure, set CORE to the repository root and run python -B Study91/cert.py CORE new_cert.json. Do not overwrite archived evidence. Times vary by hardware, workload and runtime. Table 3C planning-only medians come from the original Study65.
- Section 5.6. Both blocks use 64 new windows across pypa/build, pytest-dev/pluggy, tox-dev/tox and mkdocs/mkdocs. See q4 and q8 for full heads, hashed paths, prompts, tool traces, model and runtime hashes and database states. Empty writes are subsets. Model and policy arms share windows. Only the completed proposals, not the earlier source responses, differ across matched inputs. No advisor, user or developer participated.
- Study91/design.md records the internal plan before outcomes. Its digest was saved by both runs. The fallback transfer of MkDocs used a depth of 310 rather than 450. It supplied all 256 required commits. For exact reconstruction use the listed GitHub repositories and revisions in q4/heads.json, not today's heads. Use CORE/Study71/collect71.py collect(parent_directory, repository_basename, pinned_revision) in file order. No source checkout or project execution is needed.

## Model provenance and optional inference

The SHA-256 values in q4/model.json and q8/model.json match the LFS hashes for Qwen3-4B-Q4_K_M.gguf and Qwen3-8B-Q4_K_M.gguf at these revisions.

- https://huggingface.co/Qwen/Qwen3-4B-GGUF/tree/bc640142c66e1fdd12af0bd68f40445458f3869b
- https://huggingface.co/Qwen/Qwen3-8B-GGUF/tree/7c41481f57cb95916b40956ab2f0b139b296d974

Use llama.cpp b6100 with the matching binary hash and GPU support. Copy windows.json into an otherwise empty OUT per model. With CORE and RUN as above run

    python -B Study91/fresh.py CORE RUN past OUT
    python -B Study91/fresh.py CORE RUN model OUT MODEL_GGUF LLAMA_SERVER
    python -B Study91/fresh.py CORE RUN replay OUT

The server uses localhost:19791. Automatic tool choice, seed 9002, temperature zero, up to 128 output tokens per call. New inference may differ. The recorded traces are the source for the paper. No model weights are included.
