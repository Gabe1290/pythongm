# PyGameMaker Junior: crie seu próprio jogo

*[Início](Home_pt) | [Recursos para professores](Teacher-Resources) (em inglês)*

---

Deixe esta folha ao lado do seu computador. Faça cada parte e depois marque a caixa.
Travou? Pergunte primeiro ao seu colega, depois ao seu professor ou à sua professora.

## Parte 1: comece um projeto

Quando o programa abre, você vê isto:

![A janela do PyGameMaker ao abrir, com o botão Novo Projeto](images/junior/en/ide_welcome.png)

- [ ] Clique em **Novo Projeto**.
- [ ] Dê um nome ao seu projeto, por exemplo `MeuJogo`.
- [ ] Clique em **OK**.

## Parte 2: suas ferramentas

Olhe para o alto da janela:

![A barra de ferramentas](images/junior/en/toolbar.png)

- **Novo**: começar um jogo
- **Abrir**: abrir um jogo que você salvou
- **Salvar**: salvar seu jogo. Faça isso muitas vezes!
- **Triângulo verde**: jogar o seu jogo (ou aperte **F5**)
- **Visto verde**: compartilhar seu jogo

À esquerda ficam os seus **recursos**: sprites, objetos e salas.

- Um **sprite** é uma imagem.
- Um **objeto** faz coisas no seu jogo.
- Uma **sala** é uma fase (uma tela do seu jogo).

## Parte 3: desenhe um sprite

- [ ] Clique em **Recursos > Criar sprite...**.
- [ ] Dê um nome a ele, por exemplo `spr_hero`.
- [ ] Escolha uma cor e desenhe com o lápis.
- [ ] Clique em **Salvar**.

![O editor de sprites, com um desenho redondo laranja](images/junior/en/sprite_editor.png)

> TIP: Comece os nomes dos seus sprites com `spr_`.

## Parte 4: faça um objeto se mover em 4 direções

- [ ] Clique em **Recursos > Criar Objeto...** e chame-o de `obj_hero`.
- [ ] Em **Sprite**, escolha o seu sprite.
- [ ] Adicione 4 blocos **Teclado** (Seta para a esquerda, Seta para a direita,
      Seta para cima, Seta para baixo). Em cada um coloque **definir velocidade horizontal
      para** ou **definir velocidade vertical para**: esquerda -4, direita 4, cima -4,
      baixo 4.
- [ ] Adicione **Teclado: nenhuma tecla** e depois **parar o movimento**, para que o seu
      herói pare quando você não aperta nada.

![Os blocos do objeto: um para cada tecla de seta](images/junior/en/objet_blockly.png)

> TIP: Clique com o botão direito num bloco para duplicá-lo ou apagá-lo. Duplique o bloco
> **Seta para a esquerda** três vezes e depois mude só a tecla e o número em cada cópia!

## Parte 5: construa uma sala e jogue

- [ ] Clique em **Recursos > Criar Sala...** e chame-a de **room0**.
- [ ] Dê um clique duplo em **room0** na lista **Salas**, à esquerda.
- [ ] Clique no seu objeto na lista e depois clique na sala para colocá-lo.

![A sala com o herói colocado](images/junior/en/salle_editeur.png)

- [ ] Aperte o **triângulo verde** (ou **F5**) para jogar.

> TIP: Se quiser, você pode mudar o nome de **room0** (botão direito > Renomear).

> DONE: Você vê o seu sprite no jogo e consegue movê-lo.

## Parte 6: compartilhe seu jogo

- [ ] Clique em **Arquivo > Exportar como HTML5...**.
- [ ] Escolha uma pasta.
- [ ] Clique em **Sim** para abri-lo no navegador.

Você recebe um arquivo que termina em `.html`. Mande para um amigo ou uma amiga: dá para jogar!

## Parte 7: BÔNUS: pegue as frutas!

Seu jogo já funciona. Se você ainda tiver tempo, adicione pontos!

- [ ] Crie um sprite `spr_fruit` (um pequeno círculo vermelho ou amarelo).
- [ ] Crie um objeto `obj_fruit` com esse sprite.
- [ ] Abra **obj_hero** e adicione o evento **Ao colidir com obj_fruit**.
- [ ] Coloque 2 blocos dentro: **Somar à pontuação 10** e **Destruir a outra instância**.
- [ ] Adicione o evento **Ao desenhar**, com o bloco **mostrar pontuação em x: 10
      y: 10**.

![Os blocos bônus: colisão com a fruta (pontuação e destruir) e desenhar a pontuação](images/junior/en/objet_blockly_bonus.png)

- [ ] Volte para **room0** e coloque 2 ou 3 `obj_fruit` na sala.

![A sala com o herói e três frutas colocadas](images/junior/en/salle_fruits.png)

- [ ] Aperte **F5**: pegue as frutas para ganhar pontos!

> DONE: Sua pontuação sobe e a fruta some quando você toca nela.

## Travou?

| O que acontece | Tente isto |
|---|---|
| Meu objeto não se mexe | Tem um bloco embaixo de **Teclado**? O objeto está na sala? |
| Meu herói nunca para | Adicione **Teclado: nenhuma tecla** + **parar o movimento** |
| Não vejo meu sprite | Você escolheu o sprite na caixa **Sprite**? |
| Apaguei algo sem querer | **Ferramentas > Restaurar recursos excluídos...** |
| O jogo mostra uma janela cinza | Espere um pouco e tente de novo |
| Minha pontuação não sobe | O evento de colisão está em **obj_hero**, com o objeto certo escolhido? |

## Palavras para saber

- **Sprite**: uma imagem
- **Objeto**: uma coisa que faz ações
- **Sala**: uma fase (uma tela do seu jogo)
- **Bloco**: um pedaço do seu programa
- **Colisão**: quando dois objetos se tocam
- **Pontuação**: os seus pontos

## Desafios

- **Tente isto:** mude a cor da sua fruta, ou quantos pontos ela vale.
- **Vá mais longe:** adicione um segundo tipo de fruta que vale mais pontos.

## Pense nisso

1. Para que serve o bloco **Teclado**?
2. Qual é a diferença entre um sprite e um objeto?
