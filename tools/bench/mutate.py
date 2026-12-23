"""mutate.py <project> [n]: does the project's own suite notice small faults? Prints killed/total. Seeded, so runs compare."""
import ast, concurrent.futures as cf, copy, os, random, shutil, subprocess, sys, tempfile
from pathlib import Path
P = Path(sys.argv[1]).resolve(); K = int(sys.argv[2]) if len(sys.argv) > 2 else 40
SWAP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.FloorDiv: ast.Mult, ast.Mod: ast.Mult, ast.And: ast.Or, ast.Or: ast.And}
def sites(tree):
    for i, n in enumerate(ast.walk(tree)):
        if isinstance(n, ast.Compare) and type(n.ops[0]) in SWAP: yield i, "cmp"
        elif isinstance(n, (ast.BinOp, ast.BoolOp)) and type(n.op) in SWAP: yield i, "op"
        elif isinstance(n, ast.Constant) and type(n.value) is int: yield i, "int"
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not): yield i, "not"
def apply(tree, i, kind):
    n = list(ast.walk(tree))[i]
    if kind == "cmp": n.ops[0] = SWAP[type(n.ops[0])]()
    elif kind == "op": n.op = SWAP[type(n.op)]()
    elif kind == "int": n.value += 1
    else: n.op = ast.UAdd(); n.operand = ast.Call(ast.Name("bool", ast.Load()), [n.operand], [])
    return ast.unparse(ast.fix_missing_locations(tree))
ENV = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
def tests(d): return subprocess.run(["uv", "run", "pytest", "-x", "-q", "-p", "no:cacheprovider"], cwd=d, env=ENV, capture_output=True, text=True, timeout=120)
src = sorted(p for p in P.rglob("*.py") if not any(x in p.parts for x in (".venv", "tests", "test", ".git", "build")) and not p.name.startswith("test_"))
if __name__ == "__main__":
    allm = [(p, i, k) for p in src for i, k in sites(ast.parse(p.read_text()))]
    random.Random(7).shuffle(allm); pick = allm[:K]
    def one(m):
        p, i, k = m; d = Path(tempfile.mkdtemp(prefix="mut-")) / "p"
        shutil.copytree(P, d, ignore=shutil.ignore_patterns(".venv", ".git", "__pycache__", ".pytest_cache", ".ruff_cache"))
        t = ast.parse(p.read_text()); (d / p.relative_to(P)).write_text(apply(t, i, k))
        try: ok = tests(d).returncode != 0
        except subprocess.TimeoutExpired: ok = True
        shutil.rmtree(d.parent); return ok, f"{p.relative_to(P)}#{i}:{k}"
    base = tests(P)
    if base.returncode: print("suite fails or is missing:", base.stdout[-300:], base.stderr[-200:]); sys.exit(1)
    with cf.ThreadPoolExecutor(8) as ex: r = list(ex.map(one, pick))
    print(f"{sum(k for k, _ in r)}/{len(r)} killed of {len(allm)} sites; survived:", [n for k, n in r if not k])
