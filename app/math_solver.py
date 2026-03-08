"""Simple AI-style maths solver without external dependencies."""

from __future__ import annotations

import ast
import math
import re
from dataclasses import dataclass
from typing import Any


@dataclass
class SolveResult:
    operation: str
    input_text: str
    output: Any


ALLOWED_AST_NODES = (
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Pow,
    ast.USub,
    ast.UAdd,
    ast.Constant,
    ast.Name,
    ast.Load,
)


def safe_eval(expression: str, x_value: float | None = None) -> float:
    tree = ast.parse(expression, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_AST_NODES):
            raise ValueError("Unsupported expression")
        if isinstance(node, ast.Name) and node.id != "x":
            raise ValueError("Only variable x is supported")

    compiled = compile(tree, "<expr>", "eval")
    local_vars = {"x": x_value} if x_value is not None else {}
    return float(eval(compiled, {"__builtins__": {}}, local_vars))


def _poly_coefficients(expr: str) -> tuple[float, float, float]:
    c = safe_eval(expr, 0)
    f1 = safe_eval(expr, 1)
    f2 = safe_eval(expr, 2)
    a = (f2 - 2 * f1 + c) / 2
    b = f1 - a - c
    return a, b, c


def _solve_polynomial(expr: str) -> list[float]:
    a, b, c = _poly_coefficients(expr)
    if abs(a) < 1e-12:
        if abs(b) < 1e-12:
            return []
        return [round(-c / b, 10)]

    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    if abs(disc) < 1e-12:
        return [round(-b / (2 * a), 10)]
    root_disc = math.sqrt(disc)
    roots = sorted([(-b - root_disc) / (2 * a), (-b + root_disc) / (2 * a)])
    return [round(r, 10) for r in roots]


def _parse_polynomial_terms(expr: str) -> dict[int, float]:
    normalized = expr.replace("-", "+-").replace(" ", "")
    terms: dict[int, float] = {}
    for raw in normalized.split("+"):
        if not raw:
            continue
        if "x**" in raw:
            coeff, power = raw.split("x**")
            degree = int(power)
            if coeff in {"", "+"}:
                c = 1.0
            elif coeff == "-":
                c = -1.0
            elif coeff.endswith("*"):
                c = float(coeff[:-1])
            else:
                c = float(coeff)
        elif "x" in raw:
            degree = 1
            coeff = raw.replace("x", "")
            if coeff in {"", "+"}:
                c = 1.0
            elif coeff == "-":
                c = -1.0
            elif coeff.endswith("*"):
                c = float(coeff[:-1])
            else:
                c = float(coeff)
        else:
            degree = 0
            c = float(raw)
        terms[degree] = terms.get(degree, 0.0) + c
    return terms


def _differentiate(expr: str) -> str:
    terms = _parse_polynomial_terms(expr)
    out: list[str] = []
    for degree in sorted(terms.keys(), reverse=True):
        coeff = terms[degree]
        if degree == 0:
            continue
        new_coeff = coeff * degree
        new_degree = degree - 1
        if new_degree == 0:
            term = f"{new_coeff:g}"
        elif new_degree == 1:
            term = f"{new_coeff:g}*x"
        else:
            term = f"{new_coeff:g}*x**{new_degree}"
        out.append(term)
    return " + ".join(out) if out else "0"


def _integrate(expr: str) -> str:
    terms = _parse_polynomial_terms(expr)
    out: list[str] = []
    for degree in sorted(terms.keys(), reverse=True):
        coeff = terms[degree]
        new_degree = degree + 1
        new_coeff = coeff / new_degree
        if new_degree == 1:
            term = f"{new_coeff:g}*x"
        else:
            if abs(new_coeff - 1.0) < 1e-12:
                term = f"x**{new_degree}"
            elif abs(new_coeff + 1.0) < 1e-12:
                term = f"-x**{new_degree}"
            else:
                term = f"{new_coeff:g}*x**{new_degree}"
        out.append(term)
    return " + ".join(out) + " + C"


def solve_math_query(query: str) -> SolveResult:
    original = query.strip()
    normalized = original.lower()

    if normalized.startswith("solve "):
        equation = original[6:].strip()
        if "=" in equation:
            left, right = equation.split("=", 1)
            expr = f"({left})-({right})"
        else:
            expr = equation
        return SolveResult("solve", original, _solve_polynomial(expr))

    match = re.match(
        r"^differentiate\s+(.+?)(?:\s+with respect to\s+x)?$",
        normalized,
    )
    if match:
        return SolveResult("differentiate", original, _differentiate(match.group(1)))

    match = re.match(
        r"^integrate\s+(.+?)(?:\s+with respect to\s+x)?$",
        normalized,
    )
    if match:
        return SolveResult("integrate", original, _integrate(match.group(1)))

    return SolveResult("simplify", original, safe_eval(original))


def format_result(result: SolveResult) -> str:
    return f"[{result.operation}] {result.input_text} -> {result.output}"


if __name__ == "__main__":
    print("AI Maths Solver (type 'exit' to quit)")
    while True:
        user_input = input("> ").strip()
        if user_input.lower() in {"exit", "quit"}:
            break
        try:
            solved = solve_math_query(user_input)
            print(format_result(solved))
        except Exception as exc:
            print(f"Could not solve that query: {exc}")
