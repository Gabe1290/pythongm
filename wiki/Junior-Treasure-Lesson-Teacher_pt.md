# Labirinto do tesouro (edição Junior): guia do professor

*[Início](Home_pt) | [Recursos para professores](Teacher-Resources) (em inglês)*

**Baixar:** [Projeto inicial](downloads/Junior-Treasure-Starter.zip) · [Projeto pronto](downloads/Junior-Treasure-Finished.zip)

---

## Visão geral

| | |
|---|---|
| Idade | De 8 a 9 anos, com a edição **Junior** do PyGameMaker |
| Duração | 90 minutos. Esta é a segunda lição do labirinto: se puder, faça antes "Meu primeiro labirinto" |
| Os alunos fazem | Um labirinto do tesouro: desenhar o herói, criar os objetos, construir um labirinto com portas, gemas, uma chave, um coração e bombas, programá-lo, exportá-lo num único arquivo `.html` |
| É preciso | PyGameMaker no modo Junior, o projeto inicial, um navegador. Para jogar este jogo **não** é preciso internet |
| Ficha do aluno | Labirinto do tesouro Junior: ficha do aluno (uma por aluno) |

A lição inteira usa só blocos que existem na barra de blocos do Junior. O jogo pronto foi
executado no motor de jogo de verdade, exportado e jogado num navegador para conferir cada
mecânica.

> INFO: Esta lição é ambiciosa para alunos de 8 a 9 anos em 90 minutos. Se a turma for
> devagar, pare depois da 5b (gemas) e termine o resto na próxima vez. As prioridades estão
> no plano da aula.

## Antes da aula (15 minutos, uma vez)

1. **Ative o modo Junior** em cada computador: Ferramentas > Preferências > Geral > Edição
   do IDE > Junior, e depois reinicie o IDE.
2. **Copie o projeto inicial** (`Junior-Treasure-Starter.zip`, da página do wiki ou de
   `wiki/downloads/`) e descompacte-o para que cada aluno tenha uma pasta chamada
   **Treasure Maze**.
3. **Faça a lição você mesmo uma vez.** A versão pronta, para comparar, está em
   `Junior-Treasure-Finished.zip`.
4. **Use um PyGameMaker atualizado para exportar.** As versões antigas da exportação HTML5
   não aceitavam "Destruir todas as instâncias de", então no navegador a chave sumia sem
   abrir as portas. Isso foi corrigido junto com esta lição.
5. **Decida como o jogo vai chegar a um celular** (veja "Jogar no celular").
6. Imprima a ficha do aluno, ou mostre-a numa segunda tela.

## O que tem no projeto inicial

- **Sete imagens prontas**: `spr_wall`, `spr_door`, `spr_gem`, `spr_key`, `spr_heart`,
  `spr_bomb`, `spr_goal`.
- **`obj_wall`**, com `spr_wall`, **ainda não Sólido**. Ele precisa existir porque a borda
  da sala é feita com ele. Os alunos marcam Sólido na parte 3.
- **`room0`**: 960 por 640 pixels (30 por 20 casas), numa grade de 32 pixels, com a borda
  construída e nada dentro.

Os alunos só desenham o herói. Todo o resto eles mesmos criam, constroem e programam.

## Tamanho da janela (se um aluno quiser uma área de jogo maior)

A janela do jogo tem exatamente o tamanho da sala. "Meu primeiro labirinto" usa uma sala
pequena (640 por 416 pixels, 20 por 13 casas); esta lição usa uma maior (960 por 640
pixels, 30 por 20 casas), que deixa espaço para um labirinto mais longo, corredores mais
largos e mais objetos. Os alunos nunca definem sozinhos o tamanho da janela, e a ficha do
aluno não fala disso.

Se um aluno pedir uma janela maior:

- **A resposta mais simples:** a sala maior já é a deste projeto inicial. Um aluno que
  terminou "Meu primeiro labirinto" e achou apertado pode simplesmente fazer esta lição em
  seguida.
- **Não estique simplesmente uma sala existente.** As paredes da borda são colocadas casa
  por casa, então uma sala maior teria um lado aberto para reconstruir antes, e o herói
  sairia do labirinto por ali.
- **Todo corredor precisa continuar com duas casas de largura**, seja qual for o tamanho da
  sala.
- **No celular** a página exportada encolhe até a largura da tela, então uma sala maior
  significa uma imagem menor. A página foi conferida num navegador do tamanho de um celular
  num computador, não num celular de verdade, então teste antes de prometer uma sala mais
  larga; muito mais larga deixa o herói e os objetos pequenos de ver e de controlar.

## Plano da aula (90 minutos)

| Tempo | Parte | O que acontece | Se você estiver atrasado |
|---|---|---|---|
| 0-5 | Aquecimento | Jogar o jogo pronto. Perguntar: de que peças ele precisa? | Pule a conversa |
| 5-10 | 1. Abrir | Abrir o projeto inicial, olhar os recursos, F5 | |
| 10-20 | 2. Herói | Criar sprite, desenhar o herói | Dê um herói pronto do projeto pronto |
| 20-32 | 3. Objetos | Marcar Sólido na parede, criar 7 objetos | Trabalho em duplas: um lê a tabela, o outro clica |
| 32-47 | 4. Labirinto | Pintar paredes, colocar porta, chave, gemas, bombas, coração, chegada, herói | Dê a sala pronta |
| 47-55 | 5a. Herói | Sete linhas de blocos | **Prioridade 1** |
| 55-59 | 5b. Gemas | Pontos, depois sumir | **Prioridade 1** |
| 59-63 | 5c. Chave | Destruir todas as portas | Prioridade 2 |
| 63-66 | 5d. Coração | Uma vida a mais | Prioridade 3: a primeira a pular |
| 66-72 | 5e. Bombas | Perder uma vida, voltar para a largada | Prioridade 2 |
| 72-78 | 5f. Chegada | A pergunta "não sobrou nenhuma gema" | **Prioridade 1** |
| 78-80 | 5g. Fim de jogo | Outro evento: Sem vidas | Prioridade 3: a primeira a pular |
| 80-87 | 6. Exportar | Exportar como HTML5, abrir no navegador | Faça como demonstração para a turma |
| 87-90 | Fechamento | Trocar e jogar; as perguntas "Pense nisso" | |

Se o tempo for curto, vá da 5b direto para a 5f: o herói, as gemas e a chegada já formam um
jogo completo. Depois adicione a chave, as bombas, o coração e o fim de jogo nessa ordem.

## Passo a passo e problemas comuns

**Parte 2, o herói.** Criar sprite abre uma imagem vazia de 32 por 32 pixels. A área de
colisão segue os pixels desenhados (não transparentes), então um herói que preenche o
quadrado é o maior, e um herói com bordas vazias passa mais facilmente pelos corredores. Os
dois funcionam em corredores de duas casas.

**Parte 3, os objetos.** Oito objetos ao todo. Só a parede e a porta são Sólidas.

> INFO: Neste jogo são as **linhas de colisão** que param o herói, não a opção Sólido: uma
> parede Sólida sozinha não o detém (conferido: o herói a atravessa). Mesmo assim pedimos
> Sólido porque é a opção correta para paredes e portas, e alguns outros blocos, como
> Quicar, dependem dela.

**Parte 4, o labirinto.**

- **Duas casas de largura.** O herói para onde a tecla é solta, não na grade. Num corredor
  de uma casa ele pode ficar alguns pixels fora do lugar e travar. O labirinto de referência
  tem corredores de duas ou três casas de largura; um teste o joga com o herói até 16 pixels
  fora da grade.
- **Uma porta** é uma coluna de objetos porta atravessando um corredor, da largura do
  corredor. Os alunos muitas vezes colocam só um e deixam um vão: o herói dá a volta.
- **A chave tem que vir primeiro.** Ela precisa ser alcançável sem passar por uma porta.
  Confira cada labirinto antes da troca.
- **As bombas** ficam na beira de um corredor, nunca atravessando. O labirinto de
  referência coloca cada bomba na fileira da beira de um corredor de três casas.

**Parte 5, a programação.**

- 5a, o herói: como em "Meu primeiro labirinto". Sem as duas linhas de **colisão** o herói
  atravessa paredes e portas.
- 5b, as gemas: a gema faz o trabalho: *ao colidir com obj_hero: Somar à pontuação 10,
  Destruir esta instância*.
- 5c, a chave: **Destruir todas as instâncias de** obj_door tira todas as portas da sala.
  Depois **Destruir esta instância** tira a chave.
- 5e, as bombas: quem tem o evento é o **herói**, então **Destruir a outra instância** quer
  dizer a bomba. Os quatro blocos rodam em ordem: perder uma vida, a bomba some, parar,
  voltar para casa. Sem **parar o movimento** o herói continua se mexendo se uma tecla
  estiver segurada.
- 5f, a chegada: o bloco **Se** pergunta quantas gemas existem (*número de objetos
  obj_gem == 0*). Os blocos colocados no espaço **então** rodam quando a resposta é sim, e
  os do espaço **senão** quando é não. É a única ideia nova da lição: vá com calma. A caixa
  do objeto do bloco começa vazia; os alunos escolhem `obj_gem` na lista dela.
- 5g, fim de jogo: o bloco **Outro evento** tem uma lista; escolha **Sem vidas**.
  **Reiniciar jogo** recomeça tudo: pontuação 0, 3 vidas, e voltam todas as gemas, portas,
  a chave, o coração e as bombas (conferido no motor de jogo e num navegador).

## Exportar

Arquivo > Exportar como HTML5 abre uma janela comum de salvar, com o nome do projeto já
preenchido, e depois oferece abrir o jogo no navegador. O resultado é **um arquivo só**
(`.html`). Este jogo não tem código Python, então não precisa de internet para jogar. A
barra acima do jogo mostra **Score** e **Lives**, que este jogo usa de verdade.

## Jogar no celular

O que se sabe:

- A página exportada detecta uma tela sensível ao toque e então mostra quatro botões de seta
  embaixo do jogo. Segurar um botão move o herói. Isso foi conferido num navegador do
  tamanho de um celular num computador, **não num celular de verdade**.
- A página do jogo é feita para telas estreitas e encolhe para caber.
- Cada mecânica deste jogo (gemas, chave e portas, coração, bombas, chegada, fim de jogo)
  foi conferida num navegador sem janela, levando o herói até cada objeto.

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

- **Precisa de apoio:** começar da sala pronta e mudar só as paredes, ou copiar um
  labirinto impresso. Fazer só as prioridades 1 e 2.
- **Para ir além:** uma segunda chave e uma segunda série de portas, uma gema escondida
  atrás de uma porta, ou mais pontos para algumas gemas. Tudo usa blocos da barra do Junior.

## Avaliação

Peça a cada aluno que mostre: o herói que desenhou, um labirinto que pode ser terminado,
pelo menos três mecânicas funcionando (por exemplo as gemas, uma porta com chave e uma
bomba) e o arquivo `.html` exportado funcionando num navegador. As três perguntas "Pense
nisso" servem como bilhete de saída.

## Solução de problemas

| Sintoma | Causa e solução |
|---|---|
| O herói atravessa paredes ou portas | Falta uma linha de colisão no herói (**Ao colidir com** obj_wall ou obj_door, **parar o movimento**) |
| O herói fica preso num corredor | O corredor tem uma casa de largura. Alargar |
| A chave não faz nada | Falta **Destruir todas as instâncias de** obj_door ou ele aponta para o objeto errado |
| A porta nunca abre | A chave está atrás da porta. Mudá-la de lugar |
| A chegada sempre diz "Pegue todas as gemas primeiro!" | Uma gema está num lugar inalcançável, ou o número no bloco **Se** não é 0 |
| A chegada dá a vitória na hora | Falta o bloco **Se**, ou o objeto dele não é obj_gem (começa vazio) |
| A bomba não faz nada | O evento fica no herói: **Ao colidir com** obj_bomb |
| O herói não consegue desviar de uma bomba | A bomba bloqueia o corredor inteiro. Mudá-la para a beira |
| No navegador as portas continuam depois da chave | Uma versão antiga da exportação. Atualizar o PyGameMaker e exportar de novo |
| Janela do jogo cinza | Computador lento ou com pouca memória. Esperar e tentar de novo |
| Algo apagado | Ferramentas > Restaurar recursos excluídos |
