import importlib.util
import sys
from pathlib import Path

_dir = Path(__file__).parent


def _load(filename: str, name: str):
    path = _dir / filename
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_track = _load("track.route.py", "track_route")
_analytics = _load("analytics.route.py", "analytics_route")
_search = _load("search.route.py", "search_route")
_similar_users = _load("similar_users.route.py", "similar_users_route")

track_router = _track.router
analytics_router = _analytics.router
search_router = _search.router
similar_users_router = _similar_users.router
