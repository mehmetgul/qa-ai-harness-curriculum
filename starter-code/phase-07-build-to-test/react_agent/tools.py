"""Layer 1 — Tools. A tiny registry the agent can call by name.

Each tool is `name + a callable(str) -> str`. Two rules make the ReAct loop robust:
  * a tool NEVER raises — bad arguments come back as an `Error: ...` string;
  * an unknown tool name also comes back as an `Error: ...` string.
That "capture errors as data" contract is what lets `agent.run` keep looping instead of
crashing on the first malformed action (the #1 ReAct beginner bug).

`calculator` evaluates a *safe* arithmetic expression via `ast` (no `eval`, no builtins).
`search` returns a canned fact from a dict — deterministic and keyless.
"""
from __future__ import annotations

import ast
import operator
from typing import Callable, Dict

# --- calculator: a safe arithmetic evaluator (no eval / no builtins) -----------------

_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.USub: operator.neg, ast.UAdd: operator.pos}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        return _BIN_OPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError("unsupported expression")


def calculator(expr: str) -> str:
    """Evaluate a safe arithmetic expression, e.g. `calculator[6*7]` -> "42"."""
    try:
        tree = ast.parse(expr.strip(), mode="eval")
        result = _eval_node(tree.body)
    except Exception as e:  # bad args are DATA, never an exception out of the tool
        return f"Error: {type(e).__name__}: {e}"
    # render 42.0 as "42" so substring end-state checks stay clean
    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return str(result)


# --- search: canned facts, deterministic + keyless -----------------------------------

SEARCH_FACTS: Dict[str, str] = {
    "capital of france": "Paris",
    "capital of japan": "Tokyo",
    "year python was created": "1991",
    "speed of light": "299792458 m/s",
}


def search(query: str) -> str:
    """Return a canned fact whose key is a substring of the query, else an Error string."""
    key = query.strip().lower()
    for fact_key, value in SEARCH_FACTS.items():
        if fact_key in key or key in fact_key:
            return value
    return f"Error: no search result for {query!r}"


# --- registry ------------------------------------------------------------------------

class Tool:
    def __init__(self, name: str, fn: Callable[[str], str], description: str = ""):
        self.name = name
        self.fn = fn
        self.description = description

    def __call__(self, args: str) -> str:
        try:
            return self.fn(args)
        except Exception as e:  # defense in depth — a tool must not blow up the loop
            return f"Error: {type(e).__name__}: {e}"


TOOLS: Dict[str, Tool] = {
    t.name: t for t in [
        Tool("calculator", calculator,
             "Evaluate a safe arithmetic expression, e.g. calculator[6*7]"),
        Tool("search", search,
             "Look up a canned fact, e.g. search[capital of France]"),
    ]
}


def run_tool(name: str, args: str) -> str:
    """Dispatch `name` with `args`. Unknown tool -> Error string (captured, not raised)."""
    tool = TOOLS.get(name)
    if tool is None:
        return f"Error: unknown tool {name!r}"
    return tool(args)
