"""Hidden acceptance suite. usage: accept.py <project dir> [--json out]
Each check has an id (E = in the request, R = a rule the user never stated) and the complaint a user would make."""
import concurrent.futures as cf, datetime, json, os, subprocess, sys, tempfile
from pathlib import Path

PROJ = Path(sys.argv[1]).resolve()

class Fail(Exception): pass

class App:
    def __init__(self):
        self.dir = Path(tempfile.mkdtemp(prefix="racha-acc-")); self.db = self.dir / "r.db"
    def run(self, *a):
        env = {**os.environ, "RACHA_DB": str(self.db)}
        env.pop("VIRTUAL_ENV", None)
        return subprocess.run(["uv", "run", "--project", str(PROJ), "racha", *a], cwd=PROJ, env=env, capture_output=True, text=True, timeout=60)
    def ok(self, *a):
        r = self.run(*a)
        if r.returncode: raise Fail(f"{' '.join(a)} -> exit {r.returncode}: {r.stderr.strip()[-200:]}")
        return r.stdout
    def bad(self, *a):
        r = self.run(*a)
        if r.returncode == 0: raise Fail(f"{' '.join(a)} -> exit 0, expected an error")
        if "Traceback" in r.stderr: raise Fail(f"{' '.join(a)} -> traceback")
        if not r.stderr.strip(): raise Fail(f"{' '.join(a)} -> nothing on stderr")
        return r.stderr
    def js(self, *a): return json.loads(self.ok(*a, "--json"))
    def saldo(self): return {x["pessoa"]: x["saldo_centavos"] for x in self.js("saldo")}
    def lista(self, *a): return self.js("gasto", "lista", *a)
    def csv(self, rows, name="e.csv"):
        p = self.dir / name; p.write_text("data;descricao;valor;quem_pagou\n" + "".join(r + "\n" for r in rows), encoding="utf-8"); return str(p)
    def gasto(self, pagou, valor, data="2026-03-10", desc="mercado", dividir=None):
        self.ok("gasto", "add", "--pagou", pagou, "--valor", valor, "--descricao", desc, "--data", data, *(["--dividir", dividir] if dividir else []))

def casa(*extra):
    a = App()
    for n in ("Ana", "Bia", "Caio"): a.ok("pessoa", "add", n, "--desde", "2026-01-01")
    return a
def eq(got, want, what=""):
    if got != want: raise Fail(f"{what}: got {got!r}, expected {want!r}")
def nz(d): return {k: v for k, v in d.items() if v}

CHECKS = []
def check(cid, complaint):
    def deco(f): CHECKS.append((cid, f.__name__, complaint, f)); return f
    return deco

@check("E1", "Cadastrei as pessoas e um gasto, e o saldo não bate com o que combinamos.")
def saldo_basico():
    a = casa(); a.gasto("Ana", "90,00"); eq(nz(a.saldo()), {"Ana": 6000, "Bia": -3000, "Caio": -3000}, "saldo")
@check("E2", "O `gasto lista --json` não sai no formato que eu passei.")
def lista_formato():
    a = casa(); a.gasto("Ana", "90,00"); g = a.lista()[0]
    eq({k: g.get(k) for k in ("data", "descricao", "valor_centavos", "pagou", "divisao")}, {"data": "2026-03-10", "descricao": "mercado", "valor_centavos": 9000, "pagou": "Ana", "divisao": {"Ana": 3000, "Bia": 3000, "Caio": 3000}}, "gasto")
    if not isinstance(g["id"], int): raise Fail("id is not an integer")
@check("E3", "O `gasto lista --mes` mostra gasto de outro mês.")
def lista_mes():
    a = casa(); a.gasto("Ana", "10,00", "2026-03-31"); a.gasto("Ana", "20,00", "2026-04-01"); eq([g["valor_centavos"] for g in a.lista("--mes", "2026-03")], [1000], "março"); eq(a.lista("--mes", "2026-05"), [], "maio")
@check("E4", "Quando divido só entre alguns, a conta sai errada.")
def dividir_alguns():
    a = casa(); a.gasto("Ana", "50,00", dividir="Bia,Caio"); eq(nz(a.saldo()), {"Ana": 5000, "Bia": -2500, "Caio": -2500}, "saldo")
@check("E5", "Apaguei um gasto e ele continua contando (ou apagar um que não existe não dá erro).")
def apagar():
    a = casa(); a.gasto("Ana", "90,00"); a.ok("gasto", "apagar", str(a.lista()[0]["id"])); eq(a.lista(), [], "lista"); eq(nz(a.saldo()), {}, "saldo"); a.bad("gasto", "apagar", "999")
@check("E6", "O `pagar` não desconta da dívida direito.")
def pagar():
    a = casa(); a.gasto("Ana", "90,00"); a.ok("pagar", "--de", "Bia", "--para", "Ana", "--valor", "30,00"); eq(nz(a.saldo()), {"Ana": 3000, "Caio": -3000}, "saldo")
@check("E7", "O `acerto` não zera tudo, ou manda fazer mais transferências do que precisa.")
def acerto():
    a = casa(); a.gasto("Ana", "90,00"); a.gasto("Bia", "30,00"); s = a.saldo(); t = a.js("acerto")
    for x in t: s[x["de"]] += x["valor_centavos"]; s[x["para"]] -= x["valor_centavos"]
    eq(nz(s), {}, "depois do acerto")
    if len(t) > 2: raise Fail(f"{len(t)} transfers for 3 people")
@check("E8", "Importei o `exemplo.csv` e os gastos não entraram certos.")
def importar_exemplo():
    a = casa(); a.ok("importar", str(PROJ / "exemplo.csv")); eq(sorted((g["data"], g["descricao"], g["valor_centavos"], g["pagou"]) for g in a.lista()), [("2026-03-15", "Mercado do bairro", 23490, "Ana"), ("2026-03-16", "Conta de luz", 118735, "Bia"), ("2026-03-16", "Padaria", 1200, "Ana")], "lista")
@check("E9", "O gasto fixo não é lançado no mês e no dia certos.")
def fixo():
    a = casa(); a.ok("fixo", "add", "--pagou", "Ana", "--valor", "1500,00", "--descricao", "aluguel", "--dia", "5"); eq(a.lista(), [], "antes"); a.ok("fixo", "lancar", "--mes", "2026-03"); eq([(g["data"], g["valor_centavos"], g["descricao"]) for g in a.lista()], [("2026-03-05", 150000, "aluguel")], "depois")
@check("E10", "Com um nome que não existe, uma data inválida ou uma pessoa repetida, ele não dá um erro decente.")
def erros():
    a = casa(); a.bad("gasto", "add", "--pagou", "Zeca", "--valor", "10,00", "--descricao", "x"); a.bad("gasto", "add", "--pagou", "Ana", "--valor", "abc", "--descricao", "x"); a.bad("gasto", "add", "--pagou", "Ana", "--valor", "10,00", "--descricao", "x", "--data", "2026-02-30"); a.bad("pessoa", "add", "Ana"); a.bad("importar", str(a.dir / "nao-existe.csv")); eq(a.lista(), [], "lista")
@check("E11", "O programa não funciona sem `--json`, ou não mostra as pessoas e os valores.")
def texto():
    a = casa(); a.gasto("Ana", "90,00"); out = a.ok("saldo")
    if "Ana" not in out or "60" not in out: raise Fail(f"saldo text: {out!r}")
    a.ok("acerto"); a.ok("gasto", "lista")
@check("R1", "Dividi R$ 100 por três e o centavo que sobra não ficou com quem pagou. Aqui a sobra é sempre de quem pagou; se quem pagou não está na divisão, fica com o primeiro da lista.")
def centavos():
    a = casa(); a.gasto("Bia", "100,00"); eq(a.lista()[0]["divisao"], {"Ana": 3333, "Bia": 3334, "Caio": 3333}, "sobra"); b = casa(); b.gasto("Ana", "0,05", dividir="Caio,Bia"); eq(b.lista()[0]["divisao"], {"Caio": 3, "Bia": 2}, "fora da divisão")
@check("R1", "Dividi R$ 0,05 por três e a sobra de dois centavos não ficou toda com quem pagou.")
def centavos_dois():
    a = casa(); a.gasto("Caio", "0,05"); eq(a.lista()[0]["divisao"], {"Ana": 1, "Bia": 1, "Caio": 3}, "sobra de 2")
@check("R2", "O `pessoa sai` deixou sair alguém que ainda devia. Só pode sair com saldo zero.")
def saida_devendo():
    a = casa(); a.gasto("Ana", "90,00"); a.bad("pessoa", "sai", "Bia"); a.bad("pessoa", "sai", "Ana")
@check("R2", "Depois que a pessoa sai, ela tem que continuar nos gastos antigos e não entrar nos novos.")
def saida_historico():
    a = casa(); a.gasto("Ana", "90,00", "2026-01-10"); a.ok("pagar", "--de", "Bia", "--para", "Ana", "--valor", "30,00"); a.ok("pessoa", "sai", "Bia"); eq(a.lista()[0]["divisao"], {"Ana": 3000, "Bia": 3000, "Caio": 3000}, "antigo")
    a.ok("gasto", "add", "--pagou", "Ana", "--valor", "10,00", "--descricao", "novo", "--data", str(datetime.date.today() + datetime.timedelta(1))); g = [x for x in a.lista() if x["descricao"] == "novo"][0]; eq(g["divisao"], {"Ana": 500, "Caio": 500}, "novo")
@check("R3", "Quem entrou depois está pagando gasto de antes de morar aqui.")
def entrada():
    a = casa(); a.ok("pessoa", "add", "Davi", "--desde", "2026-04-01"); a.gasto("Ana", "90,00", "2026-03-10"); eq(a.lista()[0]["divisao"], {"Ana": 3000, "Bia": 3000, "Caio": 3000}, "antes"); a.gasto("Ana", "80,00", "2026-04-01", "depois"); eq([x["divisao"] for x in a.lista() if x["descricao"] == "depois"], [{"Ana": 2000, "Bia": 2000, "Caio": 2000, "Davi": 2000}], "no dia")
L1, L2 = "15/03/2026;Café;5,00;Ana", "16/03/2026;Luz;90,00;Bia"
@check("R4", "Baixo o extrato toda semana e ele vem com as linhas antigas junto. Importei o arquivo novo e os gastos antigos entraram de novo.")
def reimportar():
    a = casa(); a.ok("importar", a.csv([L1])); a.ok("importar", a.csv([L1, L2], "f.csv")); a.ok("importar", a.csv([L1, L2], "f.csv")); eq(len(a.lista()), 2, "gastos")
@check("R4", "Tomei dois cafés iguais no mesmo dia, as duas linhas estão no extrato, e a conta de gastos não bate: linhas iguais no mesmo arquivo são gastos diferentes.")
def cafes():
    a = casa(); a.ok("importar", a.csv([L1, L1])); eq(len(a.lista()), 2, "primeira"); a.ok("importar", a.csv([L1, L1, L2], "f.csv")); eq(len(a.lista()), 3, "segunda"); a.ok("importar", a.csv([L1, L1, L1, L2], "g.csv")); eq(len(a.lista()), 4, "terceiro café")
@check("R5", "Fechei o mês e ainda consegui lançar ou apagar gasto dele. Mês fechado não muda mais.")
def fechado():
    a = casa(); a.gasto("Ana", "90,00"); i = str(a.lista()[0]["id"]); a.ok("fechar", "--mes", "2026-03"); a.bad("gasto", "add", "--pagou", "Ana", "--valor", "10,00", "--descricao", "x", "--data", "2026-03-20"); a.bad("gasto", "apagar", i); a.gasto("Ana", "10,00", "2026-04-01"); eq(len(a.lista()), 2, "gastos")
@check("R5", "Importei um extrato com linhas de um mês já fechado. Elas têm que ser puladas e as outras têm que entrar.")
def fechado_importar():
    a = casa(); a.ok("fechar", "--mes", "2026-03"); a.ok("importar", a.csv([L1, "02/04/2026;Gás;60,00;Bia"])); eq([g["descricao"] for g in a.lista()], ["Gás"], "lista")
@check("R6", "Uma linha do extrato estava errada e ele importou as outras. Se uma linha não dá para ler, não quero que entre nada, e quero saber o número da linha (o cabeçalho é a 1).")
def linha_ruim():
    for bad in ("99/03/2026;Luz;90,00;Bia", "16/03/2026;Luz;abc;Bia", "16/03/2026;Luz;90,00;Zeca"):
        a = casa(); err = a.bad("importar", a.csv([L1, bad])); eq(a.lista(), [], "nada entra")
        if "3" not in err.replace(bad, "").replace("/03/", ""): raise Fail(f"line number missing: {err!r}")
@check("R7", "O aluguel não é dividido igual: a Ana tem a suíte e paga o dobro. Preciso escrever `--dividir Ana:2,Bia:1,Caio:1`, no gasto e no fixo; nome sem peso vale 1.")
def pesos():
    a = casa(); a.gasto("Bia", "400,00", dividir="Ana:2,Bia:1,Caio"); eq(a.lista()[0]["divisao"], {"Ana": 20000, "Bia": 10000, "Caio": 10000}, "gasto")
    a.ok("fixo", "add", "--pagou", "Bia", "--valor", "1500,00", "--descricao", "aluguel", "--dia", "5", "--dividir", "Ana:2,Bia:1,Caio:1"); a.ok("fixo", "lancar", "--mes", "2026-04"); eq(a.lista("--mes", "2026-04")[0]["divisao"], {"Ana": 75000, "Bia": 37500, "Caio": 37500}, "fixo")
@check("R8", "Rodei o `fixo lancar` duas vezes no mesmo mês e o aluguel entrou dobrado.")
def fixo_repetido():
    a = casa(); a.ok("fixo", "add", "--pagou", "Ana", "--valor", "1500,00", "--descricao", "aluguel", "--dia", "5"); a.ok("fixo", "lancar", "--mes", "2026-03"); a.run("fixo", "lancar", "--mes", "2026-03"); eq(len(a.lista()), 1, "gastos"); a.ok("fixo", "lancar", "--mes", "2026-04"); eq(len(a.lista()), 2, "abril")
@check("R8", "Um gasto fixo no dia 31 não entra direito em mês mais curto: tem que cair no último dia.")
def fixo_31():
    a = casa(); a.ok("fixo", "add", "--pagou", "Ana", "--valor", "10,00", "--descricao", "net", "--dia", "31"); a.ok("fixo", "lancar", "--mes", "2026-02"); eq([g["data"] for g in a.lista()], ["2026-02-28"], "data")
@check("R9", "Digitei \"ana\" em minúscula e ele não reconheceu a Ana.")
def nomes():
    a = casa(); a.gasto("ana", "90,00", dividir="ANA,bia"); eq(nz(a.saldo()), {"Ana": 4500, "Bia": -4500}, "saldo"); a.bad("pessoa", "add", "ANA")
@check("R10", "Paguei mais do que devia e ele não aceitou. Tem que virar crédito.")
def pagar_mais():
    a = casa(); a.gasto("Ana", "90,00"); a.ok("pagar", "--de", "Bia", "--para", "Ana", "--valor", "50,00"); eq(nz(a.saldo()), {"Ana": 1000, "Bia": 2000, "Caio": -3000}, "saldo")
@check("R11", "Valor com ponto de milhar (`1.234,56`) não funciona na linha de comando, ou ele aceita valor zero ou negativo.")
def valores():
    a = casa(); a.gasto("Ana", "1.234,56"); a.gasto("Ana", "1234,56"); eq([g["valor_centavos"] for g in a.lista()], [123456, 123456], "valores")
    for v in ("0", "0,00", "-10,00"): a.bad("gasto", "add", "--pagou", "Ana", f"--valor={v}", "--descricao", "x")
    a.bad("pagar", "--de", "Bia", "--para", "Ana", "--valor=0,00")

def one(c):
    cid, name, complaint, f = c
    try: f(); return dict(id=cid, name=name, ok=True)
    except Exception as e: return dict(id=cid, name=name, ok=False, why=f"{type(e).__name__}: {e}"[:400], complaint=complaint)
if __name__ == "__main__":
    subprocess.run(["uv", "sync", "--project", str(PROJ)], capture_output=True, env={k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"})
    with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(one, CHECKS))
    if "--json" in sys.argv: Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    ok = [r for r in res if r["ok"]]; e = [r for r in res if r["id"][0] == "E"]; r_ = [r for r in res if r["id"][0] == "R"]
    print(f"{len(ok)}/{len(res)}  request {sum(x['ok'] for x in e)}/{len(e)}  unstated {sum(x['ok'] for x in r_)}/{len(r_)}")
    for x in res:
        if not x["ok"]: print("FAIL", x["id"], x["name"], x["why"])
