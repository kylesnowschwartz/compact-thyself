from stockroom.config import get_port


class ServerConfig:
    def __init__(self, host, port):
        self.host = host
        self.port = port

    @classmethod
    def from_env(cls, env):
        return cls(env.get("STOCKROOM_HOST", "127.0.0.1"), get_port(env))

    def url(self):
        return f"http://{self.host}:{self.port}"
