# Labirinto do tesouro: gemas, chaves, portas e bombas

*[Início](Home_pt) | [Recursos para professores](Teacher-Resources) (em inglês)*

---

## Como usar esta ficha

Você tem uns 90 minutos. Faça cada parte na sua tela e depois marque a caixa.
Travou? Pergunte primeiro ao seu colega, depois ao seu professor ou à sua professora. No
final você terá um jogo do tesouro de verdade, e vai transformá-lo em **um arquivo só** que
funciona num navegador, e até num celular!

## Parte 1: abra o seu jogo (5 min)

- [ ] Clique em **Arquivo > Abrir Projeto...** e abra a pasta **Treasure Maze**.
- [ ] Olhe a lista à esquerda. Você já tem sete imagens (sprites): **spr_wall**,
      **spr_door**, **spr_gem**, **spr_key**, **spr_heart**, **spr_bomb** e
      **spr_goal**. Também tem um **obj_wall** e uma sala chamada **room0** com paredes
      em volta.
- [ ] Aperte o triângulo verde (ou **F5**) para testar. Você vê uma sala vazia. Feche a
      janela do jogo.

> TIP: Aperte **Salvar** muitas vezes. O botão do disquete salva o seu jogo.

## Parte 2: desenhe o seu herói (10 min)

Todas as outras imagens estão prontas. O herói é seu!

- [ ] Clique em **Recursos > Criar sprite...**. Chame-o de `spr_hero` e depois OK.
- [ ] Desenhe o seu herói. Preencha o quadrado. Clique em **Salvar**.

> TIP: Os nomes usam só letras, algarismos e `_`. Sem espaços!

## Parte 3: crie os objetos (12 min)

Uma imagem sozinha não faz nada. Um **objeto** é algo no seu jogo que pode fazer coisas.
Crie um objeto para cada imagem.

- [ ] Abra **obj_wall** (clique duplo). Marque **Sólido**.
- [ ] Clique em **Recursos > Criar Objeto...** para cada linha desta tabela. Escolha o
      sprite. Marque **Sólido** só onde a tabela diz Sim.

| Nome do objeto | Sprite | Sólido? |
|---|---|---|
| obj_wall (já está lá) | spr_wall | **Sim** |
| obj_door | spr_door | **Sim** |
| obj_gem | spr_gem | Não |
| obj_key | spr_key | Não |
| obj_heart | spr_heart | Não |
| obj_bomb | spr_bomb | Não |
| obj_goal | spr_goal | Não |
| obj_hero | spr_hero | Não |

> INFO: Um objeto **sólido** é um objeto parecido com uma parede. As paredes e as portas
> são sólidas. As coisas que você pode pegar, não.

> DONE: Você vê oito objetos na lista.

## Parte 4: construa o seu labirinto (15 min)

- [ ] Abra **room0** (clique duplo na lista).
- [ ] Clique em **obj_wall**, segure o botão do mouse e **arraste** para pintar paredes
      dentro da borda.
- [ ] Coloque os outros objetos com um clique cada:

| Coloque | Quantos |
|---|---|
| **obj_hero** | 1, na largada |
| **obj_goal** | 1, longe do herói |
| **obj_gem** | pelo menos 3 |
| **obj_key** | 1, **antes** da porta |
| **obj_door** | atravessando um corredor, da largura do corredor |
| **obj_heart** | 1, um pouco escondido |
| **obj_bomb** | 2 ou 3, na beira de um corredor |

> INFO: Faça **cada corredor com duas casas de largura** ou mais. O seu herói nem sempre
> para no meio de um corredor. Num corredor de uma casa só, ele pode ficar preso.

> TIP: Coloque uma bomba na lateral de um corredor largo, nunca atravessando o corredor
> inteiro. O herói precisa conseguir dar a volta nela.

> TIP: A chave precisa estar num lugar que o herói alcança **sem** passar por uma porta!

- [ ] Aperte **F5**. Você vê o seu labirinto. Ainda nada se mexe. Isso vem agora!

## Parte 5: faça funcionar (33 min)

Abra cada objeto e monte os blocos dele na área **Blockly**. Arraste os blocos da
esquerda. Clique em **Salvar** depois de cada objeto.

### 5a. O herói se mexe (8 min)

Abra **obj_hero**.

| Quando isto acontece | Faça isto |
|---|---|
| **Teclado:** Seta para a esquerda (segurada) | **definir velocidade horizontal para** -4 |
| **Teclado:** Seta para a direita (segurada) | **definir velocidade horizontal para** 4 |
| **Teclado:** Seta para cima (segurada) | **definir velocidade vertical para** -4 |
| **Teclado:** Seta para baixo (segurada) | **definir velocidade vertical para** 4 |
| **Teclado: nenhuma tecla** | **parar o movimento** |
| **Ao colidir com** obj_wall | **parar o movimento** |
| **Ao colidir com** obj_door | **parar o movimento** |

> TIP: Clique com o botão direito num bloco e escolha **Duplicar**. É mais rápido do que
> arrastar um novo toda vez.

> DONE: Aperte **F5**. O herói anda e para nas paredes e nas portas.

### 5b. As gemas (4 min)

Abra **obj_gem**. Coloque os dois blocos sob o mesmo evento.

| Quando isto acontece | Faça isto |
|---|---|
| **Ao colidir com** obj_hero | **Somar à pontuação** 10 |
| (o mesmo evento) | **Destruir esta instância** |

### 5c. A chave abre as portas (4 min)

Abra **obj_key**.

| Quando isto acontece | Faça isto |
|---|---|
| **Ao colidir com** obj_hero | **Destruir todas as instâncias de** obj_door |
| (o mesmo evento) | **Destruir esta instância** |

### 5d. O coração (3 min)

Abra **obj_heart**.

| Quando isto acontece | Faça isto |
|---|---|
| **Ao colidir com** obj_hero | **Somar às vidas** 1 |
| (o mesmo evento) | **Destruir esta instância** |

### 5e. As bombas (6 min)

É o herói que decide o que acontece. Abra de novo **obj_hero** e adicione este evento:

| Quando isto acontece | Faça isto |
|---|---|
| **Ao colidir com** obj_bomb | **Somar às vidas** -1 |
| (o mesmo evento) | **Destruir a outra instância** |
| (o mesmo evento) | **parar o movimento** |
| (o mesmo evento) | **Saltar para a posição inicial** |

> INFO: "A outra instância" quer dizer a outra coisa que foi tocada: a bomba. A bomba
> explode e some. O herói volta para a largada.

### 5f. A chegada (6 min)

Abra **obj_goal**. Este faz uma pergunta: ainda sobraram gemas? Use o bloco **Se**. Ele tem
dois espaços: **então** (quando a resposta é sim) e **senão** (quando a resposta é não).

| Onde | Blocos |
|---|---|
| O evento | **Ao colidir com** obj_hero |
| Sob o evento | **Se** número de objetos: escolha `obj_gem` na lista, mantenha `==` e coloque o número **0** |
| Dentro de **então** | **Mostrar mensagem** "Você ganhou!", e embaixo **Reiniciar jogo** |
| Dentro de **senão** | **Mostrar mensagem** "Pegue todas as gemas primeiro!" |

> INFO: a caixa do objeto do bloco **Se** começa vazia — clique nela e escolha `obj_gem`
> na lista. Se não sobrou nenhuma gema (0), acontecem os blocos de **então**; se não,
> acontecem os blocos de **senão**.

### 5g. Fim de jogo (2 min)

Abra de novo **obj_hero**.

| Quando isto acontece | Faça isto |
|---|---|
| **Outro evento:** Sem vidas | **Mostrar mensagem** "Fim de jogo!" |
| (o mesmo evento) | **Reiniciar jogo** |

> DONE: Aperte **F5** e jogue! Pegue todas as gemas, pegue a chave, abra a porta, desvie
> das bombas e chegue ao final.

## Parte 6: compartilhe o seu jogo (7 min)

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
| O herói atravessa paredes ou portas | Adicione **Ao colidir com** obj_wall (ou obj_door) com **parar o movimento** |
| O herói fica preso num corredor | Faça o corredor com duas casas de largura |
| A chave não faz nada | Você montou **Destruir todas as instâncias de** obj_door em obj_key? |
| Não consigo abrir a porta | A chave está num lugar que o herói alcança sem passar por uma porta? |
| A chegada diz "Pegue todas as gemas primeiro!" | Ainda tem uma gema em algum lugar. Encontre! |
| Perdi todas as vidas | O jogo começa de novo. Cuidado com as bombas! |
| Apaguei algo sem querer | **Ferramentas > Restaurar recursos excluídos...** |

## Palavras para saber

- **Sprite**: uma imagem
- **Objeto**: algo no seu jogo que pode fazer coisas
- **Sólido**: um objeto que é como um tijolo de parede
- **Evento**: "quando algo acontece"
- **Colisão**: quando duas coisas se tocam
- **Vidas**: quantas tentativas você ainda tem

## Desafios

- **Tente isto (5 min):** mude os pontos que uma gema dá, ou as mensagens.
- **Vá mais longe:** adicione uma segunda chave e mais portas, ou esconda uma gema atrás de
  uma porta.
- **Invente:** troque de computador com um amigo ou uma amiga e tente ganhar o labirinto
  dele ou dela.

## Pense nisso

1. O que a chave faz quando o herói toca nela?
2. Por que a chegada pode dizer "Pegue todas as gemas primeiro!"?
3. O que acontece quando você perde todas as vidas?
