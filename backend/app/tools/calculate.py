"""Tool: Deterministic mathematical calculations (CAGR, growth rates %, deltas, ratios)."""
import ast
import operator
import math
from typing import Any

# Safe operators whitelist
_SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _safe_eval(node: ast.AST) -> float | int:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    elif isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _SAFE_OPERATORS:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        left = _safe_eval(node.left)
        right = _safe_eval(node.right)
        return _SAFE_OPERATORS[op_type](left, right)
    elif isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _SAFE_OPERATORS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        operand = _safe_eval(node.operand)
        return _SAFE_OPERATORS[op_type](operand)
    elif isinstance(node, ast.Call):
        # Allow safe math functions like round(), abs(), sqrt(), pow()
        func_name = getattr(node.func, "id", None)
        args = [_safe_eval(arg) for arg in node.args]
        if func_name == "round":
            return round(*args)
        elif func_name == "abs":
            return abs(args[0])
        elif func_name == "sqrt":
            return math.sqrt(args[0])
        elif func_name == "pow":
            return math.pow(args[0], args[1])
        raise ValueError(f"Unsupported function call: {func_name}")
    else:
        raise ValueError(f"Invalid math expression syntax: {type(node).__name__}")


def calculate(
    expression: str,
    description: str = "",
) -> dict[str, Any]:
    """
    Evaluates a mathematical expression deterministically to prevent numerical hallucinations.

    Examples:
        - Growth percentage: '((9.5 - 5.9) / 5.9) * 100'
        - CAGR: '((100 / 50) ** (1 / 5) - 1) * 100'
        - Ratio: 'round(7.2 / 5.4, 2)'

    Args:
        expression: The mathematical expression string to calculate.
        description: Description of what this calculation represents (e.g. 'Capex growth 2021 to 2024').

    Returns:
        Dict with expression, computed result, and description.
    """
    clean_expr = expression.strip()
    try:
        parsed = ast.parse(clean_expr, mode="eval")
        result = _safe_eval(parsed.body)
        formatted_result = round(result, 4) if isinstance(result, float) else result
        return {
            "success": True,
            "expression": clean_expr,
            "result": formatted_result,
            "description": description,
        }
    except Exception as e:
        return {
            "success": False,
            "expression": clean_expr,
            "error": str(e),
            "description": description,
        }
