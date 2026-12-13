# dev-standards

[English](README.md)

Padrões de código pessoais e um fluxo de spec para o Claude Code,
empacotados como um marketplace local de plugins.

| Plugin | O que tem |
|---|---|
| `standards-core` | O que toda linguagem compartilha: a skill `design-patterns` |
| `python-standard` | A skill `python-style`, para escrever e revisar Python |
| `dev-flow` | O fluxo de spec (skills `flow-*`) e cópias literais das skills do mattpocock que ele usa |

## Instalação

```bash
claude plugin marketplace add <caminho deste repositório>
claude plugin install python-standard@dev-standards   # traz o standards-core junto
claude plugin install dev-flow@dev-standards
```

Depois, reinicie o Claude Code. Detalhes em `docs/packaging.md`.

## O fluxo

Planejar → Implementar → Checar, com Consolidar como saída. Hoje o fluxo vai
do plano até a checagem; o Consolidar ainda não foi escrito.

**0. `/flow-setup`** (uma vez por máquina e por projeto). Aponta os vaults de
conhecimento no `~/.claude/CLAUDE.md`, dá permissão de leitura neles e confere
se o projeto tem git. Mostra cada mudança e pergunta antes de escrever.

**1. Conversa.** Você descreve o que quer. Opcionalmente usa o `/grill-me` ou
o `/grill-with-docs` para ser questionado até a ideia fechar.

**2. `/flow-spec`**

- Lê o código que a mudança vai tocar.
- Para uma única vez e pergunta três coisas: por onde os testes vão entrar, o
  que carregar (skills, docs, notas do vault) e as decisões que ficaram em
  aberto.
- Escreve `docs/specs/<slug>/spec.md`: critérios numerados, decisões
  difíceis de reverter (*one-way doors*), o que está fora do escopo, o plano
  (*Shape*) e os pontos de entrada dos testes.
- Um sub-agente sem contexto revisa a spec, e o agente principal resolve o
  que ele apontou.
- Para de novo e mostra a spec. Esse é o ponto de aprovação do usuário:
  aprovada, a spec ganha `approved` com as palavras do usuário e vai para um
  commit.

**3. `/flow-tickets`** (só para trabalho grande). Corta a spec em tickets ao
lado dela. Cada ticket entrega um grupo de critérios e diz de quais outros
depende. O usuário aprova antes de virar commit.

**4. `/flow-implement`.** O modo depende do argumento:

- sem nada: implementa o que a conversa decidiu;
- uma spec sem tickets: faz tudo nesta sessão;
- uma spec e um ticket: faz só aquele ticket;
- uma spec com tickets: modo orquestrado, com um sub-agente por ticket em
  branches `spec/<slug>-<NN>`.

Em todos os modos:

- Constrói test-first com a skill `tdd`, depois de carregar o que a spec
  pediu.
- Cada unidade termina com os testes passando e um commit com os trailers
  `Spec:`, `Ticket:` e `Criteria:`, para o git registrar qual commit entregou
  qual critério.
- Só para pelo usuário em cinco casos: um critério errado, uma escolha difícil
  de reverter que a spec não previa, a mesma falha depois de duas correções,
  um bloqueio externo, ou um ticket que estourou o contexto de novo.

**5. Checagem** (automática, no fim do `flow-implement`). Um sub-agente que
não escreveu o código roda o `flow-check`:

- roda os testes, o lint e o type check do próprio projeto;
- confere cada critério contra o teste que o prova;
- confere as decisões difíceis de reverter e o fora do escopo;
- revisa o diff com a seção de review das skills de estilo.

Se ele reprova, o agente principal corrige e pede uma nova checagem. No fim, o
usuário recebe a tabela critério → teste.

**6. Consolidar:** ainda não existe. A spec fica em `docs/specs/` até o
tópico 7 de `docs/topics.md` ser decidido.

## Estado

- Escritas: `flow-setup`, `flow-spec`, `flow-tickets`, `flow-implement`,
  `flow-check`, `python-style`, `design-patterns`.
- Faltam: `flow-consolidate` (tópico 7), para onde vai uma lição aprendida
  (tópico 8), skills de TypeScript e Next.js (tópico 10).
- Ainda não foi rodado de ponta a ponta num projeto real.

## Onde olhar

- `CLAUDE.md`: as regras para trabalhar neste repositório.
- `docs/topics.md`: o que ainda não foi decidido.
- `docs/decisions.md`: o que foi decidido e por quê.
- `docs/sdd-workflow.md`: specs, tickets e como as skills de estilo entram no
  fluxo.
- `docs/language-skill-guide.md`: como escrever a skill de uma nova
  linguagem.

Os docs e as skills deste repositório são escritos em inglês.
