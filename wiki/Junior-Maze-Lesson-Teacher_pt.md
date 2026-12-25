# Meu primeiro labirinto (edição Junior): guia do professor

*[Início](Home_pt) | [Recursos para professores](Teacher-Resources) (em inglês)*

**Baixar:** [Projeto inicial](downloads/Junior-Maze-Starter.zip) · [Projeto pronto](downloads/Junior-Maze-Finished.zip)

---

## Visão geral

| | |
|---|---|
| Idade | De 8 a 9 anos, com a edição **Junior** do PyGameMaker |
| Duração | 90 minutos |
| Os alunos fazem | Um labirinto de uma tela só: desenhar um herói e uma chegada, mover o herói com as setas, parar nas paredes, ganhar na chegada, exportar num único arquivo `.html` |
| É preciso | PyGameMaker no modo Junior, o projeto inicial, um navegador. Para jogar este jogo **não** é preciso internet |
| Ficha do aluno | Labirinto Junior: ficha do aluno (uma por aluno) |

A lição inteira usa só blocos que existem na barra de blocos do Junior. O jogo pronto foi
executado no motor de jogo de verdade, exportado e jogado num navegador para conferir.

## Antes da aula (15 minutos, uma vez)

1. **Ative o modo Junior** em cada computador: Ferramentas > Preferências > Geral > Edição
   do IDE > Junior, e depois reinicie o IDE.
2. **Copie o projeto inicial** (`Junior-Maze-Starter.zip`, da página do wiki ou de
   `wiki/downloads/`) e descompacte-o para que cada aluno tenha uma pasta chamada
   **My Maze**.
3. **Faça a lição você mesmo uma vez.** A versão pronta, para comparar, está em
   `Junior-Maze-Finished.zip`.
4. **Decida como o jogo vai chegar a um celular** (veja "Jogar no celular" abaixo). Faça
   isso antes da aula, não depois.
5. Imprima a ficha do aluno, ou mostre-a numa segunda tela.

> INFO: Se num computador alguém já escolheu outro tema ou outra fonte nas Preferências, a
> fonte maior do Junior não se aplica. Redefina-os lá.

## O que tem no projeto inicial

Uma imagem de parede marrom (`spr_wall`), um objeto parede **Sólido** (`obj_wall`) e uma
sala vazia de 640 por 416 pixels (`room0`) com a borda já construída. Os alunos desenham o
próprio herói e a própria chegada e fazem o resto. A sala tem uma grade de 32 pixels e o
encaixe na grade está ligado.

**Tamanho da janela.** A janela do jogo tem exatamente o tamanho da sala, que aqui é pequena
de propósito (640 por 416 pixels, 20 por 13 casas) para que o labirinto inteiro seja
construído e conferido numa aula. Se um aluno quiser uma área de jogo maior, não estique a
sala (as paredes da borda ficariam abertas do novo lado); indique a próxima lição,
"Labirinto do tesouro", cuja sala inicial tem 960 por 640 pixels.

## Plano da aula (90 minutos)

| Tempo | Parte | O que acontece | Se você estiver atrasado |
|---|---|---|---|
| 0-10 | Aquecimento | Mostre o jogo pronto (jogue, de preferência num celular). Pergunte: do que ele precisa? Um herói, paredes, uma chegada | Pule a conversa |
| 10-15 | 1. Abrir | Abrir o projeto inicial, apertar F5 | |
| 15-30 | 2. Sprites | Criar sprite duas vezes (herói, chegada) | Dê a eles os desenhos do projeto pronto |
| 30-50 | 3. Herói | Criar objeto, seis linhas de Blockly | Mostre a primeira linha no quadro e eles copiam |
| 50-60 | 4. Chegada | Um objeto, dois blocos | |
| 60-80 | 5. Labirinto | Pintar paredes, colocar herói e chegada, testar | Dê um labirinto pronto: abra a sala do projeto pronto |
| 80-88 | 6. Exportar | Exportar como HTML5, abrir no navegador | Faça a exportação como demonstração para a turma |
| 88-90 | Fechamento | Trocar e jogar; as perguntas "Pense nisso" | |

As partes 2 a 4 são iguais para todos. Na parte 5 os alunos usam a criatividade, então
proteja esse tempo.

## Passo a passo e problemas comuns

**Parte 2, desenhar.** Criar sprite abre uma imagem vazia de 32 por 32 pixels no editor de
sprites. Lembre os alunos de clicar em Salvar no editor. Um nome de sprite que já existe
mostra a mensagem "Nome já em uso" em vez de sobrescrever.

**Parte 3, o herói.** Seis eventos: quatro setas seguradas, Nenhuma tecla e uma colisão com
`obj_wall`. As linhas podem ser copiadas: os alunos usam botão direito > Duplicar e mudam a
tecla e o número.

- Sem **nenhuma tecla** o herói nunca para.
- Sem a linha de **colisão** o herói atravessa as paredes: a parede ser Sólida não o detém
  sozinha (conferido: ele saiu da sala). É a linha de colisão com **parar o movimento** que
  faz da parede uma parede.
- Uma velocidade de 4 move o herói 4 pixels a cada passo, 60 passos por segundo.

**Parte 4, a chegada.** O objeto chegada guarda a lógica da vitória: *ao colidir com
obj_hero: Mostrar mensagem, depois Reiniciar a sala*. A mensagem pode dizer qualquer coisa,
e a pontuação não causa problema.

**Parte 5, o labirinto.**

- **Duas casas de largura.** É a regra mais importante. O herói para onde a tecla é solta,
  não na grade. Num corredor de uma casa ele pode ficar alguns pixels fora do lugar e
  travar. Todos os corredores do labirinto de referência têm duas casas de largura, e um
  teste o joga com o herói até 24 pixels fora da grade e sempre chega.
- Segurar o mouse e arrastar pinta uma fileira de paredes. Um clique coloca uma.
- Confira que o labirinto pode ser terminado antes da troca.
- Coloque o herói e a chegada dentro da borda, em casas vazias.

## Exportar

Arquivo > Exportar como HTML5 abre uma janela comum de salvar, com o nome do projeto já
preenchido, e depois oferece abrir o jogo no navegador. O resultado é **um arquivo só**
(`.html`). Este jogo não tem código Python, então não precisa de internet para jogar. Acima
do jogo a janela mostra **Score** e **Lives**; este labirinto não os usa, e os alunos podem
perguntar. Dá para ignorá-los.

## Jogar no celular

O que se sabe:

- A página exportada detecta uma tela sensível ao toque e então mostra quatro botões de seta
  embaixo do jogo. Segurar um botão move o herói. Isso foi conferido num navegador do
  tamanho de um celular num computador, **não num celular de verdade**.
- A página do jogo é feita para telas estreitas e encolhe para caber.

O que prever:

- **Levar o arquivo para o celular.** Os celulares muitas vezes não conseguem abrir um
  arquivo `.html` da própria memória (principalmente os iPhones). O jeito confiável é colocar
  o arquivo num **endereço web** (o espaço web da escola ou uma hospedagem gratuita) e abrir
  esse endereço no celular. Isso não foi testado aqui.
- **Velocidade numa tela rápida.** O jogo exportado dá 60 passos por segundo seja qual for a
  frequência da tela, então o herói se move na mesma velocidade num celular de 60, 90 ou
  120 Hz. (Exportações antigas davam um passo a cada atualização da tela e numa tela rápida
  ficavam até duas vezes mais rápidas: exporte de novo um arquivo antigo.) Conferido com uma
  tela simulada de 30 a 144 Hz, não num celular de verdade.

## Diferenciação

- **Precisa de apoio:** começar da sala do projeto pronto e mudar só as paredes, ou copiar
  um labirinto impresso.
- **Para ir além:** adicionar moedas que dão pontos (o tutorial 2, "Seu Primeiro Jogo",
  ensina os blocos de pontuação), ou uma segunda chegada. As duas coisas usam blocos que
  estão na barra do Junior.

## Avaliação

Peça a cada aluno que mostre: um sprite desenhado por ele, um herói que se mexe e para nas
paredes, um labirinto que pode ser terminado e o arquivo `.html` exportado funcionando num
navegador. As três perguntas "Pense nisso" servem como bilhete de saída.

## Solução de problemas

| Sintoma | Causa e solução |
|---|---|
| O herói não se mexe | O herói não foi colocado na sala, ou faltam as linhas das setas |
| O herói atravessa as paredes | Falta no herói a linha de colisão (**Ao colidir com** obj_wall, **parar o movimento**) |
| O herói fica preso num corredor | O corredor tem uma casa de largura. Alargar |
| Nada acontece na chegada | A chegada precisa do evento de colisão com `obj_hero` |
| "Você ganhou!" se repete | Deveria aparecer uma vez, depois a sala reinicia. Conferir que **Reiniciar a sala** está sob o mesmo evento |
| Janela do jogo cinza | Computador lento ou com pouca memória. Esperar e tentar de novo |
| Algo apagado | Ferramentas > Restaurar recursos excluídos |
