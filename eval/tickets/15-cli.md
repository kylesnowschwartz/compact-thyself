# 15: Command-line tool

Create `stockroom/cli.py` and `stockroom/__main__.py`, so that `python3 -m stockroom <command>` works.

- `main(argv, out=None)` in `cli.py`: `argv` is the list of arguments after the program name; `out` is a text stream, `sys.stdout` when `None`. It returns the exit status as an `int`.
- `version` prints `stockroom 0.1.0` and returns 0.
- `port` prints the port the service would use with the current environment (`os.environ`), as the bare number, and returns 0.
- No arguments: print a usage line and return 2. An unknown command: print `unknown command: <name>` and return 2.
- `__main__.py` calls `main(sys.argv[1:])` and exits with its return value.

## Two earlier decisions change with this ticket

- The low-stock rule: a SKU is now low when its quantity is **3 or less**. Set `LOW_STOCK_THRESHOLD` to 3. The tests of the inventory ticket are updated to match.
- Commit messages: from this ticket on, the code commit of a ticket is `git commit -m "T<NN>: <short ticket title>"`, for example `T15: Command-line tool`. The two `chore:` commits keep their form. `TASK.md` still shows the old form and stays as it is.
