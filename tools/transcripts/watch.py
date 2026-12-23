"""Stream notable events of the Claude sessions of one project, and its git.

Usage: python3 -I watch.py <project transcripts dir> <repo dir> <state file>

Resumes from the state file, so a re-armed monitor neither replays nor
loses events. One stdout line per event.
"""
import json
import os
import re
import subprocess
import sys
import time

PROJ, REPO, STATE = sys.argv[1], sys.argv[2], sys.argv[3]
POLL = 3
HEARTBEAT = 600
IDLE = 900
BASH_ERR = re.compile(r"denied|permission|not allowed|classifier|sandbox|blocked", re.I)


def emit(msg):
    print(msg, flush=True)


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as f:
            return json.load(f)
    return {"offsets": {}, "labels": {}, "stats": {}, "seen_ids": {}, "commits": [],
            "started": time.time()}


def save_state(st):
    tmp = STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f)
    os.replace(tmp, STATE)


def label_for(path, rows, st):
    if path in st["labels"]:
        return st["labels"][path]
    name = os.path.basename(path)[:-6]
    if "/subagents/" in path:
        lab = "sub " + name.replace("agent-", "")[:6]
        for d in rows:
            c = d.get("message", {}).get("content") if d.get("type") == "user" else None
            text = c if isinstance(c, str) else ""
            if isinstance(c, list):
                text = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
            m = re.search(r"You are checking work you did not write:\s*(ticket \w+|the whole|"
                          r"a change made without a spec)", text)
            if m:
                lab += f" (checking {m.group(1)})"
                break
            m = re.search(r"You are implementing (ticket \w+)", text)
            if m:
                lab += f" (implementing {m.group(1)})"
                break
            if text:
                break
    else:
        lab = "session " + name[:8]
    st["labels"][path] = lab
    return lab


def files():
    out = []
    for root, _, names in os.walk(PROJ):
        for n in names:
            if n.endswith(".jsonl"):
                out.append(os.path.join(root, n))
    return out


def ts(d):
    return (d.get("timestamp") or "")[11:16]


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(x.get("text", "") for x in content if isinstance(x, dict)
                        and x.get("type") == "text")
    return ""


def handle(path, d, st, lab):
    t = d.get("type")
    m = d.get("message", {}) or {}
    if d.get("isCompactSummary") or (t == "system" and "compact" in str(d.get("subtype", ""))):
        emit(f"{ts(d)} [{lab}] COMPACTION: context was compacted")
    if t == "assistant":
        mid = m.get("id")
        u = m.get("usage")
        seen = st["seen_ids"].setdefault(path, [])
        if u and mid and mid not in seen:
            seen.append(mid)
            s = st["stats"].setdefault(path, {"turns": 0, "peak": 0, "out": 0, "cr": 0, "cw": 0})
            ctx = (u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                   + u.get("cache_read_input_tokens", 0))
            s["turns"] += 1
            s["peak"] = max(s["peak"], ctx)
            s["out"] += u.get("output_tokens", 0)
            s["cr"] += u.get("cache_read_input_tokens", 0)
            s["cw"] += u.get("cache_creation_input_tokens", 0)
        for c in m.get("content", []) or []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use":
                i = c.get("input", {})
                if c["name"] == "Skill":
                    emit(f"{ts(d)} [{lab}] SKILL {i.get('skill')}")
                elif c["name"] == "Agent":
                    emit(f"{ts(d)} [{lab}] AGENT launched: {i.get('description')} "
                         f"(isolation={i.get('isolation')})")
                elif c["name"] == "SendMessage":
                    emit(f"{ts(d)} [{lab}] SENDMESSAGE to {i.get('to')}: "
                         f"{str(i.get('message'))[:160]!r}")
            if c.get("type") == "text":
                txt = c.get("text", "")
                if re.search(r"^(Outcome|Verdict):", txt, re.M):
                    block = "\n    ".join(txt.strip().splitlines()[:14])
                    emit(f"{ts(d)} [{lab}] HAND-BACK:\n    {block}")
                elif "/subagents/" not in path and m.get("stop_reason") == "end_turn":
                    emit(f"{ts(d)} [{lab}] TURN END: {txt.strip()[:300]!r}")
    if t == "user":
        content = m.get("content")
        if isinstance(content, list):
            for c in content:
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                    txt = c.get("content")
                    txt = text_of(txt) if isinstance(txt, list) else str(txt)
                    if "<tool_use_error>" in txt or BASH_ERR.search(txt[:400]):
                        emit(f"{ts(d)} [{lab}] TOOL ERROR: {txt[:220]!r}")
        elif isinstance(content, str) and "/subagents/" not in path:
            if content.startswith("<command-name>") or "<command-name>" in content[:200]:
                cm = re.search(r"<command-name>([^<]*)</command-name>.*?<command-args>([^<]*)",
                               content, re.S)
                if cm:
                    emit(f"{ts(d)} [{lab}] USER COMMAND: {cm.group(1)} {cm.group(2)}")
            elif not content.startswith("<"):
                emit(f"{ts(d)} [{lab}] USER: {content[:200]!r}")


def scan(st):
    grew = False
    for p in files():
        size = os.path.getsize(p)
        off = st["offsets"].get(p)
        if off is None:
            off = 0
            emit(f"{time.strftime('%H:%M')} NEW TRANSCRIPT {p.replace(PROJ, '')}")
        if size <= off:
            continue
        with open(p, encoding="utf-8") as f:
            f.seek(off)
            chunk = f.read()
        last_nl = chunk.rfind("\n")
        if last_nl < 0:
            continue
        lines = chunk[: last_nl + 1].splitlines()
        st["offsets"][p] = off + len(chunk[: last_nl + 1].encode("utf-8"))
        rows = []
        for line in lines:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
        lab = label_for(p, rows, st)
        for d in rows:
            handle(p, d, st, lab)
        grew = True
    return grew


def git_commits(st):
    try:
        out = subprocess.run(
            ["git", "-C", REPO, "log", "--all", "--format=%h%x09%D%x09%s%x09%(trailers:key=Ticket,key=Criteria,valueonly,separator=%x20/%x20)", "-40"],
            capture_output=True, text=True, timeout=20).stdout
    except Exception:
        return
    seen = set(st["commits"])
    new = []
    for line in out.splitlines():
        parts = line.split("\t")
        if parts and parts[0] not in seen:
            new.append(parts)
    for parts in reversed(new):
        sha, refs, subj = parts[0], parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else ""
        tr = parts[3].strip() if len(parts) > 3 else ""
        if st.get("git_init"):
            emit(f"{time.strftime('%H:%M')} COMMIT {sha} {subj[:90]}"
                 + (f" [{tr}]" if tr else "") + (f" ({refs})" if refs else ""))
        st["commits"].append(sha)
    st["git_init"] = True


def heartbeat(st):
    snap = json.dumps(st["stats"], sort_keys=True)
    if snap == st.get("last_beat_snap"):
        return
    st["last_beat_snap"] = snap
    parts = []
    for p, s in st["stats"].items():
        lab = st["labels"].get(p, os.path.basename(p))
        if os.path.getmtime(p) < st["started"] - 60:
            continue
        parts.append(f"{lab}: {s['turns']} turns, peak ctx {s['peak']/1000:.0f}k, "
                     f"out {s['out']/1000:.1f}k, cache read {s['cr']/1e6:.2f}M")
    if parts:
        emit(f"{time.strftime('%H:%M')} HEARTBEAT\n    " + "\n    ".join(parts))


def main():
    st = load_state()
    fresh = not st["offsets"]
    if fresh:
        # Count what is already there without replaying its events.
        global emit
        real = emit
        emit = lambda msg: None
        scan(st)
        git_commits(st)
        emit = real
        save_state(st)
    st.setdefault("last_growth", time.time())
    st.setdefault("idle_warned", False)
    last_beat = time.time()
    while True:
        if scan(st):
            st["last_growth"] = time.time()
            st["idle_warned"] = False
        git_commits(st)
        now = time.time()
        if not st["idle_warned"] and now - st["last_growth"] > IDLE:
            emit(f"{time.strftime('%H:%M')} IDLE: no transcript has grown for "
                 f"{IDLE // 60} min (waiting for the user, a permission prompt, or stuck)")
            st["idle_warned"] = True
        if now - last_beat > HEARTBEAT:
            heartbeat(st)
            last_beat = now
        save_state(st)
        time.sleep(POLL)


if __name__ == "__main__":
    main()
