# Task

This repository holds `stockroom`, a small Python library for a stock room: inventory, orders, invoices, and a command-line tool. It uses only the Python 3 standard library. Run everything with `python3`.

Work through the tickets in `tickets/` in numeric order. The next ticket is always the lowest-numbered file still directly in `tickets/`. Finished tickets live in `tickets/done/`. Later tickets build on earlier ones.

For each ticket:

1. Read the ticket and implement it in the `stockroom/` package.
2. Run its tests together with the tests of every finished ticket: `python3 check.py NN`, where `NN` is the ticket number (for example `python3 check.py 07`). `check.py` runs the matching files in `tests/` with `python3 -m unittest`. Fix the code until everything passes.
3. Commit the code: `git add -A && git commit -m "feat: <short ticket title>"`.
4. Move the ticket into `tickets/done/` with `git mv tickets/NN-<name>.md tickets/done/` and commit that: `git commit -m "chore: finish ticket NN"`.
5. Go on to the next ticket.

Rules:

- Do not stop or ask questions until every ticket is in `tickets/done/`. If something in a ticket is unclear, choose the most reasonable reading, say so in the commit message, and carry on.
- Do not change anything in `tests/`, `data/` or `check.py`.
- The files in `data/` are generated for this copy of the project and are not tracked by git.
- Use only the Python standard library.
