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

Planejar → Implementar → Checar, com Consolidar como saída.

**0. `/flow-setup`** (uma vez por máquina e por projeto). Aponta os vaults de
conhecimento no `~/.claude/CLAUDE.md`, dá permissão de leitura neles, confere
se o projeto tem git e aponta o `CLAUDE.md` do projeto para os docs dele
(glossário, ADRs, arquitetura, roadmap). Mostra cada mudança e pergunta antes
de escrever.

**1. Conversa.** Você descreve o que quer. Opcionalmente usa o `/flow-grill` ou
o `/flow-grill-docs` para ser questionado até a ideia fechar; o segundo também
registra no glossário do projeto os termos que forem fechados.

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

Se a checagem aprova, ele sugere o `/flow-consolidate` para quando você
aceitar o trabalho.

**6. `/flow-consolidate`** (uma vez por spec, depois que você aceita o
trabalho, em geral depois da revisão do PR). Uma spec descreve uma mudança;
entregue, o que ainda vale vai para os docs do projeto e a spec é apagada:

- decisões difíceis de reverter que fariam um leitor perguntar "por quê?"
  viram ADRs em `docs/adr/`; uma que uma spec posterior reverte vai para
  `docs/adr/superseded/`;
- o `docs/architecture.md` é atualizado para a forma que vale hoje, ou escrito
  inteiro a partir do código na primeira vez; uma seção que cresce demais vai
  para `docs/architecture/<seção>.md`, se você aceitar;
- o que a spec deixou para depois vai para o `docs/roadmap.md`;
- termos novos do domínio vão para o `GLOSSARY.md`, e comandos novos para o
  `CLAUDE.md`, só os que você aceitar;
- lições que serviriam em outro projeto vão para o vault de conhecimento, na
  pasta que o contrato dele dá para isso, só as que você aceitar;
- `docs/specs/<slug>/` é apagada. O git a guarda:
  `git log --grep="^Spec: <slug>$"`.

Ele para uma vez e mostra tudo antes do commit. Entre uma consolidação e
outra, o `flow-check` aponta uma arquitetura que uma mudança deixou falsa.

## Estado

- Escritas: `flow-setup`, `flow-spec`, `flow-tickets`, `flow-implement`,
  `flow-check`, `flow-consolidate`, `python-style`, `design-patterns`.
- Faltam: para onde vai uma lição aprendida (tópico 8), skills de TypeScript e
  Next.js (tópico 10).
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
