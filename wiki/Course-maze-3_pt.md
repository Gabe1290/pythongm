# Labirinto 3, nível a nível

*[Início](Home_pt) | [Recursos para professores](Teacher-Resources) (em inglês)*

---

Um curso baseado no exemplo incluído **Labirinto — Nível 3** (aba Bem-vindo, **Experimente um jogo de exemplo**): um gato recolhe doces e chega à bandeira ao longo de cinco níveis cada vez mais difíceis. Os alunos não reconstroem o jogo. Eles abrem o projeto pronto, estudam os objetos e os eventos que cada nível introduz, respondem a perguntas sobre eles e depois mudam ou ampliam algo e testam o resultado.

## Como o curso funciona

1. Abra o exemplo e jogue primeiro o nível da lição.
2. Com a ficha do aluno, encontre cada objeto novo e leia seus eventos e ações no editor de objetos.
3. Responda à folha de exercícios; as respostas estão no guia do professor e no gabarito.
4. Faça a tarefa de modificação da lição e teste-a com **F5**.

## Lições

| Lição | Nível | Ideias novas |
|---|---|---|
| 1 | Sala inicial | evento Criação, variáveis do jogo (pontos, vidas), música em loop, fundos como tela de título |
| 2 | Nível 1, parte 1 | eventos do teclado, movimento em uma grade, paredes, objetos pai (herança) |
| 3 | Nível 1, parte 2 | evento Destruição e pontos, Se… então… senão, o objeto controlador, desenhar os pontos e as vidas |
| 4 | Nível 2 | portas: evento Passo, contar instâncias, um objeto que se destrói sozinho |
| 5 | Nível 3 | monstros: direções aleatórias, dar meia-volta, tentar várias direções uma após a outra |
| 6 | Nível 4 | interruptores e bombas: mudar outros objetos, explosões, profundidade |
| 7 | Nível 5 | empurrar blocos para os buracos: `other`, posições relativas, dois objetos que se destroem um ao outro |



## Para professores

Sete aulas de 45 a 50 minutos, em ordem: cada lição usa ideias das anteriores (os pais da lição 2, «uma pergunta controla a ação seguinte» da lição 4). Cada lição tem uma ficha do aluno, uma folha de exercícios, um gabarito e um guia do professor com uma sugestão de tempos, os erros frequentes e uma rubrica de quatro níveis. Cada página pode ser baixada como arquivo ODT editável.

Os alunos mudam o exemplo em todas as lições, por isso cada ficha pede que salvem primeiro uma cópia (**Arquivo > Salvar Projeto Como...**). Cada comportamento que as fichas descrevem, incluindo as tabelas «Travou?», foi verificado rodando o jogo.

**Projetos de referência:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) traz cada tarefa de modificação já feita, para os alunos que se perderem. Cada pasta contém só os arquivos que diferem do exemplo; o README no zip explica como usá-los.

| Lição | O que um aluno mostra no nível mais alto da rubrica |
|---|---|
| 1 | Explica o que o evento Criação prepara e como as duas camadas de fundo formam o título |
| 2 | Explica o movimento em grade com **Testar alinhamento à grade** e por que as paredes param o gato por meio do seu pai |
| 3 | Explica por que um doce dá pontos no seu evento Destruição, os dois ramos da pergunta da bandeira e o que o controlador desenha |
| 4 | Explica o evento Passo da porta e por que o bloco importa |
| 5 | Explica a cadeia de decisões dos monstros e junta três eventos de colisão em um só com um pai |
| 6 | Explica Aplica-se a, Executar eventos e por que a explosão sai do caminho |
| 7 | Explica `other` em dois eventos e o evento do gato que substitui o do seu pai |



Bom saber antes de começar:

- O nível 5 tem uma segunda bandeira a duas casas da partida, que termina o jogo na hora. A lição 7 avisa os alunos e faz de apagá-la a primeira tarefa de modificação.
- Os objetos têm uma profundidade (lição 6: a explosão é desenhada na frente das paredes). O editor de objetos a mostra no campo **Profundidade**, ao lado de Pai; uma profundidade menor é desenhada na frente.

## Lições publicadas

As lições existem em inglês e em francês; os links levam às páginas em inglês.

| Lição | Ficha do aluno | Folha de exercícios | Gabarito | Guia do professor |
|---|---|---|---|---|
| Maze 3 — Lesson 1: The Start Room | [Ficha do aluno](Student-Handout-maze-3-01-start-room) | [Folha de exercícios](Worksheet-maze-3-01-start-room) | [Gabarito](Answer-Key-maze-3-01-start-room) | [Guia do professor](Teacher-Guide-maze-3-01-start-room) |
| Maze 3 — Lesson 2: Moving on a Grid, Walls and Parents | [Ficha do aluno](Student-Handout-maze-3-02-level1-grid-walls) | [Folha de exercícios](Worksheet-maze-3-02-level1-grid-walls) | [Gabarito](Answer-Key-maze-3-02-level1-grid-walls) | [Guia do professor](Teacher-Guide-maze-3-02-level1-grid-walls) |
| Maze 3 — Lesson 3: Score, Goal and the Game Controller | [Ficha do aluno](Student-Handout-maze-3-03-level1-score-goal) | [Folha de exercícios](Worksheet-maze-3-03-level1-score-goal) | [Gabarito](Answer-Key-maze-3-03-level1-score-goal) | [Guia do professor](Teacher-Guide-maze-3-03-level1-score-goal) |
| Maze 3 — Lesson 4: Doors That Open by Themselves | [Ficha do aluno](Student-Handout-maze-3-04-level2-doors) | [Folha de exercícios](Worksheet-maze-3-04-level2-doors) | [Gabarito](Answer-Key-maze-3-04-level2-doors) | [Guia do professor](Teacher-Guide-maze-3-04-level2-doors) |
| Maze 3 — Lesson 5: Monsters | [Ficha do aluno](Student-Handout-maze-3-05-level3-monsters) | [Folha de exercícios](Worksheet-maze-3-05-level3-monsters) | [Gabarito](Answer-Key-maze-3-05-level3-monsters) | [Guia do professor](Teacher-Guide-maze-3-05-level3-monsters) |
| Maze 3 — Lesson 6: Triggers and Bombs | [Ficha do aluno](Student-Handout-maze-3-06-level4-bombs) | [Folha de exercícios](Worksheet-maze-3-06-level4-bombs) | [Gabarito](Answer-Key-maze-3-06-level4-bombs) | [Guia do professor](Teacher-Guide-maze-3-06-level4-bombs) |
| Maze 3 — Lesson 7: Pushing Blocks into Holes | [Ficha do aluno](Student-Handout-maze-3-07-level5-blocks) | [Folha de exercícios](Worksheet-maze-3-07-level5-blocks) | [Gabarito](Answer-Key-maze-3-07-level5-blocks) | [Guia do professor](Teacher-Guide-maze-3-07-level5-blocks) |
