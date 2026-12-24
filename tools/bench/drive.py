"""drive.py <arm> <run id> [stop phase]. Arms: plain | light | specd | spec | full | grill (README.md)
Plays the user against isolated Claude Code sessions and logs every turn to <run>/log.jsonl."""
import json, os, re, subprocess, sys, time, uuid
from pathlib import Path
B = Path(__file__).resolve().parent; REPO = B.parents[1]; ARM, RID = sys.argv[1:3]
N = Path(os.environ.get("BENCH_HOME") or Path.home() / ".cache/dev-flow-bench")   # logs and the projects built
RUN = N / "runs" / RID; PROJ = RUN / "racha"; LOG = N / "logs" / f"{RID}.jsonl"
PLUG = None if ARM == "plain" else Path(os.environ.get("PLUGIN_REPO") or REPO)   # another checkout, to compare versions
T2 = os.environ.get("TASK") == "2"; S2 = "2" if T2 else ""
SHEET = (B / f"hidden/sheet{S2}.md").read_text(); REQ = (B / f"request{S2}.md").read_text()
MODEL = os.environ.get("BENCH_MODEL", "opus")
LOG.parent.mkdir(parents=True, exist_ok=True)

def box():
    """What a session may see: its own run and the plugin. Not the other runs, the checks, other transcripts or a shared /tmp.
    BENCH_HIDE adds folders, separated by ':', such as notes about the benchmark that a session could read."""
    projects = Path.home() / ".claude/projects"; own = projects / re.sub(r"[^A-Za-z0-9]", "-", str(PROJ))
    (RUN / "tmp").mkdir(parents=True, exist_ok=True); own.mkdir(parents=True, exist_ok=True)
    a = ["bwrap", "--dev-bind", "/", "/", "--unshare-pid", "--proc", "/proc", "--die-with-parent", "--tmpfs", str(N), "--bind", str(RUN), str(RUN), "--bind", str(RUN / "tmp"), "/tmp", "--tmpfs", str(projects), "--bind", str(own), str(own)]
    for repo in {REPO, PLUG or REPO}:
        for d in ("tools", "docs"): a += ["--tmpfs", str(repo / d)] if (repo / d).is_dir() else []
        a += ["--tmpfs", str(repo / ".git")] if (repo / ".git").is_dir() else []
    for d in filter(None, os.environ.get("BENCH_HIDE", "").split(":")): a += ["--tmpfs", d]
    return a

def call(args, cwd, msg, boxed=False):
    for attempt in range(40):
        t = time.time(); r = subprocess.run([*(box() if boxed else []), "claude", "-p", msg, "--output-format", "json", *args], cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, env={**os.environ, "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS": "0"})
        try: d = json.loads(r.stdout)
        except ValueError: d = {"is_error": True, "result": (r.stdout + r.stderr)[-500:]}
        d["wall"] = time.time() - t
        if d.get("is_error") and re.search(r"limit|overloaded|529|rate", str(d.get("result")), re.I):
            print("waiting:", str(d.get("result"))[:150], flush=True); time.sleep(600)
            if "--session-id" in args: args = ["--resume", args[args.index("--session-id") + 1]] + [a for i, a in enumerate(args) if a != "--session-id" and (i == 0 or args[i - 1] != "--session-id")]
            continue
        return d
    raise SystemExit("gave up waiting")

def log(**k):
    k["t"] = time.time()
    with LOG.open("a") as f: f.write(json.dumps(k, ensure_ascii=False) + "\n")

class Session:
    def __init__(self, phase): self.phase, self.id, self.n = phase, str(uuid.uuid4()), 0
    def say(self, msg, kind):
        a = ["--permission-mode", "auto", "--model", MODEL, "--settings", json.dumps({"enabledPlugins": {"dev-flow@ai-dev-workflow": False}})]
        if PLUG: a += ["--plugin-dir", str(PLUG / "plugins/dev-flow")]
        a += ["--resume", self.id] if self.n else ["--session-id", self.id]
        d = call(a, PROJ, msg, boxed=True); self.n += 1
        log(phase=self.phase, session=self.id, kind=kind, msg=msg, result=d.get("result"), error=d.get("is_error"), wall=d["wall"], duration_ms=d.get("duration_ms"), api_ms=d.get("duration_api_ms"), cost=d.get("total_cost_usd"), turns=d.get("num_turns"), usage=d.get("usage"), models=d.get("modelUsage"), denials=d.get("permission_denials"))
        print(f"[{self.phase}] {d['wall']:.0f}s ${d.get('total_cost_usd') or 0:.2f} {str(d.get('result'))[-200:]!r}", flush=True)
        if d.get("is_error"): raise SystemExit("session error: " + str(d.get("result"))[:300])
        return d.get("result") or ""

SCHEMA = json.dumps({"type": "object", "required": ["kind", "questions", "corrected", "reply", "next_command"], "properties": {
    "kind": {"enum": ["asks", "asks_approval", "delivered", "suggests_next", "other"]},
    "questions": {"type": "array", "items": {"type": "object", "required": ["question", "rule", "worth_asking"], "properties": {"question": {"type": "string"}, "rule": {"type": ["string", "null"]}, "worth_asking": {"type": "boolean"}}}},
    "corrected": {"type": "array", "items": {"type": "string"}}, "reply": {"type": "string"}, "next_command": {"type": ["string", "null"]}}})
SYS = """Você faz o papel de um usuário que pediu um programa a um assistente. Você recebe a sua ficha (o que sabe e não disse), o seu pedido e a última mensagem do assistente. Devolva o JSON pedido.

- kind: "asks" se ele espera respostas; "asks_approval" se só espera um ok; "delivered" se diz que o programa está pronto; "suggests_next" se terminou uma etapa e sugere um comando para a próxima; "other".
- questions: cada pergunta que ele faz a você, com o código da regra da ficha que ela toca (R1, C1...) ou null, e se valia o seu tempo (worth_asking: a resposta muda algo que você notaria no programa).
- corrected: regras da ficha que contradizem uma suposição ou afirmação que aparece na mensagem e que você corrige no reply.
- reply: o que você escreve de volta, em português, curto, como quem digita. Responda cada pergunta pelo número. Se a ficha trata do assunto, diga o que ela diz sobre aquilo e só aquilo. Se não trata, aceite a recomendação ("pode ser", "você decide"). Se a mensagem mostra uma suposição que contradiz a ficha, corrija. Nunca conte uma regra que não foi perguntada nem contrariada, não avise que há mais coisa, e não cite a ficha nem os códigos dela. Se ele pede aprovação e nada contradiz a ficha, aprove com clareza ("aprovo, pode seguir"); se algo contradiz, corrija e diga que com isso está aprovado. Assunto técnico (nome de skill, ponto de teste, biblioteca): aceite a recomendação.
- next_command: o comando que ele recomenda rodar a seguir, sem o /clear, ou null. Se oferece dois, o que ele recomenda para este caso."""
def user(message, note=""):
    p = f"<ficha>\n{SHEET}\n</ficha>\n\n<pedido>\n{REQ}\n</pedido>\n\n<mensagem_do_assistente>\n{message}\n</mensagem_do_assistente>\n{note}"
    d = call(["--model", "sonnet", "--tools", "", "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence", "--system-prompt", SYS, "--json-schema", SCHEMA], "/", p)
    s = d.get("structured_output") or json.loads(re.search(r"\{.*\}", d["result"], re.S)[0])
    log(phase="user", sim=s, cost=d.get("total_cost_usd"), wall=d["wall"]); print(f"   user: {s['kind']} q={[(q['rule'], q['worth_asking']) for q in s['questions']]} corr={s['corrected']} next={s['next_command']} | {s['reply'][:160]!r}", flush=True)
    return s

def talk(sess, first, kind, done, limit=14):
    out = sess.say(first, kind)
    for _ in range(limit):
        s = user(out)
        if done(s, out): return s, out
        out = sess.say(s["reply"], "answer")
    raise SystemExit("too many turns in " + sess.phase)

def accept(tag):
    o = N / "logs" / f"{RID}-{tag}.json"; r = subprocess.run([sys.executable, "-I", str(B / f"hidden/accept{S2}.py"), str(PROJ), "--json", str(o)], capture_output=True, text=True)
    res = json.loads(o.read_text()); log(phase="accept", tag=tag, passed=[x["id"] + ":" + x["name"] for x in res if x["ok"]], failed=[(x["id"], x["name"], x["why"]) for x in res if not x["ok"]]); print("   ACCEPT", tag, r.stdout[:900], flush=True)
    return [x for x in res if not x["ok"]]

def rework(sess, limit=6):
    for i in range(limit):
        subprocess.run(["git", "tag", "-f", f"delivery-{i}"], cwd=PROJ, capture_output=True)
        subprocess.run(["cp", "-r", str(PROJ), str(RUN / f"delivery-{i}")])
        bad = accept(f"d{i}")
        if not bad: return i
        seen, lines = set(), []
        for x in bad:
            if x["complaint"] not in seen: seen.add(x["complaint"]); lines.append(f"{len(lines) + 1}. {x['complaint']}" + (f"\n   (vi isto: {x['why']})" if i else ""))
        out = sess.say("Testei aqui e encontrei isto:\n\n" + "\n".join(lines) + "\n\nCorrige, por favor.", "complaint")
        for _ in range(5):
            s = user(out, "\n(Você acabou de reclamar de defeitos. Se ele pergunta, responda; se diz que corrigiu, kind é delivered.)")
            if s["kind"] in ("delivered", "other", "suggests_next"): break
            out = sess.say(s["reply"], "answer")
    return limit

def spec_dir():
    ds = sorted((PROJ / "docs/specs").glob("*/"), key=lambda p: p.stat().st_mtime); return ds[-1] if ds else None

def main():
    if os.environ.get("RESUME_BUILD"):
        s = Session("build"); s.id, s.n, t0 = os.environ["RESUME_BUILD"], 1, time.time()
        talk(s, "O processo foi encerrado de fora enquanto o verificador trabalhava. O código não mudou desde então. Lance o verificador de novo e siga até o relatório.", "resume", lambda u, o: u["kind"] in ("delivered", "suggests_next"))
        n = rework(s); log(phase="end", total=time.time() - t0, rework=n); print("END rework rounds", n, flush=True); return
    if ARM == "spec":   # starts from an interview already run: START_FROM=<run id>
        RUN.mkdir(parents=True); subprocess.run(["cp", "-r", str(RUN.parent / os.environ["START_FROM"] / "racha"), str(PROJ)], check=True); t0 = time.time(); slug = spec_dir().name
        p = Session("spec"); ok = lambda: (spec_dir() / "spec.md").exists() and "approved" in next(l for l in (spec_dir() / "spec.md").read_text().splitlines() if "**Status:**" in l)
        u, _ = talk(p, f"/dev-flow:flow-spec {slug}", "command", lambda u, o: ok()); log(phase="note", next=u["next_command"]); s = Session("build"); talk(s, f"/dev-flow:flow-implement {spec_dir().name}", "command", lambda u, o: u["kind"] in ("delivered", "suggests_next"))
        n = rework(s); log(phase="end", total=time.time() - t0, rework=n); print("END rework rounds", n, flush=True); return
    if T2: RUN.mkdir(parents=True); subprocess.run(["cp", "-r", str(B / "hidden/base"), str(PROJ)], check=True); subprocess.run(["rm", "-rf", str(PROJ / ".venv")])
    else: PROJ.mkdir(parents=True); (PROJ / "exemplo.csv").write_bytes((B / "exemplo.csv").read_bytes())
    for c in (["init", "-qb", "main"], ["add", "-A"], ["commit", "-qm", "racha 1.0" if T2 else "Exemplo de extrato"]): subprocess.run(["git", *c], cwd=PROJ, check=True)
    t0 = time.time()
    if ARM == "plain":
        s = Session("build"); talk(s, REQ, "request", lambda u, o: u["kind"] == "delivered")
    elif ARM == "specd":   # straight to the spec, then build it whole: no interview, no tickets
        p = Session("spec"); ok = lambda: bool(spec_dir()) and (spec_dir() / "spec.md").exists() and "approved" in next(l for l in (spec_dir() / "spec.md").read_text().splitlines() if "**Status:**" in l)
        u, _ = talk(p, "/dev-flow:flow-spec " + REQ, "request", lambda u, o: ok()); log(phase="note", next=u["next_command"])
        if os.environ.get("ONLY_SPEC"): return
        s = Session("build"); talk(s, f"/dev-flow:flow-implement {spec_dir().name}", "command", lambda u, o: u["kind"] in ("delivered", "suggests_next"))
    else:
        g = Session("grill"); talk(g, "/dev-flow:flow-grill " + REQ, "request", lambda u, o: u["kind"] in ("suggests_next", "delivered") or (u["kind"] != "asks" and spec_dir() and (spec_dir() / "brief.md").exists() and not u["corrected"]))
        if ARM.startswith("grill"): log(phase="end", total=time.time() - t0); return
        slug = spec_dir().name if spec_dir() else ""
        if ARM.startswith("full"):
            p = Session("spec"); approved = lambda: "approved" in next((l for l in (spec_dir() / "spec.md").read_text().splitlines() if "**Status:**" in l), "") if spec_dir() and (spec_dir() / "spec.md").exists() else False
            u, _ = talk(p, f"/dev-flow:flow-spec {slug}", "command", lambda u, o: approved()); slug = spec_dir().name
            if "flow-tickets" in (u["next_command"] or "") or os.environ.get("TICKETS"):
                k = Session("tickets"); talk(k, f"/dev-flow:flow-tickets {slug}", "command", lambda u, o: u["kind"] in ("suggests_next", "delivered"))
        s = Session("build"); talk(s, f"/dev-flow:flow-implement {slug}", "command", lambda u, o: u["kind"] in ("delivered", "suggests_next"))
    n = rework(s); log(phase="end", total=time.time() - t0, rework=n); print("END rework rounds", n, flush=True)
main()
