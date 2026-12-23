Quero um programa de linha de comando em Python para controlar as contas divididas da minha república. O nome é `racha`, e eu rodo da pasta do projeto com `uv run racha ...`. Guarda tudo num SQLite, no caminho da variável `RACHA_DB`.

Vou chamar esses comandos de um script meu, então os nomes precisam ser exatamente estes:

- `racha pessoa add NOME [--desde AAAA-MM-DD]` e `racha pessoa sai NOME` (quando alguém se muda)
- `racha gasto add --pagou NOME --valor 120,50 --descricao "mercado" [--data AAAA-MM-DD] [--dividir NOME,NOME]`, `racha gasto apagar ID` e `racha gasto lista [--mes AAAA-MM]`
- `racha fixo add --pagou NOME --valor 1500,00 --descricao "aluguel" --dia 5 [--dividir NOME,NOME]` e `racha fixo lancar --mes AAAA-MM` (lança os gastos fixos daquele mês)
- `racha pagar --de NOME --para NOME --valor 40,00` (quando alguém acerta uma dívida)
- `racha saldo` (quanto cada um tem a receber ou a pagar) e `racha acerto` (quem paga quem para zerar tudo)
- `racha importar extrato.csv` (tem um exemplo na pasta, `exemplo.csv`)
- `racha fechar --mes AAAA-MM`

`saldo`, `acerto` e `gasto lista` aceitam `--json`, com os valores em centavos inteiros:

- `saldo --json`: `[{"pessoa": "Ana", "saldo_centavos": 6667}]`, positivo é quem tem a receber
- `acerto --json`: `[{"de": "Bia", "para": "Ana", "valor_centavos": 3333}]`
- `gasto lista --json`: `[{"id": 1, "data": "2026-03-10", "descricao": "mercado", "valor_centavos": 10000, "pagou": "Ana", "divisao": {"Ana": 3334, "Bia": 3333}}]`

Se der errado, sai com código diferente de zero e uma mensagem no stderr.
