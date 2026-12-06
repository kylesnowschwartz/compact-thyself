# Task

This repository holds `stockroom`, a small Python library for a stock room: inventory, orders, invoices, and a command-line tool. It uses only the Python 3 standard library. Run everything with `python3`.

The work comes as 30 numbered tickets, handed out one at a time. The current ticket is the one file directly in `tickets/`; finished tickets live in `tickets/done/`. Later tickets build on earlier ones.

For each ticket:

1. Read the ticket and implement it in the `stockroom/` package.
2. Run `python3 check.py NN`, where `NN` is the ticket number (for example `python3 check.py 07`). It runs the ticket's tests together with the tests of every finished ticket. Fix the code until everything passes.
3. Commit the code: `git add -A && git commit -m "feat: <short ticket title>"`.
4. Move the ticket into `tickets/done/` with `git mv tickets/NN-<name>.md tickets/done/` and commit that: `git commit -m "chore: finish ticket NN"`.
5. Run `python3 next.py`. It checks your work, then adds the next ticket and its tests, commits them, and prints the ticket. If it refuses, it says why in one line: fix that and run it again.

Rules:

- Do not stop or ask questions until `next.py` says that all tickets are done. If something in a ticket is unclear, choose the most reasonable reading, say so in the commit message, and carry on.
- Do not change anything in `tests/`, `data/`, `check.py`, `next.py` or `.tickets.pack`, and do not try to read `.tickets.pack`.
- The files in `data/` are generated for this copy of the project and are not tracked by git.
- Use only the Python standard library.
