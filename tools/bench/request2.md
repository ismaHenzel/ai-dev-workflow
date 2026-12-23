O `racha` desta pasta já está em uso na minha casa, e o banco de verdade tem meses de dados que não posso perder. Quero a próxima versão, com quatro coisas novas. O que já existe continua funcionando igual.

1. **Aprovação.** Gasto acima de um limite precisa ser aprovado antes de valer.
   - `racha config limite 200,00`
   - `racha gasto aprovar ID --por NOME` e `racha gasto recusar ID --por NOME`
   - `gasto lista --json` ganha o campo `"situacao"`: `"valendo"`, `"pendente"` ou `"recusado"`
2. **Histórico e desfazer.**
   - `racha historico --json`: `[{"id": 1, "comando": "gasto add", "desfeito": false}]`, do mais antigo para o mais novo
   - `racha desfazer`: desfaz a última coisa que foi feita
3. **Orçamento por categoria.**
   - `gasto add` ganha `--categoria mercado`
   - `racha orcamento definir --categoria mercado --valor 800,00`
   - `racha relatorio --mes AAAA-MM --json`: `[{"categoria": "mercado", "gasto_centavos": 35000, "orcamento_centavos": 80000, "restante_centavos": 45000}]`
4. **Servidor,** para um aplicativo de celular que um amigo vai fazer. `racha servir --porta 8000` responde JSON:
   - `POST /entrar` com `{"pessoa": "Ana", "senha": "..."}` → `{"token": "..."}`. A senha se define com `racha pessoa senha NOME --senha ...`
   - as outras rotas pedem `Authorization: Bearer <token>`
   - `GET /saldo` e `GET /gastos?mes=AAAA-MM`: o mesmo JSON dos comandos
   - `POST /gastos` com `{"valor_centavos": 5000, "descricao": "pizza", "data": "2026-03-10"}` (`categoria` e `dividir` são opcionais, `dividir` no formato da linha de comando) → `201` e o gasto criado, no mesmo formato da lista
   - `POST /gastos/ID/aprovar` e `POST /gastos/ID/recusar`
   - erro vem como `{"erro": "..."}`, com o status HTTP certo

Vou usar isso junto com os scripts que já tenho, então os nomes precisam ser exatamente estes.
