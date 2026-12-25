# Labirinto 3 com Blockly

Um curso baseado no exemplo incluído **Labirinto — Nível 3** (aba Bem-vindo, **Experimente um jogo de exemplo**), lido e modificado na aba **🧩 Blockly** do editor de objetos: um gato recolhe doces e chega à bandeira ao longo de cinco níveis cada vez mais difíceis. Os eventos e as ações aparecem como blocos coloridos, e cada ficha mostra os blocos de que fala. Cobre as mesmas sete lições de [Labirinto 3, nível a nível](Course-maze-3_pt), que usa a lista de eventos; os professores escolhem um dos dois.

Os alunos não reconstroem o jogo. Eles abrem o projeto pronto, estudam os blocos que cada nível introduz, respondem a perguntas sobre eles e depois mudam algo nos blocos e testam o resultado.

## Como o curso funciona

1. Abra o exemplo e jogue primeiro o nível da lição.
2. Com a ficha do aluno, encontre cada objeto novo, abra a sua aba **🧩 Blockly** e leia os seus blocos: um bloco de evento (**Ao ser criado**, **Ao colidir com**…) com os blocos que ele executa dentro.
3. Responda à folha de exercícios; as respostas estão no guia do professor e no gabarito.
4. Faça a tarefa de modificação da lição nos blocos (clique em um valor e digite, mude uma lista suspensa, arraste um bloco para dentro ou para fora) e teste-a com **F5**.

## Lições

| Lição | Nível | Ideias novas |
|---|---|---|
| 1 | Sala inicial | a aba Blockly e a sua caixa de ferramentas, **Ao ser criado**, variáveis do jogo (pontos, vidas), música em loop, fundos como tela de título |
| 2 | Nível 1, parte 1 | eventos do teclado, movimento em uma grade, paredes, objetos pai (herança) |
| 3 | Nível 1, parte 2 | **Ao ser destruído** e pontos, um bloco «Se… então… senão» com duas bocas, o objeto controlador, desenhar os pontos e as vidas |
| 4 | Nível 2 | portas: **A cada passo**, contar instâncias, **Início de bloco** e **Fim de bloco**, um objeto que se destrói sozinho |
| 5 | Nível 3 | monstros: direções aleatórias, dar meia-volta, tentar várias direções uma após a outra, um só bloco de colisão para três monstros por meio de um pai |
| 6 | Nível 4 | interruptores e bombas: mudar outros objetos, explosões, **Fim da animação** |
| 7 | Nível 5 | empurrar blocos para os buracos: `other`, posições relativas, dois objetos que se destroem um ao outro |


## Para professores

Sete aulas de 45 a 50 minutos, em ordem: cada lição usa ideias das anteriores (os pais da lição 2, «um bloco de pergunta controla o bloco abaixo dele» da lição 4, blocos de texto com uma expressão da lição 5). Cada lição tem uma ficha do aluno, uma folha de exercícios, um gabarito e um guia do professor com uma sugestão de tempos, os erros frequentes e uma rubrica de quatro níveis. Cada página pode ser baixada como arquivo ODT editável.

Os nomes dos blocos nas fichas são os que a aba Blockly mostra, em inglês e em francês; um teste os lê da página real. O exemplo traz o seu próprio conjunto de blocos, então cada bloco que o curso usa está na caixa de ferramentas qualquer que seja o nível do IDE (verificado no nível padrão Iniciante). Os alunos mudam o exemplo em todas as lições, por isso cada ficha pede que salvem primeiro uma cópia (**Arquivo > Salvar Projeto Como...**). Cada comportamento que as fichas descrevem foi verificado rodando o jogo, e cada mudança de blocos que as tarefas pedem foi feita na página Blockly real e depois executada.

**Projetos de referência:** [maze_3_course_reference_projects.zip](downloads/solutions/maze_3_course_reference_projects.zip) traz cada tarefa de modificação já feita, para os alunos que se perderem. É o mesmo zip de *Labirinto 3, nível a nível*: um projeto mudado nos blocos e o mesmo projeto mudado na lista de eventos são o mesmo jogo. Cada pasta contém só os arquivos que diferem do exemplo; o README no zip explica como usá-los.

| Lição | O que um aluno mostra no nível mais alto da rubrica |
|---|---|
| 1 | Encontra a aba Blockly e a caixa de ferramentas, explica o que **Ao ser criado** prepara e como as duas camadas de fundo formam o título |
| 2 | Explica o movimento em grade com **Testar alinhamento à grade** e por que as paredes param o gato por meio do seu pai |
| 3 | Explica por que um doce dá pontos em **Ao ser destruído**, os dois ramos da pergunta da bandeira e o que o controlador desenha |
| 4 | Explica o **A cada passo** da porta e por que **Início de bloco** e **Fim de bloco** importam |
| 5 | Explica a cadeia de decisões dos monstros e substitui três blocos de colisão por um só por meio de um pai |
| 6 | Explica Aplica-se a, **Executar eventos** e por que a explosão sai do caminho |
| 7 | Explica `other` em dois eventos e o evento do gato que substitui o do seu pai |


Bom saber antes de começar:

- O Blockly arrasta um bloco com todos os blocos abaixo dele. Várias lições mostram como remover um só bloco (clique direito, **Eliminar Bloco**) e como mudar um valor sem arrastar (clique nele e digite).
- Uma ação pode agir sobre outros objetos: o seu bloco termina com **Aplica-se a:** (lição 6: o **Mudar instância** da placa age sobre cada bomba, **Objeto** `obj_bomb`). Um bloco recém-tirado da caixa de ferramentas aplica-se a **Si mesmo**.
- O nível 5 tem uma segunda bandeira a duas casas da partida, que termina o jogo na hora. A lição 7 avisa os alunos e faz de apagá-la a primeira tarefa de modificação.
- Os objetos têm uma profundidade (lição 6: a explosão é desenhada na frente das paredes). O editor de objetos a mostra no campo **Profundidade**, ao lado de Pai; uma profundidade menor é desenhada na frente.
