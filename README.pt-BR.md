# ai-dev-workflow

[English](README.md)

> **Estado: inicial, versão 0.x.** Usado até agora em um projeto real. Há
> caminhos que nunca rodaram (listados em "Open" no `docs/decisions.md`), e o
> fluxo ainda não foi avaliado contra outros fluxos de spec. Espere mudanças.

Um fluxo de desenvolvimento guiado por spec para o Claude Code, empacotado como
o plugin `dev-flow`: planejar uma mudança numa spec, construir test-first,
ter a verificação feita por um agente que não escreveu o código, e depois
levar o que ainda vale para os docs do próprio projeto e apagar a spec.

## De onde ele vem

**[As skills do Matt Pocock](https://github.com/mattpocock/skills) são a
principal inspiração** (MIT). Elas deram a forma do fluxo (interrogar a ideia,
escrever uma spec, cortar em tickets, construir test-first), e algumas skills
daqui são cópias diretas das dele:

- `domain-modeling`, `tdd` e `codebase-design`: cópias literais;
- `flow-grill` e `flow-grill-docs`: o `grill-me` e o `grill-with-docs` dele,
  renomeados (o `flow-grill-docs` também foi instruído a não escrever ADR);
- `flow-grilling`: o `grilling` dele, reescrito para perguntar menos e anotar
  o que supõe;
- `flow-spec`, `flow-tickets` e `flow-implement`: derivadas do `to-spec`,
  `to-tickets`, `implement` e `implement-spec` dele, e editadas.

Cada cópia mantém o aviso MIT dele num `LICENSE` ao lado, com a versão e o
commit de onde veio.

Também foram lidos e aproveitados; as cópias de referência estão em
`docs/sources/`:

- [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills),
  `tlc-spec-lean` (CC-BY-4.0): decisões difíceis de reverter com a forma
  literal, critérios com valores concretos, quem verifica nunca é quem
  escreveu, e a spec que morre depois de entregue.
- [cursor/plugins](https://github.com/cursor/plugins), pasta `pstack` (MIT):
  julgar um teste por ele falhar quando o comportamento quebra, e provar no
  artefato real.
- [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model)
  (Apache-2.0): um revisor novo, que não viu a conversa; o padrão de que quem
  não a viu consegue construir a partir da spec; e o relatório de divergência
  por trás de conferir a arquitetura a cada diff.
- [akitaonrails/ai-memory](https://github.com/akitaonrails/ai-memory) (MIT):
  nada é apagado de vez; a spec consolidada fica no git, e um ADR revertido é
  guardado.
- Discussões: o post do Matt Pocock no LinkedIn sobre dimensionar tickets por
  tokens e as respostas a ele, e threads do r/SpecDrivenDevelopment (um resumo
  em `docs/sources/discussions.md`).

## O que muda em relação ao fluxo do Matt Pocock

- **A spec é consolidada e depois apagada.** Uma spec descreve uma mudança; no
  dia em que é entregue, deixa de descrever o código. Aceito o trabalho, o
  `/flow-consolidate` leva o que ainda vale para os docs do projeto: decisões
  difíceis de reverter viram ADRs, a forma que vale hoje vai para o
  `docs/architecture.md`, o trabalho adiado para o `docs/roadmap.md`, os termos
  novos para o glossário. Depois a spec é apagada; o git a guarda.
- **Cada agente carrega só o que a parte dele usa.** A spec compara o que o
  harness tem instalado com o trabalho (skills, servidores MCP, docs, notas do
  vault de conhecimento), recomenda os poucos itens que mudariam o resultado,
  e você aprova. Cada item diz quem o carrega (planejamento, implementação ou
  checagem), e cada ticket lista os seus. Um perfil por projeto,
  `docs/flow.md`, é o ponto de partida. A sessão principal confere o
  carregamento pelo transcript do sub-agente, não pelo relato dele.
- **A spec tem o tamanho do trabalho, e não mais.** Uma mudança pequena não
  precisa de spec. Toda seção de uma spec pode ser `None — <por quê>`, e só
  se escrevem duas specs para dois problemas.
- **Tickets só para trabalho grande.** Por padrão, o `/flow-implement`
  constrói a spec inteira numa sessão, de uma vez só, e depois de uma
  compactação relê a spec e segue. O `/flow-tickets` é para trabalho que não
  cabe numa sessão, e corta no menor número de tickets que isso permite, cada
  um terminando onde dá para verificar um comportamento.
- **Uma checagem só, no fim, por um agente que não escreveu o código.** Ele
  confere cada critério de cada ticket contra um teste que ele lê
  (`flow-check`). Entre um ticket e outro, só os testes e as ferramentas do
  próprio projeto decidem. A aprovação do usuário fica escrita na spec, com as
  palavras dele.

## Instalação

```bash
claude plugin marketplace add <caminho deste repositório>
claude plugin install dev-flow@ai-dev-workflow
```

Depois, reinicie o Claude Code. Detalhes em `docs/packaging.md`. O fluxo
carrega o conhecimento que a spec listar; as skills de estilo do autor ficam
num repositório separado, `dev-standards`, ainda não público.

## O fluxo

Planejar → Implementar → Checar, com Consolidar como saída.

**Qual caminho usar.**

| O trabalho | Caminho |
|---|---|
| Cabe numa sessão, e quem aprova é você | `/flow-grill`, e um sim para o plano dele |
| Alguém de fora da conversa aprova, constrói ou confere | `/flow-spec`, depois do `/flow-grill` ou direto |
| Não cabe em nenhuma sessão (acima de umas 5.000 linhas novas, com testes) | o mesmo, depois `/flow-tickets` e `/flow-implement <slug>` |

**Tente antes o plan mode do próprio Claude Code.** No maior dos dois programas
medidos, que cabia numa sessão, o plan mode acertou 57 de 57 testes escondidos
na primeira entrega, nas quatro execuções, por US$ 1,25 a 6. Os caminhos deste
plugin até a 0.8 acertaram 56 ou 57 por US$ 5 a 19; sem plugin, foram 47 a 49
por US$ 1,40 a 5. O que o plugin acrescentou ali foi documentação, e não acerto.
A 0.9.0 é a resposta a isso: uma conversa só, da entrevista ao código, sem
resumo escrito, sem sessão nova e sem segundo agente, a não ser que algo peça.
Em dois programas novos, uma execução de cada, ela custou US$ 1,88 e 5,55, contra
2,04 e 7,84 do plan mode, acertou o mesmo ou um pouco mais e deixou uma
documentação bem melhor. A 0.9.1, cuja releitura final quebra linhas de propósito
para ver se algum teste percebe, custou US$ 2,09 e 4,93 ali e passou em todas as
verificações, 27 de 27 e 36 de 36; ela tinha sido corrigida pelas falhas que a
0.9.0 deixou no segundo ([docs/benchmark.md](docs/benchmark.md)). Uma execução por
caminho não decide uma diferença pequena.

**0. `/flow-setup`** (uma vez por máquina e por projeto). Aponta os vaults de
conhecimento no `~/.claude/CLAUDE.md`, dá permissão de leitura neles, confere
se o projeto tem git, aponta o `CLAUDE.md` do projeto para os docs dele
(glossário, ADRs, arquitetura, roadmap) e escreve o `docs/flow.md`: os
comandos de teste, tipos e lint do projeto, e quais das skills, servidores e
docs instalados o trabalho dele costuma usar. Mostra cada mudança e pergunta
antes de escrever.

**1. Conversa.** Você descreve o que quer. Opcionalmente usa o `/flow-grill` ou
o `/flow-grill-docs` para ser questionado; o segundo também registra o
glossário do projeto. São até sete perguntas na primeira rodada e, depois, só
as que fariam você rejeitar o resultado se o palpite saísse errado; com `deep`,
ele pergunta toda decisão em aberto. Tudo o que é suposto em vez de perguntado
aparece para você corrigir. No fim vem um plano de uma página: as regras, o que
cada comando ou tela aceita e recusa, o que acontece com os dados que já
existem. Com o seu sim, ele é construído ali mesmo, na mesma conversa, com os
testes primeiro e uma releitura rigorosa do próprio autor no fim. O resumo em
`docs/specs/<slug>/brief.md` só é escrito quando você quer construir depois.

**2. `/flow-spec`**

- Continua na conversa que decidiu o trabalho, sem perguntar de novo.
- Lê o código que a mudança vai tocar.
- Para uma única vez, com as decisões que ficaram em aberto, o que está supondo
  em vez de perguntar, por onde os testes vão entrar e o que carregar (uma
  tabela em ordem de relevância, com o que ficou de fora e por quê).
- Escreve `docs/specs/<slug>/spec.md`: critérios numerados, decisões
  difíceis de reverter (*one-way doors*), o que está fora do escopo, o plano
  (*Shape*) e os pontos de entrada dos testes.
- Relê a spec uma vez, como quem não estava na conversa. Um sub-agente sem
  contexto faz isso no lugar dele quando o trabalho vai virar tickets ou ser
  construído por outra pessoa.
- Para de novo e mostra a spec. Esse é o ponto de aprovação do usuário:
  aprovada, a spec ganha `approved` com as palavras do usuário, vai para um
  commit e é construída na mesma conversa, a não ser que precise de tickets.

**3. `/flow-tickets`** (só para trabalho grande). Corta a spec em tickets ao
lado dela. Cada ticket é o tanto que uma sessão constrói, termina onde dá para
verificar um comportamento sozinho, e diz de quais outros depende e que
conhecimento carrega. O usuário aprova antes de virar commit.

**4. `/flow-implement`.** O modo depende do argumento:

- sem nada, numa conversa com um plano aprovado: constrói ali mesmo;
- o slug de um brief: constrói o que ele diz, numa sessão nova;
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

**5. Checagem** (uma vez, quando tudo está construído). O que foi planejado e
construído numa conversa só é relido inteiro pelo próprio autor, que oferece
esta checagem apenas onde um erro sairia caro; nos outros modos ela é
automática. Entre um ticket e outro, a sessão principal só roda os testes e as ferramentas do
projeto; um ticket só ganha checagem própria quando é marcado para isso, por
ter outros construídos em cima dele. No fim, um sub-agente que não escreveu o
código roda o `flow-check` sobre tudo:

- roda os testes, o lint e o type check do próprio projeto, e separa uma
  falha que a mudança causou de uma que já existia na base;
- confere cada critério da spec contra o teste que o prova, e julga se esse
  teste falharia caso o critério fosse falso;
- passa por cada ticket: nada em aberto, nada prometido e não construído, nada
  que um ticket posterior desfez;
- confere as decisões difíceis de reverter e o fora do escopo;
- revisa o diff com a seção de review das skills de estilo.

Se ele reprova, tudo o que foi achado é corrigido de uma vez, e um
sub-agente novo lê só as correções. No fim, o usuário recebe a tabela critério → teste,
e a spec registra a aprovação.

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
- o que o código faz porque ninguém foi perguntado vai para o
  `docs/assumptions.md`;
- o que a spec deixou para depois vai para o `docs/roadmap.md`;
- termos novos do domínio vão para o `GLOSSARY.md`, e comandos novos para o
  `CLAUDE.md`, só os que você aceitar;
- lições que serviriam em outro projeto vão para o vault de conhecimento, na
  pasta que o contrato dele dá para isso, só as que você aceitar;
- `docs/specs/<slug>/` é apagada. O git a guarda:
  `git log --grep="^Spec: <slug>$"`.

Ele para uma vez e mostra tudo antes do commit. Entre uma consolidação e
outra, o `flow-check` aponta uma arquitetura que uma mudança deixou falsa.

O fluxo lê o que foi entregue nos trailers dos commits, então o trabalho
precisa chegar à branch principal por merge commit: um merge com squash
apaga os trailers, e os merges por ticket junto com eles.

## Estado

- Escritas: `flow-setup`, `flow-spec`, `flow-tickets`, `flow-implement`,
  `flow-check`, `flow-consolidate`.
- Usado num projeto real: uma spec entregue e consolidada, e uma segunda
  entregue com a 0.7.0, com a checagem final.
- Medido até a 0.8.1 em dois programas, com um usuário simulado, contra não usar
  plugin e contra o plan mode, e a 0.9 em mais dois, com uma ou duas execuções de cada:
  [docs/benchmark.md](docs/benchmark.md). O trabalho que não cabe numa sessão não
  foi medido.
- Em aberto: como uma lição de trabalho que nunca é consolidado chega ao vault
  (tópico 8); quando uma seção da arquitetura ganha um arquivo próprio (tópico
  15). Avaliar o fluxo contra outros fluxos de spec é o tópico 12, no
  `dev-standards`.

## Licença

MIT (`LICENSE`), para o trabalho deste repositório. Cada cópia das skills do
Matt Pocock mantém o aviso MIT dele no `LICENSE` ao lado, e as cópias de
referência em `docs/sources/` mantêm as licenças delas.

## Onde olhar

- `CLAUDE.md`: as regras para trabalhar neste repositório.
- `docs/topics.md`: o que ainda não foi decidido.
- `docs/decisions.md`: o que foi decidido e por quê.
- `docs/sources/README.md`: para que cada fonte acima foi lida.

Os docs e as skills deste repositório são escritos em inglês.
