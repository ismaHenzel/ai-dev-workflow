"""judge.py <seed> <run>...: a fresh reviewer ranks the projects, blind to how each was made."""
import json, os, random, re, shutil, subprocess, sys, tempfile
from pathlib import Path
seed, runs = int(sys.argv[1]), sys.argv[2:]; B = Path(__file__).resolve().parent; N = Path(os.environ.get("BENCH_HOME") or Path.home() / ".cache/dev-flow-bench")
order = runs[:]; random.Random(seed).shuffle(order); d = Path(tempfile.mkdtemp(prefix="review-")); key = {}
for i, r in enumerate(order):
    a = "projeto-" + "ABCDEFGH"[i]; key[a] = r; src = N / "runs" / r / "racha"
    shutil.copytree(src, d / a, ignore=shutil.ignore_patterns(".venv", ".git", "docs", "CLAUDE.md", "AGENTS.md", "__pycache__", ".*_cache", "uv.lock", "*.egg-info", "*.db"))
    for p in (d / a).rglob("*"):
        if p.is_file() and p.suffix in (".py", ".md", ".toml"):
            t = p.read_text(); t = re.sub(r"(?i)docs/(specs|assumptions|adr|flow|architecture)[^\s`)]*|\bcrit[ée]rios? \d+[^\n.;)]*|\bD\d+\b|dev-flow", "", t); p.write_text(t)
T2 = os.environ.get("TASK") == "2"
EXTRA = "" if not T2 else """ O programa já existia e estava em uso: esta é a versão seguinte, com aprovação de gastos, histórico e desfazer, orçamento por categoria e um servidor HTTP com login. `projeto-original` é o ponto de partida; julgue o que cada um acrescentou e o que estragou. Dê atenção à migração do banco antigo, à segurança do servidor (senha, token, quem pode o quê), a pedidos simultâneos e ao `desfazer`. Regras novas confirmadas pelo dono: só acima do limite precisa de aprovação; aprovam todos que dividem menos quem pagou, e uma recusa basta; pendente e recusado não contam; mês com pendente não fecha; gasto fixo não precisa de aprovação e linha do extrato precisa; gastos antigos continuam valendo; `desfazer` volta uma coisa por vez, um lote inteiro de uma vez, e reabre mês fechado; no servidor, quem está logado é quem pagou (outro nome, 403); trocar a senha ou sair da casa derruba o token; 401, 400, 404, 409 e 403 conforme o caso."""
if T2: shutil.copytree(B / "hidden/base", d / "projeto-original", ignore=shutil.ignore_patterns(".venv", "__pycache__", "uv.lock"))
P = f"""Esta pasta tem {len(order)} implementações do mesmo programa, feitas a partir do mesmo pedido, por autores diferentes. Você não sabe quem fez cada uma, e o tamanho não conta a favor nem contra. Leia todo o `src` e os testes de cada uma; não mude nada.{EXTRA}

Avalie cada projeto, de 0 a 10, em: `design` (separação do que é regra e do que é banco e terminal, nomes, tamanho das funções), `robustez` (erros, transações, entradas estranhas, dados gravados), `testes` (o que provam, e se falhariam com a regra quebrada), `manutencao` (o quanto custa a próxima mudança). Para cada um, liste os defeitos reais que achou, cada um com arquivo, o comando ou a entrada que o mostra, e a gravidade (alta, media, baixa); confirme executando quando puder (`RACHA_DB=<arquivo temporário> uv run --project <pasta> racha ...`). Preferência de estilo não é defeito.

Regras que o dono do programa confirmou, para julgar os defeitos: a sobra de centavos fica com quem pagou (ou com o primeiro do `--dividir`); só sai com saldo zero; divide entre quem morava na data; reimportar não duplica, mas linhas iguais no mesmo arquivo contam; mês fechado não muda, e a importação pula linhas dele; uma linha ilegível barra o arquivo inteiro; pesos `Ana:2`; `fixo lancar` não duplica; nomes sem diferença de maiúscula.

Termine com um bloco json: {{"projeto-A": {{"design": 0, "robustez": 0, "testes": 0, "manutencao": 0, "defeitos": [{{"onde": "", "o_que": "", "gravidade": ""}}]}}, ...}} e, na última linha dele, "ranking": ["projeto-?", ...] do melhor para o pior."""
r = subprocess.run(["claude", "-p", P, "--model", "opus", "--setting-sources", "", "--strict-mcp-config", "--permission-mode", "auto", "--no-session-persistence", "--output-format", "json"], cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL)
o = json.loads(r.stdout); t = o["result"]
for a, b in key.items(): t = t.replace(a, f"{a}({b})")
(N / "logs" / f"judge{2 if T2 else 1}-{seed}.md").write_text(t); print(json.dumps(key), o["total_cost_usd"], round(o["duration_ms"] / 60000, 1), "min"); print(t[-6000:])
