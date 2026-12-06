# 20: Server configuration

Create `stockroom/server.py` with a class `ServerConfig`.

- `ServerConfig(host, port)` stores `host` and `port`.
- `ServerConfig.from_env(env)` (a class method) builds one from a dict like `os.environ`: host from `STOCKROOM_HOST`, default `127.0.0.1`; port from `STOCKROOM_PORT`, default the service port from the earlier ticket.
- `url()` returns `http://<host>:<port>`.
