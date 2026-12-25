# Meu primeiro labirinto: um jogo para jogar no celular

*[Início](Home_pt) | [Recursos para professores](Teacher-Resources) (em inglês)*

---

## Como usar esta ficha

Você tem uns 90 minutos. Faça cada parte na sua tela e depois marque a caixa.
Travou? Pergunte primeiro ao seu colega, depois ao seu professor ou à sua professora. No
final você terá um jogo que dá para jogar num navegador, e até num celular!

## Parte 1: abra o seu labirinto (5 min)

- [ ] Clique em **Arquivo > Abrir Projeto...** e abra a pasta **My Maze**.
- [ ] Olhe a lista à esquerda. Você tem um **spr_wall** (imagem), um **obj_wall** (a
      parede) e uma sala chamada **room0**.
- [ ] Aperte o triângulo verde (ou **F5**) para testar. Você vê uma caixa vazia. Feche a
      janela do jogo.

> TIP: Aperte **Salvar** muitas vezes. O botão do disquete salva o seu jogo.

## Parte 2: desenhe o seu herói e a sua chegada (15 min)

- [ ] Clique em **Recursos > Criar sprite...**. Chame-o de `spr_hero` e depois OK.
- [ ] Desenhe o seu herói! Preencha o quadrado. Clique em **Salvar**.
- [ ] Faça de novo para a chegada. Chame-a de `spr_goal`. Ela deve ser diferente do herói e
      das paredes.

> TIP: Os nomes usam só letras, algarismos e `_`. Sem espaços!

## Parte 3: faça o herói se mexer (20 min)

- [ ] Clique em **Recursos > Criar Objeto...**. Chame-o de `obj_hero`.
- [ ] Em **Sprite**, escolha `spr_hero`.
- [ ] Na área **Blockly**, monte estes blocos. Arraste-os da esquerda.

| Quando isto acontece | Faça isto |
|---|---|
| **Teclado:** Seta para a esquerda (segurada) | **definir velocidade horizontal para** -4 |
| **Teclado:** Seta para a direita (segurada) | **definir velocidade horizontal para** 4 |
| **Teclado:** Seta para cima (segurada) | **definir velocidade vertical para** -4 |
| **Teclado:** Seta para baixo (segurada) | **definir velocidade vertical para** 4 |
| **Teclado: nenhuma tecla** | **parar o movimento** |
| **Ao colidir com** obj_wall | **parar o movimento** |

- [ ] Clique em **Salvar**.

> TIP: Clique com o botão direito num bloco e escolha **Duplicar**. É mais rápido do que
> arrastar um novo toda vez.

> INFO: Um sinal de menos faz o herói ir para a esquerda ou para cima. Um número sem menos
> leva para a direita ou para baixo.

## Parte 4: crie a chegada (10 min)

- [ ] Crie um objeto chamado `obj_goal`. Dê a ele `spr_goal`.
- [ ] Monte estes blocos:

| Quando isto acontece | Faça isto |
|---|---|
| **Ao colidir com** obj_hero | **Mostrar mensagem** "Você ganhou!" |
| (o mesmo evento) | **Reiniciar a sala** |

Coloque os dois blocos um embaixo do outro, sob o mesmo evento.

## Parte 5: construa o seu labirinto (20 min)

- [ ] Abra **room0** (clique duplo na lista).
- [ ] Clique em **obj_wall**. Segure o botão do mouse e **arraste** para pintar uma parede.
- [ ] Clique em **obj_hero** e clique uma vez no canto de cima à esquerda da sala.
- [ ] Clique em **obj_goal** e clique uma vez longe do seu herói.
- [ ] Aperte **F5** e jogue! Você consegue chegar?

> INFO: Faça **cada corredor com duas casas de largura**. O seu herói tem uma casa de
> largura e nem sempre para no meio de um corredor. Num corredor de uma casa só, o herói
> pode ficar preso.

> DONE: Você vê o seu herói, a sua chegada e as suas paredes. O herói para numa parede.
> Quando você toca a chegada, aparece "Você ganhou!".

## Parte 6: compartilhe o seu jogo (10 min)

- [ ] Clique em **Arquivo > Exportar como HTML5...**.
- [ ] Escolha uma pasta. Clique em **Sim** para abrir o jogo no navegador.
- [ ] Olhe na pasta: você tem **um arquivo só**, que termina em `.html`. É o seu jogo!
- [ ] Jogue. Depois mostre para um amigo ou uma amiga.

> TIP: Num celular ou tablet aparecem botões de seta na tela. Segure um botão para se
> mexer.

## Travou?

| O que acontece | Tente isto |
|---|---|
| O herói não se mexe | O herói está na sala? Tem um bloco embaixo de **Teclado**? |
| O herói nunca para | Adicione **Teclado: nenhuma tecla** com **parar o movimento** |
| O herói atravessa as paredes | Adicione **Ao colidir com** obj_wall com **parar o movimento** |
| O herói fica preso num corredor | Faça o corredor com duas casas de largura |
| Não acontece nada na chegada | A chegada precisa de **Ao colidir com** obj_hero |
| Apaguei algo sem querer | **Ferramentas > Restaurar recursos excluídos...** |

## Palavras para saber

- **Sprite**: uma imagem
- **Objeto**: algo no seu jogo que pode fazer coisas
- **Sala**: uma fase
- **Evento**: "quando algo acontece"
- **Colisão**: quando duas coisas se tocam
- **Exportar**: fazer uma cópia do seu jogo que funciona sozinha

## Desafios

- **Tente isto (5 min):** troque a mensagem por algo engraçado.
- **Vá mais longe:** crie uma segunda chegada, ou desenhe um sprite de parede mais bonito.
- **Invente:** troque de computador com um amigo ou uma amiga e tente terminar o labirinto
  dele ou dela.

## Pense nisso

1. Por que o herói tem que parar quando toca uma parede?
2. O que a chegada faz quando o herói a toca?
3. Por que fazemos os corredores com duas casas de largura?
