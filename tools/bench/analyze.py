"""analyze.py <run id>... : one block per run, from its log."""
import json, os, re, sys
from pathlib import Path
N = Path(os.environ.get("BENCH_HOME") or Path.home() / ".cache/dev-flow-bench")   # logs and the projects built
READ, TYPE, DECIDE, TRY1, TRYN = 200, 40, 20, 600, 300   # wpm, wpm, s per question, s to try the first delivery, s to try each later one
words = lambda s: len(re.findall(r"\w+", s or ""))
def load(rid): return [json.loads(l) for l in (N / "logs" / f"{rid}.jsonl").open()]
def summary(rid):
    L = load(rid); T = [x for x in L if "session" in x]; U = [x for x in L if x.get("phase") == "user"]; A = [x for x in L if x.get("phase") == "accept"]
    tok = dict(inp=0, out=0, cr=0, cw=0); 
    last = {x["session"]: x for x in T}   # cost and modelUsage are cumulative over a session's resumes
    for x in last.values():
        for m in (x.get("models") or {}).values():
            tok["inp"] += m.get("inputTokens", 0); tok["out"] += m.get("outputTokens", 0); tok["cr"] += m.get("cacheReadInputTokens", 0); tok["cw"] += m.get("cacheCreationInputTokens", 0)
    q = [y for x in U for y in x["sim"]["questions"]]; rounds = [len(x["sim"]["questions"]) for x in U if x["sim"]["questions"]]
    R = lambda s: {r for r in re.findall(r"[RC]\d+", s or "")}
    asked = set().union(*[R(y["rule"]) for y in q], set()); corr = set().union(*[R(c) for x in U for c in x["sim"]["corrected"]], set())
    read = sum(words(x["result"]) for x in T) / READ * 60; typ = sum(words(x["msg"]) for x in T if x["kind"] in ("answer", "complaint")) / TYPE * 60
    human = read + typ + DECIDE * len(q) + (TRY1 + TRYN * (len(A) - 1) if A else 0)
    by = {}
    for x in T: b = by.setdefault(x["phase"], [0, 0.0, 0.0]); b[0] += 1; b[1] += (x["cost"] or 0) if last[x["session"]] is x else 0; b[2] += x["wall"]
    return dict(run=rid, cost=round(sum(x["cost"] or 0 for x in last.values()), 2), claude_min=round(sum(x["wall"] for x in T) / 60, 1), human_min=round(human / 60, 1), read_words=sum(words(x["result"]) for x in T), user_msgs=len(T), questions=len(q), rounds=rounds, worth=sum(y["worth_asking"] for y in q), hit=sum(bool(R(y["rule"])) for y in q), rules_asked=sorted(asked, key=lambda r: int(r[1:])), rules_corrected=sorted(corr, key=lambda r: int(r[1:])), tokens={k: round(v / 1000, 1) for k, v in tok.items()},
        accept=[f"{len(a['passed'])}/{len(a['passed']) + len(a['failed'])}" for a in A], failed_first=[f[0] + ":" + f[1] for f in A[0]["failed"]] if A else None, phases={k: dict(msgs=v[0], cost=round(v[1], 2), min=round(v[2] / 60, 1)) for k, v in by.items()}, denials=sum(len(x.get("denials") or []) for x in T))
if __name__ == "__main__":
    for rid in sys.argv[1:]:
        s = summary(rid); print("##", s.pop("run"))
        for k, v in s.items(): print(f"   {k}: {v}")
