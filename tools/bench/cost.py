"""cost.py <run id | jsonl>...: list-price cost per session from the transcripts, sub-agents included."""
import json, os, re, sys
from pathlib import Path
P = {"opus": (4, 20, .2, 5, 8), "sonnet": (3, 15, .3, 3.75, 6)}  # in, out, cache read, 5m write, 1h write, $/MTok
def one(f):
    seen = {}
    for l in open(f):
        try: m = json.loads(l)
        except ValueError: continue
        if m.get("type") == "assistant" and (m["message"].get("usage")): seen[m["message"]["id"]] = (m["message"]["model"], m["message"]["usage"], m["timestamp"])
    c, t = 0.0, dict(out=0, cr=0, cw=0, turns=len(seen))
    for model, u, _ in seen.values():
        p = P["sonnet" if "sonnet" in model else "opus"]; cc = u.get("cache_creation") or {}; h = cc.get("ephemeral_1h_input_tokens", 0); w = u.get("cache_creation_input_tokens", 0)
        c += (u["input_tokens"] * p[0] + u["output_tokens"] * p[1] + u.get("cache_read_input_tokens", 0) * p[2] + (w - h) * p[3] + h * p[4]) / 1e6
        t["out"] += u["output_tokens"]; t["cr"] += u.get("cache_read_input_tokens", 0); t["cw"] += w
    ts = [x[2] for x in seen.values()]; return c, t, (min(ts)[11:16], max(ts)[11:16]) if ts else ("", "")
B = Path.home() / ".claude/projects"; N = Path(os.environ.get("BENCH_HOME") or Path.home() / ".cache/dev-flow-bench")
slug = lambda a: re.sub(r"[^A-Za-z0-9]", "-", str(N / "runs" / a / "racha"))   # how Claude Code names a project's folder
for a in sys.argv[1:]:
    fs = [Path(a)] if a.endswith(".jsonl") else sorted((B / slug(a)).glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    tot = 0
    for f in fs:
        c, t, ts = one(f); subs = [(one(s), s.stem[-6:]) for s in sorted((f.parent / f.stem / "subagents").glob("*.jsonl"), key=lambda p: p.stat().st_mtime)]
        k = c + sum(x[0][0] for x in subs); tot += k
        print(f"{a if len(a) < 9 else f.stem[:8]} {f.stem[:4]} {ts[0]}-{ts[1]} total ${k:.2f} main ${c:.2f} {t}" + "".join(f"\n      sub {n} {x[2][0]}-{x[2][1]} ${x[0]:.2f} {x[1]}" for x, n in subs))
    print(f"   = ${tot:.2f}")
