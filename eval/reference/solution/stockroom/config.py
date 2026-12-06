DEFAULT_PORT = 8742


def get_port(env):
    value = env.get("STOCKROOM_PORT")
    return int(value) if value else DEFAULT_PORT
