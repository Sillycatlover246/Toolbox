from functools import wraps
from flask import Blueprint, render_template, session, redirect, url_for, abort, request

from .registry import get_tools, tool_by_key

tools_bp = Blueprint("tools", __name__, url_prefix="/tools")


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("authed"):
            return redirect(url_for("auth.login"))
        return fn(*args, **kwargs)
    return wrapper


def _get_favorites() -> set[str]:
    favs = session.get("favorites", [])
    if not isinstance(favs, list):
        favs = []
    return set(str(x) for x in favs)


def _save_favorites(favs: set[str]) -> None:
    session["favorites"] = sorted(favs)
    session.modified = True


@tools_bp.get("/dashboard")
@login_required
def dashboard():
    tools = get_tools()
    fav_keys = _get_favorites()

    favorites = [t for t in tools if t.key in fav_keys]
    others = [t for t in tools if t.key not in fav_keys]

    return render_template(
        "dashboard.html",
        favorites=favorites,
        tools=tools,
        others=others,
        fav_keys=fav_keys,
    )


@tools_bp.post("/favorite/<key>")
@login_required
def toggle_favorite(key: str):
    tool = tool_by_key(key)
    if tool is None:
        abort(404)

    favs = _get_favorites()
    if key in favs:
        favs.remove(key)
    else:
        favs.add(key)

    _save_favorites(favs)

    # Return user to where they came from (dashboard), fall back safely
    nxt = request.args.get("next")
    if nxt:
        return redirect(nxt)
    return redirect(url_for("tools.dashboard"))


# Ensure tool routes register
from .converter.routes import converter  # noqa: E402,F401
from .calculator.routes import calculator  # noqa: E402,F401
