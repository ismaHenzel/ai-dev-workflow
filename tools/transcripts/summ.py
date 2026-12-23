"""Summarize a Claude Code session transcript and its sub-agents.

Usage: python3 -I summ.py <session.jsonl>
"""
import json
import os
import sys
from collections import Counter


def load(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows


def usage_stats(rows):
    peak = 0
    out = 0
    fresh = 0
    cache_read = 0
    cache_write = 0
    turns = 0
    seen = set()
    for d in rows:
        if d.get("type") != "assistant":
            continue
        m = d.get("message", {})
        mid = m.get("id")
        u = m.get("usage")
        if not u or mid in seen:
            continue
        seen.add(mid)
        turns += 1
        ctx = (u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
               + u.get("cache_read_input_tokens", 0))
        peak = max(peak, ctx)
        out += u.get("output_tokens", 0)
        fresh += u.get("input_tokens", 0)
        cache_read += u.get("cache_read_input_tokens", 0)
        cache_write += u.get("cache_creation_input_tokens", 0)
    return dict(turns=turns, peak_ctx=peak, out=out, fresh_in=fresh,
                cache_read=cache_read, cache_write=cache_write)


def tool_uses(rows):
    for d in rows:
        if d.get("type") != "assistant":
            continue
        for c in d.get("message", {}).get("content", []) or []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                yield d.get("timestamp", ""), c


def errors(rows):
    for d in rows:
        if d.get("type") != "user":
            continue
        content = d.get("message", {}).get("content")
        if not isinstance(content, list):
            continue
        for c in content:
            if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                txt = c.get("content")
                if isinstance(txt, list):
                    txt = " ".join(x.get("text", "") for x in txt if isinstance(x, dict))
                yield d.get("timestamp", ""), str(txt)[:200].replace("\n", " ")


def user_prompts(rows):
    for d in rows:
        if d.get("type") != "user":
            continue
        content = d.get("message", {}).get("content")
        if isinstance(content, str):
            yield d.get("timestamp", ""), content
        elif isinstance(content, list):
            for c in content:
                if isinstance(c, dict) and c.get("type") == "text":
                    yield d.get("timestamp", ""), c.get("text", "")


def last_text(rows):
    for d in reversed(rows):
        if d.get("type") != "assistant":
            continue
        for c in d.get("message", {}).get("content", []) or []:
            if isinstance(c, dict) and c.get("type") == "text" and c.get("text", "").strip():
                return d.get("timestamp", ""), c["text"]
    return "", ""


def fmt(n):
    return f"{n/1000:.1f}k"


def describe(path, label, detail):
    rows = load(path)
    if not rows:
        print(f"{label}: empty")
        return
    ts = [d.get("timestamp") for d in rows if d.get("timestamp")]
    s = usage_stats(rows)
    tools = Counter(c["name"] for _, c in tool_uses(rows))
    compact = sum(1 for d in rows if d.get("isCompactSummary") or d.get("type") == "summary")
    print(f"{label}: {ts[0][11:19] if ts else '?'}..{ts[-1][11:19] if ts else '?'} "
          f"turns={s['turns']} peak_ctx={fmt(s['peak_ctx'])} out={fmt(s['out'])} "
          f"cache_read={fmt(s['cache_read'])} cache_write={fmt(s['cache_write'])} "
          f"compactions={compact}")
    print("  tools:", ", ".join(f"{k}×{v}" for k, v in tools.most_common()))
    for t, c in tool_uses(rows):
        if c["name"] == "Skill":
            print(f"  {t[11:19]} Skill {c['input'].get('skill')}")
    errs = list(errors(rows))
    if errs:
        print(f"  errors ({len(errs)}):")
        for t, e in errs[-5:]:
            print(f"    {t[11:19]} {e}")
    if detail:
        lt, txt = last_text(rows)
        print(f"  last text {lt[11:19]}: {txt[:400]!r}")


def main():
    path = sys.argv[1]
    rows = load(path)
    print("== prompts")
    for t, p in user_prompts(rows):
        if p.startswith("<local-command-stdout>") or "tool_result" in p[:20]:
            continue
        print(f"  {t[11:19]} {p[:240]!r}")
    print("== agents launched")
    for t, c in tool_uses(rows):
        if c["name"] == "Agent":
            i = c["input"]
            print(f"  {t[11:19]} {i.get('subagent_type')} iso={i.get('isolation')} "
                  f"bg={i.get('run_in_background')} — {i.get('description')}")
    print("== main")
    describe(path, "main", True)
    sub = os.path.join(os.path.splitext(path)[0], "subagents")
    if os.path.isdir(sub):
        print("== sub-agents")
        files = sorted(os.listdir(sub), key=lambda f: os.path.getmtime(os.path.join(sub, f)))
        for f in files:
            if f.endswith(".jsonl"):
                describe(os.path.join(sub, f), f[6:-6], True)


if __name__ == "__main__":
    main()
