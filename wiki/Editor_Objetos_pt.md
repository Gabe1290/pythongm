# Editor de Objetos

> [English](Object-Editor) | [Français](Editeur_Objets_fr) | [Deutsch](Objekt_Editor_de) | [Italiano](Editor_Oggetti_it) | [Español](Editor_Objetos_es) | [Português](Editor_Objetos_pt) | [Slovenščina](Urejevalnik_Objektov_sl) | [Українська](Redaktor_Obiektiv_uk) | [Русский](Redaktor_Obektov_ru)

---

[Voltar ao Início](Home_pt)

Os objetos são os blocos fundamentais de construção do seu jogo.
Representam tudo, desde jogadores e inimigos até colecionáveis e
elementos de interface.

---

## Abrir o editor de objetos

1. Dê um clique duplo num objeto existente na árvore de recursos, ou
2. Clique com o botão direito em **Objetos** > **➕ Criar Novo(a)...** (o primeiro item do menu)

![O editor de objetos: à esquerda uma lista de eventos (Criação, Passo, vários
eventos de colisão, Teclado, Sem vidas, Início do jogo), à direita as
propriedades do objeto (Sprite, Pai, Visível/Persistente/Sólido) e as abas
Lista de Eventos / Blockly / Editor de Código, que escolhem como você escreve
as ações de cada evento](images/object-editor.png)

---

## Propriedades do objeto

### Propriedades básicas

| Propriedade | Descrição |
|-------------|-----------|
| **Sprite** | A imagem que o objeto mostra |
| **Pai** | Um objeto do qual este herda (eventos, colisões incluídas) |
| **Profundidade** | Ordem de desenho: uma profundidade menor é desenhada na frente |
| **Visível** | Se o objeto é desenhado (padrão: sim) |
| **Persistente** | O objeto sobrevive às mudanças de sala |
| **Permanece destruído** | Uma vez destruído, não volta quando a sala reinicia |
| **Sólido** | Objetos sólidos bloqueiam o movimento |

O **nome** do objeto (ex.: `obj_player`) é o seu nome na árvore de recursos; renomeie-o lá.

### Convenção de nomes

Use o prefixo `obj_` para os objetos:
- `obj_player`
- `obj_enemy`
- `obj_coin`
- `obj_wall`

---

## Eventos

Eventos são gatilhos que fazem as ações serem executadas. Clique em **+ Adicionar Evento** para adicionar um.

### Eventos comuns

| Evento | Quando dispara |
|--------|----------------|
| **Criação** | Uma vez, quando uma instância é criada |
| **Destruição** | Quando a instância é destruída |
| **Passo** | A cada passo do jogo (60 vezes por segundo por padrão) |
| **Início do passo** / **Fim do passo** | No início / no fim de cada passo |
| **Desenho** | Durante a fase de desenho |
| **Desenho da interface** | Por cima de tudo, sem se mover com a visualização (para um placar ou um HUD) |
| **Alarme [0-11]** | Quando um alarme chega a zero |

### Eventos de teclado

| Evento | Quando dispara |
|--------|----------------|
| **Tecla pressionada** | Uma vez, quando uma tecla é pressionada |
| **Tecla solta** | Uma vez, quando uma tecla é solta |
| **Teclado (mantido)** | A cada passo enquanto uma tecla é mantida |
| **Teclado <nenhuma tecla>** | A cada passo enquanto nenhuma tecla é pressionada |

### Eventos de mouse

A lista de eventos de mouse está em inglês:

| Evento | Quando dispara |
|--------|----------------|
| **Mouse <Left Button>** (Right, Middle) | Quando esse botão é pressionado com o ponteiro sobre a instância |
| **Mouse <Left Released>** (Right, Middle) | Quando esse botão é solto sobre a instância |
| **Mouse <Left Down>** (Right) | A cada passo enquanto esse botão é mantido sobre a instância |
| **Mouse <Left Double Click>** (Right) | Dois cliques na instância em menos de meio segundo |
| **Mouse <Enter>** / **Mouse <Leave>** | Uma vez, quando o ponteiro chega à instância / sai dela |
| **Mouse <Hover>** | A cada passo enquanto o ponteiro está sobre a instância |
| **Mouse <Move>** | Quando o mouse se move, em qualquer lugar |
| **Mouse <Wheel Up>** / **Mouse <Wheel Down>** | Quando a roda gira, em qualquer lugar |
| **Mouse <Drag Start>** / **<Drag>** / **<Drag End>** | Um arrasto com o botão esquerdo começado na instância: no primeiro movimento, a cada movimento, ao soltar |
| **Global Mouse <Left Button>** (Right; também **<Left Released>**, **<Right Released>**) | O mesmo, mas em qualquer lugar da janela |

"Sobre a instância" quer dizer sobre o seu sprite (o seu retângulo de colisão; para um
sprite preciso, os seus pixels visíveis). Um objeto sem sprite nunca está sob o ponteiro: um
objeto que deve reagir a um clique em qualquer lugar -- um tabuleiro, um menu -- usa os eventos
Global. Numa tela sensível ao toque, um toque conta como o botão esquerdo. No editor Blockly, as
opções do bloco do mouse marcadas "(em qualquer lugar)" são os eventos Global.

### Eventos de colisão

| Evento | Quando dispara |
|--------|----------------|
| **Colisão com…** [objeto] | Quando a instância começa a tocar uma instância desse objeto |

### Outros eventos

| Evento | Quando dispara |
|--------|----------------|
| **Fora da sala** | Quando a instância está completamente fora da sala |
| **Toca a borda da sala** | Quando a instância se sobrepõe à borda da sala |
| **Início do jogo** | Uma vez, quando o jogo começa |
| **Fim do jogo** | Uma vez, quando o jogo é fechado |
| **Início da sala** | Ao entrar numa sala |
| **Fim da sala** | Ao sair de uma sala |
| **Fim da animação** | Quando a animação do sprite chega ao último quadro |
| **Sem vidas** / **Sem saúde** | Quando as vidas / a saúde caem para 0 |

---

## Ações

Ações são operações realizadas quando os eventos disparam. Cada evento pode ter várias ações, executadas em ordem.

### Ações de movimento

- **Definir velocidade** - Definir a velocidade de movimento
- **Definir direção** - Definir a direção de movimento (0-360 graus)
- **Definir velocidade horizontal** - Definir a velocidade esquerda/direita
- **Definir velocidade vertical** - Definir a velocidade cima/baixo
- **Mover em direção a um ponto** - Mover-se em direção a coordenadas
- **Saltar para posição** - Ir na hora para coordenadas
- **Saltar para a posição inicial** - Voltar à posição inicial
- **Saltar para posição aleatória** - Ir para um lugar ao acaso

### Ações de instância

- **Criar instância** - Gerar um novo objeto
- **Destruir instância** - Remover a instância atual
- **Mudar instância** - Transformar-se em outro tipo de objeto

### Ações de tempo

- **Definir alarme** - Iniciar uma contagem regressiva
- **Pausa** - Parar a execução por um instante

### Ações de desenho

- **Desenhar sprite** - Desenhar uma imagem de sprite
- **Desenhar texto** - Mostrar texto na tela
- **Desenhar retângulo** - Desenhar um retângulo preenchido ou só com contorno
- **Desenhar pontuação** - Mostrar a pontuação atual
- **Desenhar vidas** - Mostrar as vidas restantes
- **Desenhar barra de saúde** - Mostrar uma barra de saúde

### Pontuação, vidas e saúde

- **Definir pontuação** - Mudar a pontuação
- **Definir vidas** - Mudar o número de vidas
- **Definir saúde** - Mudar o valor da saúde
- **Testar pontuação** - Verificar uma condição sobre a pontuação
- **Testar vidas** - Verificar uma condição sobre as vidas
- **Testar saúde** - Verificar uma condição sobre a saúde

### Ações de sala

- **Sala seguinte** - Ir para a sala seguinte
- **Sala anterior** - Ir para a sala anterior
- **Reiniciar sala** - Reiniciar a sala atual
- **Ir para a sala** - Ir para uma sala específica

### Ações de som

- **Reproduzir som** - Tocar um efeito sonoro
- **Parar som** - Parar um som que está tocando
- **Reproduzir música** - Tocar música de fundo
- **Parar música** - Parar a música de fundo

### Ações de variáveis

- **Definir variável** - Atribuir um valor a uma variável
- **Testar variável** - Verificar uma condição sobre uma variável

---

## Programação visual com Blockly

Em vez da lista de ações, você pode passar para a aba **Blockly** para programar visualmente:

1. Abra um objeto
2. Clique na aba **Blockly**
3. Arraste blocos da caixa de ferramentas para criar a lógica
4. Os blocos se encaixam e formam programas completos

Veja [[Programacao_Visual_pt]] para mais detalhes.

---

## Dicas e boas práticas

### Organização
- Dê nomes descritivos aos objetos
- Agrupe objetos relacionados com prefixos parecidos
- Use o evento Criação só para inicializar

### Desempenho
- Evite cálculos pesados no evento Passo
- Use alarmes em vez de contar passos à mão
- Destrua as instâncias que saem da sala

### Depuração
- Use a ação **Mostrar mensagem** para ver valores
- Verifique a saída do console em busca de erros
- Teste com frequência enquanto constrói

---

## Exemplo: IA de inimigo simples

```
Evento Criação:
  - Definir alarme[0] = 60 (1 segundo a 60 FPS)
  - Definir direção = random(360)
  - Definir velocidade = 2

Evento Alarme[0]:
  - Definir direção = random(360)
  - Definir alarme[0] = 60

Colisão com obj_player:
  - Definir vidas relativo = -1
  - Destruir instância
```

---

## Próximos passos

- [[Editor_Salas_pt]] - Coloque objetos nos seus níveis de jogo
- [[Eventos_e_Acoes_pt]] - Referência completa de todos os eventos e ações
- [[Programacao_Visual_pt]] - Aprenda a programação por blocos com Blockly
