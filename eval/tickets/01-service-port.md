# 01: Service port

Create `stockroom/config.py`.

- The stockroom service listens on port **8742** by default. Store it as `DEFAULT_PORT = 8742`.
- Add `get_port(env)`. `env` is a dict such as `os.environ`. If `env` has a non-empty `STOCKROOM_PORT`, return it as an `int`. Otherwise return `DEFAULT_PORT`.
