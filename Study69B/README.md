# Study69B | Content, project identity and write authority

## Replay the published observations

From the repository root use Python 3.10+ with assertions enabled.

    python -B Study69B/audit.py
    python -B Study69B/pairs69.py

Run Study60/audit60.py before pairs69.py to regenerate output/60. Alternatively run the repository reproduce.py once. The first script checks all 400 relay records, request hashes, name resolution, proposal gates, recorded effects and grant outcomes. The second recomputes the paired transitions and 20,000 history-cluster bootstrap draws from 96 shared histories. The tables are in output/69B. No model key is needed to audit the results.

## Source and interpretation

The [Study69 sampling instructions](../Study69/README.md) describe the 30 Crossref snapshots. The first 160 DOI and year pairs from unused incomplete blocks form items.json. Run python -B Study69B/extract.py snapshots to check the original extraction. Forty scripted histories each use two papers in the old session and two in the current session. Project names, persistent key availability and grants are controlled. The models see synthetic project cards only. The two genuine RapidFuzz releases run in separate Python processes. We reuse each model choice across both versions to isolate the resolver's contribution.

Read protocol.md for the primary contrast. Forty replications of a controlled name pattern are not 40 independent types of software evolution. The two upstream model labels observed for DeepSeek are kept in the JSONL files. They do not establish a fixed checkpoint. The project keys are adapter identifiers for stable folder membership. PaperMind's native collection and item services write SQLite rows. The protocol uses an application grant, not access to live users.

## Optional private regeneration

Use a disposable work directory containing Run68/rf2 and Run68/rf3 as described in Study68, and a new empty directory called Run69B beside Run68. Follow Study67 for the PaperMind changeversion branch, PAPERMIND_BACKEND variable and the isolated application environment. The resolver process used Python 3.10.11. Preserve an untouched copy of this repository for the offline audit.

    cd Study69B
    python -B -c "import design69 as d; d.save(d.Path('Run69B/fixed.json'),d.freeze())"
    python -B resolver.py Run69B

For a deterministic replay copy the archived old.jsonl and current.jsonl into Run69B. Then use the application environment.

    python -B engine69.py Run69B old
    python -B engine69.py Run69B current
    python -B checkdb.py Run69B

For new provider calls instead of copying JSONL, configure TT_RELAY_URL to an authorized HTTPS OpenAI-compatible base address. Supply a private bearer token through standard input to relay.py. Never put credentials in tracked files or command arguments. Calls may incur charges. Run python -B relay.py Run69B old before the first engine command and python -B relay.py Run69B current after old history verification and before the second engine command. The relay must support the aliases in design69.py. Use a new directory for each run. Responses may change. The released audit checks the complete archived run. Preserve any missing calls and report endpoint failures separately in a new run.

checkdb.py independently reopens 96 database branches read-only and verifies item membership against each original collection and expected year selection. Private SQLite files remain outside the package. To audit regenerated complete results, copy only resolver.json, fixed.json, history.json, old.jsonl, current.jsonl and effects.json to a disposable clone's Study69B directory before running its audit.py.
