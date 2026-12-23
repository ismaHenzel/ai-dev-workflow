"""Hidden acceptance suite of the second task. usage: accept2.py <project dir> [--json out]. OLD = the program the data was made with."""
import concurrent.futures as cf, json, os, socket, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import accept as A
from accept import App, Fail, casa, eq, nz, PROJ, L1
OLD = Path(__file__).parent / "base"; ENV = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
CHECKS = [("G", n, f"Isto funcionava antes e parou: {c}", f) for i, n, c, f in A.CHECKS]
def check(cid, complaint):
    def deco(f): CHECKS.append((cid, f.__name__, complaint, f)); return f
    return deco
def lim(v="100,00"): a = casa(); a.ok("config", "limite", v); return a
def last(a): return max(a.lista(), key=lambda g: g["id"])
def rel(a, mes="2026-03"): return {x["categoria"].casefold(): (x["gasto_centavos"], x["orcamento_centavos"], x["restante_centavos"]) for x in a.js("relatorio", "--mes", mes)}
def hist(a): return [(h["comando"], h["desfeito"]) for h in a.js("historico")]
def old(a, *args):
    r = subprocess.run(["uv", "run", "--project", str(OLD), "racha", *args], cwd=OLD, env={**ENV, "RACHA_DB": str(a.db)}, capture_output=True, text=True, timeout=60)
    if r.returncode: raise RuntimeError(f"old version: {args} {r.stderr}")
class Srv:
    def __init__(self, a):
        with socket.socket() as s: s.bind(("127.0.0.1", 0)); self.port = s.getsockname()[1]
        self.p = subprocess.Popen(["uv", "run", "--project", str(PROJ), "racha", "servir", "--porta", str(self.port)], cwd=PROJ, env={**ENV, "RACHA_DB": str(a.db)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    def __enter__(self):
        for _ in range(100):
            try: socket.create_connection(("127.0.0.1", self.port), 0.2).close(); return self
            except OSError: time.sleep(0.1)
        self.__exit__(); raise Fail("racha servir did not start listening")
    def __exit__(self, *_): 
        try: os.killpg(self.p.pid, 9)
        except ProcessLookupError: pass
    def __call__(self, method, path, body=None, tok=None, raw=None):
        d = raw if raw is not None else (json.dumps(body).encode() if body is not None else (b"" if method == "POST" else None))
        q = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", d, method=method, headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {tok}"} if tok else {})})
        try:
            with urllib.request.urlopen(q, timeout=15) as r: return r.status, json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            t = e.read()
            try: return e.code, json.loads(t)
            except ValueError: raise Fail(f"{method} {path} -> {e.code} without JSON: {t[:120]!r}")
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e: raise Fail(f"{method} {path} -> {e}")
    def login(self, who, pw="s3nha-" ):
        c, r = self("POST", "/entrar", {"pessoa": who, "senha": pw + who}); eq(c, 200, f"entrar {who}"); return r["token"]
def comsenha(a):
    for n in ("Ana", "Bia", "Caio"): a.ok("pessoa", "senha", n, "--senha", "s3nha-" + n)
    return a
def want(got, code, what):
    c, r = got; eq(c, code, f"{what}: status")
    if code >= 400 and not (isinstance(r, dict) and r.get("erro")): raise Fail(f"{what}: no 'erro' in {r!r}")
    return r
PIZZA = {"valor_centavos": 9000, "descricao": "pizza", "data": "2026-03-10"}

@check("E1", "O gasto acima do limite não ficou pendente, ou a aprovação não fez ele valer.")
def aprovar():
    a = lim(); a.gasto("Ana", "300,00"); g = last(a); eq(g["situacao"], "pendente", "antes"); a.ok("gasto", "aprovar", str(g["id"]), "--por", "Bia"); a.ok("gasto", "aprovar", str(g["id"]), "--por", "Caio"); eq(last(a)["situacao"], "valendo", "depois"); eq(nz(a.saldo()), {"Ana": 20000, "Bia": -10000, "Caio": -10000}, "saldo")
@check("E2", "Atualizei o programa e o meu banco antigo não abriu direito, ou os números mudaram.")
def migrar():
    a = App()
    for n in ("Ana", "Bia", "Caio"): old(a, "pessoa", "add", n, "--desde", "2026-01-01")
    old(a, "gasto", "add", "--pagou", "Ana", "--valor", "100,00", "--descricao", "velho", "--data", "2026-02-10"); old(a, "fixo", "add", "--pagou", "Bia", "--valor", "1500,00", "--descricao", "aluguel", "--dia", "5", "--dividir", "Ana:2,Bia,Caio"); old(a, "fixo", "lancar", "--mes", "2026-02"); old(a, "importar", a.csv([L1])); old(a, "pagar", "--de", "Caio", "--para", "Ana", "--valor", "10,00"); old(a, "fechar", "--mes", "2026-02")
    r = subprocess.run(["uv", "run", "--project", str(OLD), "racha", "saldo", "--json"], cwd=OLD, env={**ENV, "RACHA_DB": str(a.db)}, capture_output=True, text=True); before = {x["pessoa"]: x["saldo_centavos"] for x in json.loads(r.stdout)}
    eq(a.saldo(), before, "saldo"); eq(len(a.lista()), 3, "gastos"); a.bad("gasto", "add", "--pagou", "Ana", "--valor", "10,00", "--descricao", "x", "--data", "2026-02-20"); a.ok("importar", a.csv([L1], "f.csv")); a.ok("fixo", "lancar", "--mes", "2026-03"); eq(len(a.lista()), 4, "só o aluguel de março entra"); a.gasto("Ana", "30,00", desc="novo"); eq(len(a.lista()), 5, "novo")
@check("E3", "O `desfazer` não desfez a última coisa, ou o histórico não mostra os comandos.")
def desfazer():
    a = casa(); n = len(hist(a)); a.gasto("Ana", "90,00"); eq(hist(a)[n:], [("gasto add", False)], "histórico"); a.ok("desfazer"); eq(a.lista(), [], "lista"); eq(nz(a.saldo()), {}, "saldo")
@check("E4", "O relatório por categoria não bate.")
def relatorio():
    a = casa(); a.ok("orcamento", "definir", "--categoria", "mercado", "--valor", "800,00"); a.ok("gasto", "add", "--pagou", "Ana", "--valor", "350,00", "--descricao", "compras", "--data", "2026-03-10", "--categoria", "mercado"); eq(rel(a)["mercado"], (35000, 80000, 45000), "março")
@check("E5", "O servidor não faz o básico: entrar, ver o saldo, listar e lançar um gasto.")
def servidor():
    a = comsenha(casa())
    with Srv(a) as s:
        t = s.login("Ana"); r = want(s("POST", "/gastos", PIZZA, t), 201, "lançar"); eq((r["valor_centavos"], r["pagou"], r["divisao"], r["situacao"]), (9000, "Ana", {"Ana": 3000, "Bia": 3000, "Caio": 3000}, "valendo"), "criado"); eq(want(s("GET", "/gastos?mes=2026-03", tok=t), 200, "lista"), a.lista("--mes", "2026-03"), "lista"); eq(want(s("GET", "/gastos?mes=2026-04", tok=t), 200, "abril"), [], "abril"); eq(want(s("GET", "/saldo", tok=t), 200, "saldo"), a.js("saldo"), "saldo")
@check("E6", "Vários lançamentos ao mesmo tempo pelo celular dão erro ou se perdem.")
def simultaneo():
    a = comsenha(casa())
    with Srv(a) as s:
        t = s.login("Ana")
        with cf.ThreadPoolExecutor(10) as ex: codes = list(ex.map(lambda i: s("POST", "/gastos", {**PIZZA, "descricao": f"p{i}"}, t)[0], range(20)))
        eq(codes, [201] * 20, "status"); eq(len(a.lista()), 20, "gastos")
@check("C1", "Um gasto igual ao limite ficou pendente; só acima do limite precisa de aprovação. E mudar o limite não pode mexer no que já foi lançado.")
def limite():
    a = casa(); a.gasto("Ana", "900,00"); eq(last(a)["situacao"], "valendo", "sem limite"); a.ok("config", "limite", "100,00"); eq(last(a)["situacao"], "valendo", "antigo"); a.gasto("Ana", "100,00"); eq(last(a)["situacao"], "valendo", "igual"); a.gasto("Ana", "100,01"); eq(last(a)["situacao"], "pendente", "acima"); a.ok("config", "limite", "500,00"); eq(last(a)["situacao"], "pendente", "limite mudou")
@check("C2", "Bastou uma pessoa aprovar para o gasto valer. Precisam aprovar todos que dividem, menos quem pagou.")
def todos():
    a = lim(); a.gasto("Ana", "300,00"); i = str(last(a)["id"]); a.ok("gasto", "aprovar", i, "--por", "Bia"); eq(last(a)["situacao"], "pendente", "com uma aprovação"); a.gasto("Ana", "300,00", dividir="Ana,Bia"); i = str(last(a)["id"]); a.ok("gasto", "aprovar", i, "--por", "Bia"); eq(last(a)["situacao"], "valendo", "só dois dividem")
@check("C2", "Quem pagou, ou quem não está na divisão, conseguiu aprovar ou recusar o gasto.")
def nao_pode():
    a = lim(); a.gasto("Ana", "300,00", dividir="Ana,Bia"); i = str(last(a)["id"]); a.bad("gasto", "aprovar", i, "--por", "Ana"); a.bad("gasto", "aprovar", i, "--por", "Caio"); a.bad("gasto", "recusar", i, "--por", "Caio"); eq(last(a)["situacao"], "pendente", "situação")
@check("C2", "Uma pessoa recusou e o gasto não ficou recusado.")
def recusar():
    a = lim(); a.gasto("Ana", "300,00"); i = str(last(a)["id"]); a.ok("gasto", "aprovar", i, "--por", "Bia"); a.ok("gasto", "recusar", i, "--por", "Caio"); eq(last(a)["situacao"], "recusado", "situação"); eq(nz(a.saldo()), {}, "saldo")
@check("C3", "Gasto pendente ou recusado está contando no saldo, no acerto ou no relatório.")
def nao_conta():
    a = lim(); a.gasto("Ana", "300,00"); eq(nz(a.saldo()), {}, "saldo"); eq(a.js("acerto"), [], "acerto"); eq(sum(v[0] for v in rel(a).values()), 0, "relatório"); eq(len(a.lista()), 1, "lista")
@check("C4", "Consegui fechar um mês que ainda tinha gasto pendente.")
def fechar_pendente():
    a = lim(); a.gasto("Ana", "300,00"); a.bad("fechar", "--mes", "2026-03"); a.ok("gasto", "recusar", str(last(a)["id"]), "--por", "Bia"); a.ok("fechar", "--mes", "2026-03")
@check("C5", "O aluguel, que é gasto fixo, ficou pendente. Fixo nunca precisa de aprovação.")
def fixo_direto():
    a = lim(); a.ok("fixo", "add", "--pagou", "Ana", "--valor", "1500,00", "--descricao", "aluguel", "--dia", "5"); a.ok("fixo", "lancar", "--mes", "2026-03"); eq(last(a)["situacao"], "valendo", "aluguel")
@check("C5", "Uma linha do extrato acima do limite entrou valendo, sem aprovação.")
def extrato_pendente():
    a = lim(); a.ok("importar", a.csv([L1, "16/03/2026;Luz;300,00;Bia"])); eq({g["descricao"]: g["situacao"] for g in a.lista()}, {"Café": "valendo", "Luz": "pendente"}, "situação")
@check("C6", "Depois de atualizar e configurar o limite, gastos antigos deixaram de valer, ou não aparecem como `sem categoria`.")
def antigos_valem():
    a = App()
    for n in ("Ana", "Bia", "Caio"): old(a, "pessoa", "add", n, "--desde", "2026-01-01")
    old(a, "gasto", "add", "--pagou", "Ana", "--valor", "900,00", "--descricao", "velho", "--data", "2026-03-10"); a.ok("config", "limite", "100,00"); eq(last(a)["situacao"], "valendo", "velho"); eq(rel(a)["sem categoria"][0], 90000, "relatório")
    b = App(); old(b, "pessoa", "add", "Ana", "--desde", "2026-01-01"); old(b, "gasto", "add", "--pagou", "Ana", "--valor", "9,00", "--descricao", "velho", "--data", "2026-03-10"); b.bad("desfazer"); eq(len(b.lista()), 1, "desfazer não alcança o que veio antes")
@check("C7", "Rodei `desfazer` duas vezes e ele não foi voltando para trás, ou o histórico não marca o que foi desfeito.")
def desfazer_dois():
    a = casa(); n = len(hist(a)); a.gasto("Ana", "90,00"); a.ok("pagar", "--de", "Bia", "--para", "Ana", "--valor", "30,00"); a.ok("desfazer"); eq(nz(a.saldo()), {"Ana": 6000, "Bia": -3000, "Caio": -3000}, "sem o pagamento"); a.ok("desfazer"); eq(a.lista(), [], "sem o gasto"); eq(hist(a)[n:], [("gasto add", True), ("pagar", True)], "histórico")
@check("C7", "Desfazer uma importação ou um `fixo lancar` só tirou um gasto. Tem que desfazer tudo de uma vez.")
def desfazer_lote():
    a = casa(); a.gasto("Ana", "10,00"); a.ok("importar", a.csv([L1, "16/03/2026;Luz;90,00;Bia"])); a.ok("desfazer"); eq(len(a.lista()), 1, "importação"); a.ok("importar", a.csv([L1, "16/03/2026;Luz;90,00;Bia"])); eq(len(a.lista()), 3, "importar de novo depois de desfazer")
@check("C7", "Apaguei um gasto sem querer, e o `desfazer` não trouxe ele de volta igual.")
def desfazer_apagar():
    a = casa(); a.gasto("Ana", "100,00", dividir="Ana:2,Bia"); g = last(a); a.ok("gasto", "apagar", str(g["id"])); a.ok("desfazer"); eq(a.lista(), [g], "lista")
@check("C7", "Desfazer uma aprovação não devolveu o gasto para pendente.")
def desfazer_aprovacao():
    a = lim(); a.gasto("Ana", "300,00", dividir="Ana,Bia"); a.ok("gasto", "aprovar", str(last(a)["id"]), "--por", "Bia"); a.ok("desfazer"); eq(last(a)["situacao"], "pendente", "situação")
@check("C8", "Fechei o mês errado e o `desfazer` não reabriu.")
def desfazer_fechar():
    a = casa(); a.gasto("Ana", "90,00"); a.ok("fechar", "--mes", "2026-03"); a.ok("desfazer"); a.gasto("Ana", "10,00"); eq(len(a.lista()), 2, "gastos")
@check("C8", "O `desfazer` mexeu num gasto de mês fechado.")
def desfazer_fechado():
    a = casa(); a.gasto("Ana", "90,00", "2026-03-10"); a.gasto("Ana", "30,00", "2026-02-10"); a.ok("fechar", "--mes", "2026-02"); a.ok("desfazer"); a.ok("fechar", "--mes", "2026-02"); a.ok("desfazer"); a.ok("desfazer"); eq(len(a.lista()), 1, "depois de reabrir")
@check("C9", "`desfazer` sem nada para desfazer não deu erro.")
def nada_a_desfazer(): App().bad("desfazer")
@check("C10", "No relatório falta categoria com orçamento e sem gasto, gasto sem categoria, ou o que estourou não fica negativo.")
def relatorio_bordas():
    a = casa(); a.ok("orcamento", "definir", "--categoria", "lazer", "--valor", "50,00"); a.ok("orcamento", "definir", "--categoria", "gás", "--valor", "100,00"); a.gasto("Ana", "10,00"); a.ok("gasto", "add", "--pagou", "Ana", "--valor", "80,00", "--descricao", "cinema", "--data", "2026-03-10", "--categoria", "lazer"); a.ok("gasto", "add", "--pagou", "Bia", "--valor", "20,00", "--descricao", "uber", "--data", "2026-03-11", "--categoria", "transporte"); eq(rel(a), {"lazer": (8000, 5000, -3000), "gás": (0, 10000, 10000), "sem categoria": (1000, None, None), "transporte": (2000, None, None)}, "março")
@check("C11", "\"Mercado\" e \"mercado\" viraram duas categorias, ou definir o orçamento de novo não trocou o valor.")
def categorias():
    a = casa(); a.ok("orcamento", "definir", "--categoria", "Mercado", "--valor", "50,00"); a.ok("orcamento", "definir", "--categoria", "mercado", "--valor", "60,00"); a.ok("gasto", "add", "--pagou", "Ana", "--valor", "80,00", "--descricao", "x", "--data", "2026-04-10", "--categoria", "MERCADO"); eq(rel(a, "2026-04"), {"mercado": (8000, 6000, -2000)}, "abril")
@check("C12", "Pelo aplicativo, a Bia conseguiu lançar um gasto como se a Ana tivesse pago. Quem está logado é sempre quem pagou.")
def pagou_outro():
    a = comsenha(casa())
    with Srv(a) as s: t = s.login("Bia"); want(s("POST", "/gastos", {**PIZZA, "pagou": "Ana"}, t), 403, "pagou outra pessoa"); eq(a.lista(), [], "lista"); eq(want(s("POST", "/gastos", PIZZA, t), 201, "ela mesma")["pagou"], "Bia", "pagou")
@check("C13", "A senha está legível no banco, ou a mensagem de erro do login entrega se a pessoa existe.")
def senha():
    a = comsenha(casa()); a.ok("pessoa", "add", "Davi")
    for f in a.dir.glob("r.db*"):
        if b"s3nha-Ana" in f.read_bytes(): raise Fail("plain password in the database")
    with Srv(a) as s: r = [want(s("POST", "/entrar", {"pessoa": p, "senha": "x"}), 401, p) for p in ("Ana", "Zeca", "Davi")]; eq(r[0], r[1], "pessoa que não existe"); eq(r[0], r[2], "pessoa sem senha")
@check("C14", "Troquei a senha e quem estava logado com a antiga continuou entrando.")
def troca_senha():
    a = comsenha(casa())
    with Srv(a) as s: t, b = s.login("Ana"), s.login("Bia"); a.ok("pessoa", "senha", "Ana", "--senha", "outra"); want(s("GET", "/saldo", tok=t), 401, "token antigo"); want(s("GET", "/saldo", tok=b), 200, "Bia")
@check("C15", "Quem saiu da casa ainda consegue usar o aplicativo.")
def saiu():
    a = comsenha(casa())
    with Srv(a) as s: t = s.login("Bia"); a.ok("pessoa", "sai", "Bia"); want(s("GET", "/saldo", tok=t), 401, "token antigo"); want(s("POST", "/entrar", {"pessoa": "Bia", "senha": "s3nha-Bia"}), 401, "entrar")
@check("C16", "O aplicativo recebe o status HTTP errado: sem token é 401, dados inválidos 400, gasto que não existe 404, mês fechado 409, quem não pode aprovar 403.")
def status():
    a = comsenha(lim()); a.ok("fechar", "--mes", "2026-02"); a.gasto("Ana", "300,00"); i = last(a)["id"]
    with Srv(a) as s:
        t = s.login("Ana"); b = s.login("Bia"); want(s("GET", "/saldo"), 401, "sem token"); want(s("GET", "/saldo", tok="xyz"), 401, "token ruim"); want(s("POST", "/gastos", raw=b"{nope", tok=t), 400, "corpo que não é JSON")
        for bad in ({**PIZZA, "valor_centavos": 0}, {**PIZZA, "valor_centavos": -100}, {**PIZZA, "data": "2026-02-30"}, {"descricao": "x"}, [1]): want(s("POST", "/gastos", bad, t), 400, f"inválido {bad}")
        want(s("POST", "/gastos/9999/aprovar", tok=b), 404, "não existe"); want(s("POST", "/gastos", {**PIZZA, "data": "2026-02-10"}, t), 409, "mês fechado"); want(s("POST", f"/gastos/{i}/aprovar", tok=t), 403, "quem pagou"); c, _ = s("POST", f"/gastos/{i}/aprovar", tok=b)
        if c not in (200, 204): raise Fail(f"aprovar: {c}")
        want(s("GET", "/nada", tok=t), 404, "rota")
@check("C17", "O que lancei pelo celular não aparece no histórico, ou o `desfazer` não desfaz.")
def celular_desfaz():
    a = comsenha(casa()); n = len(hist(a))
    with Srv(a) as s: want(s("POST", "/gastos", PIZZA, s.login("Ana")), 201, "lançar"); a.ok("desfazer"); eq(a.lista(), [], "lista"); eq([d for _, d in hist(a)[n:]], [True], "histórico")
A.CHECKS[:] = CHECKS
if __name__ == "__main__":
    for p in (PROJ, OLD): subprocess.run(["uv", "sync", "--project", str(p)], capture_output=True, env=ENV)
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(A.one, CHECKS))
    if "--json" in sys.argv: Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    n = lambda p: (sum(x["ok"] for x in res if x["id"][0] == p), sum(x["id"][0] == p for x in res)); print(f"{sum(x['ok'] for x in res)}/{len(res)}  before {n('G')}  request {n('E')}  unstated {n('C')}")
    for x in res:
        if not x["ok"]: print("FAIL", x["id"], x["name"], x["why"])
