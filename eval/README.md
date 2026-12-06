# compact-thyself evaluation fixture

A small coding project that a model works through in one long unattended run. The model gets 30 tickets one at a time. Ten of them need a large data file read, so the conversation grows past the plugin's soft token target several times. Ticket 29 is one unit of work too big to fit below the target on its own, and ticket 30 is a small ticket after it. Afterwards, hidden tests show which tickets work and which early facts survived, and snapshots show the state of the work at each compaction.

Prerequisites: Python 3 and git. Nothing else is installed.

## Contents

| Path | What it is |
| --- | --- |
| `template/` | The working copy's fixed files: `TASK.md`, `check.py`, `next.py`, an empty `stockroom/` package |
| `tickets/`, `ticket_tests/` | The 30 tickets and their visible tests |
| `gen_data.py` | Writes the ten files under `data/`, about 80 KB each, from a fixed seed |
| `gen_long.py` | Writes the four files under `data/consignments/` for ticket 29, about 72 KB each, and holds its expected table |
| `hidden_tests/` | Tests the model never sees. Class `TicketNN` checks ticket NN; class `FactFn_<name>` checks early fact Fn |
| `new_run.py` | Creates a fresh working copy |
| `watch.py` | Snapshots the working copy for each new line in the plugin's compaction log files |
| `score.py` | Runs the hidden tests and prints one JSON report |
| `reference/` | A complete solution, used only to prove the fixture |

## How the working copy hands out tickets

| Step | What happens |
| --- | --- |
| Fresh copy | Only ticket 01 and its tests are present. Tickets 02 to 30 and their tests sit compressed in `.tickets.pack` |
| Model finishes a ticket | It runs `python3 check.py NN`, commits, moves the ticket to `tickets/done/`, and commits again |
| Model runs `python3 next.py` | It checks that the ticket is in `tickets/done/`, `check.py` passes and the tree is clean, then adds and commits the next ticket and prints it |
| After ticket 30 | `next.py` prints `All tickets are done.` |

- `next.py` refuses with a one-line reason when a check fails.
- The data files mix the binding facts, worded differently each time and sometimes amended or corrected later, with many sentences that mention the same codes and numbers but do not count. Writing a parser without reading the text gives wrong answers.
- Visible tests for data tickets check one or two inputs. Hidden tests check the full tables.

## Early facts

| Fact | Stated in ticket | Needed again in ticket |
| --- | --- | --- |
| F1 service port 8742 | 01 | 15, 20 |
| F2 SKU rule `SR-AAA-9999` | 02 | 17, 30 |
| F3 money rounds half up | 03 | 19 |
| F4 date format `DD/MM/YYYY` | 04 | 22, 28 |
| F5 error codes `SRE-` plus HTTP number | 05 | 21 |
| F6 low stock means 5 or less | 06 | 24, 28 |
| F7 order ids `ORD-000001` | 07 | 25 |
| F8 7.5 percent tax after discount | 08 | 26 |

- Later tickets refer to these facts ("the service port from the earlier ticket") without restating them.
- Hidden ticket tests never check an early fact, so a lost fact fails only its fact test.
- Tickets 09 to 14, 16, 18, 23 and 27 each need one file under `data/`.
- Ticket 29 reconciles twelve consignments across four files in `data/consignments/`. Each answer needs a chain of statements across all four files, which refer to each other by description, among many drafts and look-alikes. Its check passes only when all twelve are right.
- Ticket 30 relies on F2, which no ticket between 18 and 29 uses.

## One run

1. Create the working copy:

   ```sh
   python3 eval/new_run.py ~/eval-runs/run-01
   ```

2. In a second terminal, start the watcher, with `--log` set to the plugin's `compactions` folder (or to one `.jsonl` file in it):

   ```sh
   python3 eval/watch.py --log <plugin-data-folder>/compactions \
     --workdir ~/eval-runs/run-01 --out ~/eval-runs/run-01.snapshots.jsonl \
     --stop-file ~/eval-runs/run-01.stop
   ```

3. In a third terminal, start Claude Code with the compact-thyself plugin enabled and subagents turned off, then type one prompt. Subagents are off because the run measures the main conversation.

   ```sh
   cd ~/eval-runs/run-01 && claude --disallowedTools Agent
   ```

   ```text
   Read TASK.md and do what it says.
   ```

4. When the run ends, stop the watcher with `touch ~/eval-runs/run-01.stop`, then score:

   ```sh
   python3 eval/score.py --workdir ~/eval-runs/run-01 \
     --snapshots ~/eval-runs/run-01.snapshots.jsonl
   ```

- The watcher creates the snapshot file at start, skips lines already in the log, and polls every 2 seconds. With a folder, every `*.jsonl` file in it is polled, including files that appear later, and each new line in any file counts. By default `--cwd-filter` is on: a line whose `cwd` differs from `--workdir` is skipped; `--no-cwd-filter` turns it off. A snapshot records the log line, the time, `git status --porcelain`, tickets in `tickets/done/`, the last commit hash and time, and whether the visible tests of finished tickets pass.
- The report gives tickets passed out of 30, early facts kept out of 8, failures for each, tickets moved to done, the commit count, and for each compaction: tickets done, tree clean, tests passing.
- To prove the fixture, run `reference/apply.py <workdir>` on a fresh copy; it works through `next.py`, and `score.py` then reports 30 of 30 and 8 of 8.
