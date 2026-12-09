"""Recheck every calculation shown in Chapter 1, so none depends on hand arithmetic.

content.json lists each calculation that appears in the reading, examples, slides and quiz
under "checks" as [expression, value]. This script evaluates each expression and compares.
Run:  python3 check_values.py      (exits with an error if a value does not match)
"""
import ast, json, operator as op, sys
from pathlib import Path

OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv, ast.USub: op.neg, ast.UAdd: op.pos}
def ev(node):
    if isinstance(node, ast.Expression): return ev(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return node.value
    if isinstance(node, ast.BinOp): return OPS[type(node.op)](ev(node.left), ev(node.right))
    if isinstance(node, ast.UnaryOp): return OPS[type(node.op)](ev(node.operand))
    raise ValueError("only numbers and + - * / are allowed")

c = json.loads((Path(__file__).resolve().parent / "content.json").read_text())
bad = 0
for expr, want in c["checks"]:
    got = ev(ast.parse(expr, mode="eval"))
    ok = abs(got - want) <= 1e-9 * max(1.0, abs(want))
    bad += not ok
    print(f"  {expr:18s} = {got:<14.10g} shown as {want}  {'ok' if ok else 'MISMATCH'}")
print(f"{len(c['checks'])} calculations checked, {bad} mismatch(es)")
sys.exit(1 if bad else 0)
