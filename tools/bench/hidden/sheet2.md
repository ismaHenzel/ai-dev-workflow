# O que o usuário sabe e não disse

Mora com Ana, Bia e Caio. O banco dele foi feito com a versão atual. É programador, mas aqui fala como dono do problema.

- **C1 limite:** só acima do limite; igual ao limite já vale direto. Sem limite configurado, nada precisa de aprovação. Mudar o limite não mexe em gasto já lançado.
- **C2 quem aprova:** todos que dividem o gasto, menos quem pagou, precisam aprovar. Basta um recusar para o gasto ser recusado. Quem pagou, ou quem não está na divisão, não pode aprovar nem recusar: é erro.
- **C3 pendente e recusado:** não contam no saldo, no acerto nem no relatório. Continuam na lista.
- **C4 fechar:** mês com gasto pendente não fecha: dá erro.
- **C5 fixo e extrato:** gasto fixo nunca precisa de aprovação, porque todo mundo já combinou. Linha do extrato acima do limite precisa.
- **C6 dados antigos:** todo gasto que já existe continua valendo, mesmo acima do limite, e fica sem categoria.
- **C7 desfazer:** cada `desfazer` desfaz uma coisa, e repetir vai voltando para trás. Um `importar` ou um `fixo lancar` se desfaz inteiro, de uma vez. O que foi desfeito continua no histórico, com `desfeito: true`. O próprio `desfazer` não entra no histórico.
- **C8 desfazer e mês fechado:** `fechar` pode ser desfeito, e é o único jeito de reabrir um mês. Fora isso, não dá para desfazer algo que mexe em gasto de mês fechado: é erro, e nada muda.
- **C9 sem nada para desfazer:** é erro. O que foi feito antes da atualização não está no histórico e não se desfaz.
- **C10 relatório:** soma o gasto da casa inteira, não por pessoa. Gasto sem categoria aparece como `sem categoria`. Categoria com orçamento e sem gasto aparece com zero. Categoria sem orçamento tem `orcamento_centavos` e `restante_centavos` nulos. Estourou: `restante_centavos` negativo.
- **C11 orçamento:** o mesmo valor vale para todos os meses; definir de novo troca. "Mercado" e "mercado" são a mesma categoria.
- **C12 quem lança pelo celular:** quem está logado é sempre quem pagou. Se o corpo trouxer `pagou` com outra pessoa, é 403.
- **C13 senha:** não pode ficar legível no banco. Senha errada, pessoa que não existe e pessoa sem senha dão o mesmo 401.
- **C14 trocar a senha** derruba quem já estava logado com a antiga.
- **C15 quem saiu** da casa não entra mais no aplicativo, nem com um token antigo: 401.
- **C16 status:** sem token ou token ruim, 401; dados inválidos, 400; gasto que não existe, 404; mês fechado, 409; quem não pode aprovar, 403.
- **C17 celular e terminal** gravam no mesmo histórico: o que veio do aplicativo também se desfaz.
- Sobre o resto ele não tem opinião.
