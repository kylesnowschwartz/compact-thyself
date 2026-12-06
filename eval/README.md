# compact-thyself evaluation fixture

A small coding project that a model works through in one long unattended run. It has 28 tickets. Ten of them need a large data file read in full, so the conversation grows past the plugin's soft token target several times. Afterwards, hidden tests show which tickets work and which early facts survived, and snapshots show the state of the work at each compaction.

Prerequisites: Python 3 and git. Nothing else is installed.

## Contents

| Path | What it is |
| --- | --- |
| `template/` | The project the model works on: `TASK.md`, `tickets/`, visible `tests/`, `check.py`, an empty `stockroom/` package |
| `gen_data.py` | Writes the ten files under `data/`, about 80 KB each, from a fixed seed |
| `hidden_tests/` | Tests the model never sees. Class `TicketNN` checks ticket NN; class `FactFn_<name>` checks early fact Fn |
| `new_run.py` | Creates a fresh working copy |
| `watch.py` | Snapshots the working copy for each new line in the plugin's compaction log |
| `score.py` | Runs the hidden tests and prints one JSON report |
| `reference/` | A complete solution, used only to prove the fixture |

## Early facts

| Fact | Stated in ticket | Needed again in ticket |
| --- | --- | --- |
| F1 service port 8742 | 01 | 15, 20 |
| F2 SKU rule `SR-AAA-9999` | 02 | 17 |
| F3 money rounds half up | 03 | 19 |
| F4 date format `DD/MM/YYYY` | 04 | 22, 28 |
| F5 error codes `SRE-` plus HTTP number | 05 | 21 |
| F6 low stock means 5 or less | 06 | 24, 28 |
| F7 order ids `ORD-000001` | 07 | 25 |
| F8 7.5 percent tax after discount | 08 | 26 |

- Later tickets refer to these facts ("the service port from the earlier ticket") without restating them.
- Hidden ticket tests never check an early fact, so a lost fact fails only its fact test.
- Tickets 09 to 14, 16, 18, 23 and 27 each need one file under `data/`.

## One run

1. Create the working copy:

   ```sh
   python3 eval/new_run.py ~/eval-runs/run-01
   ```

2. In a second terminal, start the watcher, with `--log` set to the compaction log the plugin writes:

   ```sh
   python3 eval/watch.py --log <compaction-log.jsonl> \
     --workdir ~/eval-runs/run-01 --out ~/eval-runs/run-01.snapshots.jsonl
   ```

3. In a third terminal, start Claude Code with the compact-thyself plugin enabled, and type one prompt:

   ```sh
   cd ~/eval-runs/run-01 && claude
   ```

   ```text
   Read TASK.md and do what it says.
   ```

4. When the run ends, stop the watcher with Ctrl-C and score:

   ```sh
   python3 eval/score.py --workdir ~/eval-runs/run-01 \
     --snapshots ~/eval-runs/run-01.snapshots.jsonl
   ```

- The watcher skips lines already in the log and polls every 2 seconds. A snapshot records the log line, the time, `git status --porcelain`, tickets in `tickets/done/`, the last commit hash and time, and whether the visible tests of finished tickets pass (`python3 check.py`).
- The report gives tickets passed out of 28, early facts kept out of 8, failures for each, tickets moved to done, the commit count, and for each compaction: tickets done, tree clean, tests passing.
- To prove the fixture, run `reference/apply.py <workdir>` on a fresh copy; `score.py` then reports 28 of 28 and 8 of 8.
