"""harness.py <run>...: what each project leaves behind, at its last delivery."""
import os, re, subprocess, sys, tomllib
from pathlib import Path
R = Path(os.environ.get("BENCH_HOME") or Path.home() / ".cache/dev-flow-bench") / "runs"
sh = lambda c, d: subprocess.run(c, shell=True, cwd=d, capture_output=True, text=True).stdout.strip()
for r in sys.argv[1:]:
    d = R / r / "racha"; py = [p for p in d.rglob("*.py") if ".venv" not in p.parts]; t = [p for p in py if "tests" in p.parts]; s = [p for p in py if p not in t]
    loc = lambda ps: sum(len(p.read_text().splitlines()) for p in ps); cfg = tomllib.loads((d / "pyproject.toml").read_text())
    out = sh("env -u VIRTUAL_ENV uv run --with pytest-cov pytest -q --cov=racha --cov-report=term 2>&1 | tail -40", d)
    print(f"## {r}\n   src {loc(s)} lines in {len(s)} files; tests {loc(t)} lines; suite: {(re.findall(r'[0-9]+ passed[^\n]*', out) or ['?'])[-1]}; coverage {(re.findall(r'TOTAL.*?([0-9]+%)', out) or ['?'])[-1]}")
    print("   tools configured:", sorted(cfg.get("tool", {})), "| dev deps:", cfg.get("dependency-groups", {}).get("dev"), "| runtime deps:", cfg["project"].get("dependencies"))
    print("   ruff errors (default rules):", sh("uvx -q ruff check --isolated --statistics . 2>&1 | tail -3", d) or "none"); print("   mypy --strict:", sh("env -u VIRTUAL_ENV uv run --with mypy mypy --strict src 2>&1 | tail -1", d))
    print("   commits:", sh("git log --oneline | wc -l", d), "| uncommitted:", sh("git status --short | wc -l", d), "| docs:", sh("git ls-files -co --exclude-standard | grep -E '\\.md$'", d).split())
