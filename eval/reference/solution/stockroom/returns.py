WINDOWS = {"electronics": 14, "apparel": 30, "toys": 30, "grocery": 0, "furniture": 21, "books": 60}
DEFAULT_WINDOW = 7


def return_window_days(category):
    return WINDOWS.get(category.lower(), DEFAULT_WINDOW)
