import ast
import math
import operator as op

OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}

SAFE_NAMES = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sqrt": math.sqrt,
    "log": math.log,
    "log10": math.log10,
    "log2": math.log2,
    "exp": math.exp,
    "fabs": math.fabs,
    "floor": math.floor,
    "ceil": math.ceil,
}


def eval_expr(expr: str):
    node = ast.parse(expr, mode="eval").body
    return _eval(node)


def _eval(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric constants are allowed")
    if isinstance(node, ast.Name):
        if node.id in SAFE_NAMES and not callable(SAFE_NAMES[node.id]):
            return SAFE_NAMES[node.id]
        raise ValueError(f"Unknown name: {node.id}")
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        func = SAFE_NAMES.get(node.func.id)
        if func is None or not callable(func):
            raise ValueError(f"Unknown function: {node.func.id}")
        args = [_eval(arg) for arg in node.args]
        return func(*args)
    raise ValueError("Unsupported expression")


def main():
    print("Simple Calculator. Type 'quit' to exit.")
    while True:
        expr = input("calc> ").strip()
        if not expr:
            continue
        if expr.lower() in {"q", "quit", "exit"}:
            break
        try:
            result = eval_expr(expr)
            print(result)
        except Exception as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    main()
