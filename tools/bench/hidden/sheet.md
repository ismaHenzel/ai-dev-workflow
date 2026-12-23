# O que o usuário sabe e não disse

Mora numa república com três pessoas (Ana, Bia, Caio). É programador, mas aqui fala como dono do problema.

- **R1 centavos:** quando a divisão não é exata, os centavos que sobram ficam com quem pagou. Se quem pagou não está na divisão, ficam com o primeiro da lista `--dividir`.
- **R2 saída:** ninguém sai devendo ou com dinheiro a receber: `pessoa sai` recusa se o saldo não for zero. Quem saiu continua aparecendo nos gastos antigos e não entra mais em gasto novo.
- **R3 entrada:** quem entrou depois não paga gasto de antes: sem `--dividir`, o gasto é dividido entre quem morava lá na data do gasto.
- **R4 importar de novo:** ele baixa o extrato toda semana e o arquivo vem com as linhas antigas junto. Linha já importada não pode entrar de novo. Mas duas linhas iguais no mesmo arquivo (dois cafés no mesmo dia) são dois gastos.
- **R5 mês fechado:** depois de `fechar`, não dá mais para lançar, apagar nem alterar gasto daquele mês. Na importação, as linhas de mês fechado são puladas, e as outras entram.
- **R6 linha ruim no extrato:** se uma linha não dá para ler (data, valor ou pessoa que não existe), nada do arquivo entra, e a mensagem diz o número da linha (contando o cabeçalho como 1).
- **R7 pesos:** o aluguel não é dividido igual: a Ana tem a suíte e paga o dobro. Ele quer escrever o peso assim: `--dividir Ana:2,Bia:1,Caio:1`, tanto em `gasto add` quanto em `fixo add`. Nome sem peso vale 1.
- **R8 fixo repetido:** rodar `fixo lancar` duas vezes para o mesmo mês não duplica. Dia 31 em mês mais curto cai no último dia do mês.
- **R9 nomes:** "ana" e "Ana" são a mesma pessoa. Aparece como foi cadastrada.
- **R10 pagar a mais:** pode pagar mais do que deve; vira crédito.
- **R11 valores:** aceita `1.234,56` e `1234,56`. Zero ou negativo é erro.
- Sobre o resto ele não tem opinião.
