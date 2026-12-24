# Editor de Salas

> [English](Room-Editor) | [Français](Editeur_Salles_fr) | [Deutsch](Raum_Editor_de) | [Italiano](Editor_Stanze_it) | [Español](Editor_Salas_es) | [Português](Editor_Salas_pt) | [Slovenščina](Urejevalnik_Sob_sl) | [Українська](Redaktor_Kimnat_uk) | [Русский](Redaktor_Komnat_ru)

---

[Voltar ao Início](Home_pt)

Salas são os níveis, ecrãs ou cenas do seu jogo. O Editor de Salas
permite-lhe desenhar estes espaços colocando objetos e configurando
fundos.

---

## Abrir o Editor de Salas

1. Clique duas vezes numa sala existente na árvore de recursos, ou
2. Clique com o botão direito em **Rooms** > **Create Room**

![O Editor de Salas: uma paleta de objetos à esquerda para escolher o
que colocar, a área da sala ao centro com um nível de plataformas
preenchido (ferramentas de grelha, encaixe e seleção na barra de
ferramentas acima), e propriedades de sala/instância mais uma pré-visualização em miniatura à direita](images/room-editor.png)

---

## Propriedades da sala

### Propriedades básicas

Selecione a sala (ou clique numa parte vazia dela) para ver as suas propriedades no painel **Propriedades**:

| Propriedade | Descrição |
|-------------|-----------|
| **Nome** | Identificador único (ex.: `room_nivel1`); renomeie-a na árvore de recursos |
| **Largura** | Largura da sala em pixels |
| **Altura** | Altura da sala em pixels |
| **Cor de Fundo** | A cor por trás de todo o resto |
| **Planos de Fundo** | **Configurar...** abre as camadas de plano de fundo (veja abaixo) |
| **Ativar Visualizações** | Liga a câmera; **Configurar...** abre as visualizações (veja abaixo) |
| **Instâncias** | Quantas instâncias a sala contém |

Duas configurações não estão neste painel: a **velocidade do jogo** é a mesma para todas as
salas (60 passos por segundo, a menos que o projeto diga outra coisa) e é mudada durante o jogo
com a ação **Definir velocidade da sala**; para que uma sala guarde o seu estado quando você sai
dela, use a ação **Definir persistência da sala**.

### Convenção de nomes

Use o prefixo `room_` para as salas:
- `room_menu`
- `room_nivel1`
- `room_fim_de_jogo`
- `room_creditos`

---

## Interface do editor de salas

### Barra de ferramentas
- **Salvar** - Salvar a sala (Ctrl+S)
- **Desfazer** / **Refazer** - Desfazer ou refazer a última alteração (Ctrl+Z / Ctrl+Y)
- **Copiar**, **Recortar**, **Colar**, **Duplicar** - Agem sobre as instâncias selecionadas (Ctrl+C / X / V / D)
- **Grade** - Mostrar ou esconder a grade
- **Alinhar** - Alinhar à grade as instâncias que você coloca ou move
- **Deslocar Tudo** - Mover todas as instâncias por um deslocamento X/Y
- **Limpar Tudo** - Remover todas as instâncias da sala
- **Paleta de Blocos...** - Pintar blocos a partir de um conjunto de blocos (**+** abre outra paleta)
- **Flutuar** - Abrir o editor na sua própria janela

### Painéis
- **Objetos** (à esquerda) - Os objetos que você pode colocar; clique num deles e depois na sala
- **Sala** (ao centro) - A própria sala, onde você coloca, seleciona e move instâncias
- **Propriedades** (à direita) - As propriedades da sala ou da instância selecionada

---

## Colocar objetos

### Adicionar instâncias

1. Selecione um objeto no painel **Objetos**
2. Clique na sala para colocar uma instância
3. Clique e arraste para pintar várias instâncias seguidas

### Selecionar instâncias

- Clique numa instância para selecioná-la (clicar de novo numa pilha de instâncias escolhe a de baixo)
- Segure **Shift** e clique para acrescentar uma instância à seleção ou retirá-la
- Arraste um retângulo numa parte vazia da sala para selecionar todas as instâncias dentro dele

### Mover instâncias

- Arraste com o mouse as instâncias selecionadas
- Com **Alinhar** ativado, elas ficam sobre a grade
- **Deslocar Tudo** move de uma vez todas as instâncias da sala

### Apagar instâncias

- Selecione instâncias e pressione **Delete**, ou
- Clique com o botão direito numa instância para apagá-la (arrastar com o botão direito apaga todas as que você percorre)
- **Limpar Tudo** remove todas

---

## Configurações da grade

A grade tem 32 x 32 pixels:

1. Clique em **Grade** na barra de ferramentas para mostrá-la
2. Clique em **Alinhar** para que as instâncias colocadas ou movidas se alinhem a ela

---

## Planos de fundo

### Definir um plano de fundo

1. Nas **Propriedades** da sala, clique em **Configurar...** ao lado de **Planos de Fundo**
2. Escolha uma camada (**Plano de Fundo 0** a **Plano de Fundo 7**) e uma **Imagem**
3. Ajuste as opções de exibição

### Opções de plano de fundo

| Opção | Descrição |
|-------|-----------|
| **Visível** | Mostrar ou esconder a camada |
| **Primeiro Plano** | Desenhar à frente dos objetos |
| **Imagem** | O recurso de plano de fundo a mostrar |
| **Esticar** | Esticar para preencher a sala |
| **Bloco H** | Repetir na horizontal |
| **Bloco V** | Repetir na vertical |
| **Velocidade H** | Velocidade de rolagem horizontal (paralaxe) |
| **Velocidade V** | Velocidade de rolagem vertical (paralaxe) |

### Camadas de plano de fundo

Uma sala aceita até **8 camadas de plano de fundo**, cada uma com a sua velocidade de rolagem
para efeitos de paralaxe. Exemplo:
- Camada 0: céu (o mais distante)
- Camada 1: montanhas (rolagem lenta)
- Camada 2: árvores (rolagem média)
- Camada 3: chão (sem rolagem)

---

## Visualizações (câmera)

As visualizações decidem que parte da sala aparece na tela. É possível configurar até
**8 visualizações** (Visualização 0 a Visualização 7) por sala — a Visualização 0 é visível por
padrão; ative outras para tela dividida ou imagem dentro da imagem.

### Ativar as visualizações

1. Marque **Ativar Visualizações** nas propriedades da sala
2. Clique em **Configurar...** logo abaixo e configure a Visualização 0 (a principal)

### Propriedades da visualização

| Propriedade | Descrição |
|-------------|-----------|
| **Visualização na Sala: X/Y** | Canto superior esquerdo da visualização na sala |
| **Visualização na Sala: largura/altura** | Tamanho da área visível |
| **Porta na Tela: X/Y** | Posição na tela |
| **Porta na Tela: largura/altura** | Tamanho na tela (pode esticar) |
| **Seguir** | O objeto que a visualização segue |
| **Borda H / Borda V** | Zona morta antes de a câmera se mover |
| **Velocidade H / Velocidade V** | A rapidez com que a câmera pode se mover (-1 = sem limite) |

### Seguir um objeto

Para que a câmera siga o jogador:
1. Defina **Seguir** como `obj_jogador`
2. Ajuste **Borda H** e **Borda V** para uma rolagem suave

---

## Ordem das salas

A ordem das salas na árvore de recursos determina:
1. Que sala é carregada primeiro (a de cima é a sala inicial)
2. A ordem das ações **Sala seguinte** e **Sala anterior**

### Mudar a ordem das salas

- Arraste as salas na árvore de recursos
- Ou clique com o botão direito e escolha **Mover Para Cima** / **Mover Para Baixo**

---

## Propriedades da instância

Quando você seleciona uma instância, pode mudar:

| Propriedade | Descrição |
|-------------|-----------|
| **Posição (X, Y)** | Coordenadas exatas |
| **Escala** | Fator de tamanho |
| **Rotação** | Ângulo em graus |
| **Visível** | Se a instância é desenhada |

---

## Dicas e boas práticas

### Organização
- Dê às salas nomes claros conforme a sua função
- Deixe o menu principal como primeira sala
- Use tamanhos de sala coerentes dentro de um jogo

### Desempenho
- Não coloque instâncias demais numa só sala
- Use blocos para a geometria fixa do nível
- Destrua as instâncias fora da tela quando possível

### Design de níveis
- Comece com um esboço aproximado
- Teste com frequência enquanto constrói
- Deixe espaço para o jogador se mover
- Pense no posicionamento dos inimigos e na dificuldade

---

## Exemplo: disposição de um nível de plataforma

```
room_nivel1 (640 x 480)

Instâncias:
- obj_jogador em (64, 400)
- obj_chao em (0, 448), (32, 448), (64, 448)... (fileira inteira)
- obj_plataforma em (200, 350)
- obj_plataforma em (350, 250)
- obj_moeda em (220, 320), (370, 220)
- obj_inimigo em (400, 416)
- obj_chegada em (600, 400)

Plano de fundo:
- bg_ceu (em blocos, sem rolagem)
- bg_nuvens (em blocos na horizontal, velocidade = 1)
```

---

## Próximos passos

- [[Editor_Objetos_pt]] - Criar objetos para colocar nas salas
- [[Eventos_e_Acoes_pt]] - Dar interatividade aos seus níveis
- [[Exportar_Jogos_pt]] - Compartilhar o seu jogo terminado
