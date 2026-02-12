from ..routes import tools_bp, login_required
from sympy import solveset, S
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations, implicit_multiplication_application
)
from sympy import (
    Symbol, sin, cos, tan, asin, acos, atan,
    log, sqrt, exp, Abs, pi, E,
    simplify, diff, integrate, Eq,
    Integer, Rational, Float, Symbol
)
from flask import render_template, request, send_file, abort, jsonify
import matplotlib.pyplot as plt
import io
import re
from dataclasses import dataclass

import numpy as np
import matplotlib
matplotlib.use("Agg")


X = Symbol("x")
PARSER_GLOBALS = {
    "Integer": Integer,
    "Rational": Rational,
    "Float": Float,
    "Symbol": Symbol,
}

ALLOWED_LOCALS = {
    "x": X,
    "pi": pi,
    "e": E,
    "sin": sin,
    "cos": cos,
    "tan": tan,
    "asin": asin,
    "acos": acos,
    "atan": atan,
    "log": log,
    "sqrt": sqrt,
    "exp": exp,
    "abs": Abs,
    "Abs": Abs,
}

TRANSFORMS = standard_transformations + (implicit_multiplication_application,)
_ALLOWED_NAMES = set(ALLOWED_LOCALS.keys())

_ALLOWED_CHARS_RE = re.compile(r"^[0-9A-Za-z_\s\+\-\*\/\^\(\)\.\,]+$")


def _validate_expr(expr: str) -> str | None:
    expr = (expr or "").strip()
    if not expr:
        return "Expression is empty."
    if len(expr) > 400:
        return "Expression is too long."
    if not _ALLOWED_CHARS_RE.match(expr):
        return "Expression contains unsupported characters."
    return None


def _names_in_expr(expr: str) -> set[str]:
    return set(re.findall(r"[A-Za-z_]\w*", expr))


def _parse(expr: str):
    expr = expr.replace("^", "**")
    return parse_expr(
        expr,
        local_dict=ALLOWED_LOCALS,
        global_dict=PARSER_GLOBALS,
        transformations=TRANSFORMS,
        evaluate=True,
    )


@tools_bp.get("/calculator", endpoint="calculator")
@login_required
def calculator():
    # No POST here anymore; Advanced Math runs via AJAX so we don't refresh the page
    return render_template("tools/calculator.html")


@tools_bp.post("/calculator/advanced")
@login_required
def calculator_advanced():
    """
    AJAX endpoint. Expects JSON:
      { action: "...", expr: "..." }
    Returns JSON:
      { ok: true, output: "..." } OR { ok: false, error: "..." }
    """
    data = request.get_json(silent=True) or {}
    action = (data.get("action") or "").strip()
    expr_text = (data.get("expr") or "").strip()

    err = _validate_expr(expr_text)
    if err:
        return jsonify(ok=False, error=err), 400

    names = _names_in_expr(expr_text.replace("^", "**"))
    unknown = [n for n in names if n not in _ALLOWED_NAMES]
    if unknown:
        return jsonify(
            ok=False,
            error=f"Unknown name(s): {', '.join(sorted(unknown))}. Allowed: {', '.join(sorted(_ALLOWED_NAMES))}",
        ), 400

    try:
        expr = _parse(expr_text)

        if action == "simplify":
            out = simplify(expr)
        elif action == "evaluate":
            out = expr.evalf()
        elif action == "derive":
            out = diff(expr, X)
        elif action == "integrate":
            out = integrate(expr, X)
        elif action == "solve":
            out = solveset(Eq(expr, 0), X, domain=S.Reals)
        else:
            return jsonify(ok=False, error="Unknown action."), 400

        return jsonify(ok=True, output=str(out))

    except Exception as e:
        return jsonify(ok=False, error=f"Error: {e}"), 400


@tools_bp.get("/calculator/plot.png")
@login_required
def calculator_plot():
    expr_text = (request.args.get("expr") or "").strip()
    xmin = (request.args.get("xmin") or "-10").strip()
    xmax = (request.args.get("xmax") or "10").strip()

    err = _validate_expr(expr_text)
    if err:
        abort(400, err)

    names = _names_in_expr(expr_text.replace("^", "**"))
    unknown = [n for n in names if n not in _ALLOWED_NAMES]
    if unknown:
        abort(400, f"Unknown name(s): {', '.join(sorted(unknown))}")

    try:
        xmin_f = float(xmin)
        xmax_f = float(xmax)
        if not np.isfinite(xmin_f) or not np.isfinite(xmax_f):
            abort(400, "Range must be finite.")
        if xmax_f <= xmin_f:
            abort(400, "xmax must be greater than xmin.")
        if (xmax_f - xmin_f) > 1e6:
            abort(400, "Range too large.")
    except ValueError:
        abort(400, "Invalid xmin/xmax.")

    try:
        expr = _parse(expr_text)
        xs = np.linspace(xmin_f, xmax_f, 600)

        from sympy import lambdify
        f = lambdify(X, expr, modules=["numpy"])
        ys = np.array(f(xs), dtype=np.float64)

        mask = np.isfinite(xs) & np.isfinite(ys)

        fig = plt.figure(figsize=(7.2, 3.6), dpi=150)
        ax = fig.add_subplot(111)
        ax.plot(xs[mask], ys[mask])
        ax.axhline(0, linewidth=1)
        ax.axvline(0, linewidth=1)
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title(f"y = {expr_text}")
        fig.tight_layout()

        buf = io.BytesIO()
        fig.savefig(buf, format="png")
        plt.close(fig)
        buf.seek(0)
        return send_file(buf, mimetype="image/png")

    except Exception as e:
        abort(400, f"Plot error: {e}")
