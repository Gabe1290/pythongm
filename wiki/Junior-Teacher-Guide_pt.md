# PyGameMaker Junior: guia do professor

*[Início](Home_pt) | [Recursos para professores](Teacher-Resources) (em inglês)*

---

## O que é o Junior

O Junior é uma edição simplificada do PyGameMaker para alunos de cerca de 8 a 9 anos. É o
mesmo programa, com os mesmos arquivos de projeto das outras edições. Ele só esconde algumas
coisas, então um projeto criado no Junior abre normalmente no Beginner, no Advanced ou no
Development, e vice-versa.

## Como ativar

1. Abra **Ferramentas > Preferências > Geral > Edição do IDE** e escolha **Junior**.
2. Clique em OK e **reinicie o IDE**. A aparência, a fonte e os menus são aplicados na
   abertura.
3. Para voltar, repita os passos e escolha outra edição. É por isso que as Preferências
   continuam no menu Ferramentas também no Junior.

Observações:
- **Computadores compartilhados:** a edição é uma configuração por usuário. Se você prepara
  muitas máquinas, coloque `"edition": "junior"` em `.pygamemaker/config.json`, na pasta
  pessoal do usuário.
- **Tema e fonte:** se numa máquina alguém já mudou o tema ou a fonte nas Preferências, essa
  escolha tem prioridade sobre a fonte maior e o tema de alto contraste do Junior. Redefina-os
  lá se a máquina parecer não mudar.
- **Barra de blocos do Blockly:** a seleção de blocos do Junior vale para os projetos
  **novos**. Um projeto existente mantém a seleção com que foi salvo. Mudar de edição nas
  Preferências aplica a seleção da nova edição também ao projeto aberto.

## O que os alunos veem

| Área | No Junior |
|---|---|
| Aparência | Fonte maior, ícones maiores na barra de ferramentas, tema de alto contraste |
| Menu Arquivo | Novo, Abrir, Salvar, Salvar como, Fechar, Recentes, **Exportar como HTML5**, Sair |
| Menu Recursos | Importar sprite, som, fundo; **Criar sprite**, objeto, sala |
| Menu Compilar | **Testar Jogo** |
| Menu Ferramentas | Preferências, Restaurar recursos excluídos, Idioma |
| Editor de objetos | **Só Blockly.** Sem a aba Lista de eventos, sem a aba Editor de Código |
| Barra do Blockly | 46 blocos, exatamente os que os tutoriais Junior usam |
| Botão direito no Blockly | Duplicar e Eliminar nos blocos; Desfazer, Refazer e Organizar na área de trabalho |
| Exportação | Só HTML5 |

Escondidos de propósito: as outras exportações (desktop, Android, Kivy, zip), a importação do
GameMaker, as configurações de salvamento automático, as configurações do projeto, Localizar e
substituir, scripts e fontes, os pacotes de objetos e salas, depuração e compilação, a
configuração dos blocos de ação e as ferramentas de manutenção.

Continua visível: o pequeno painel de eventos "Padrão" à esquerda no editor de objetos. Ele
mostra os eventos que o Blockly cria. Os alunos podem ignorá-lo.

## Roteiro sugerido (cerca de 60 minutos)

| Tempo | Atividade |
|---|---|
| 0-10 | Apresentação: barra de ferramentas, recursos, botão de jogar. Abra um exemplo na aba Bem-vindo e aperte F5 |
| 10-25 | Ficha do aluno, partes 1 a 3: começar um projeto e depois desenhar um sprite |
| 25-45 | Partes 4 e 5: mover um objeto, construir uma sala, jogar |
| 45-55 | Parte 6: exportar em HTML5 e abrir no navegador |
| 55-60 | Compartilhar, e as perguntas "Pense nisso" como bilhete de saída |

Para uma aula de 45 minutos: partes 1 a 5, e a exportação na próxima vez.

**Parte 7 (bônus, opcional): pegar frutas.** Para quem termina cedo: um objeto `obj_fruit`
que o herói pega ao colidir, com a pontuação na tela. Não está incluída nos tempos acima.
Ofereça como trabalho livre quando a parte 6 estiver pronta, ou como tarefa de casa se faltar
tempo.

Próximas lições: os tutoriais Junior em **Ajuda > Tutoriais**: Primeiros Passos com o
PyGameMaker, Seu Primeiro Jogo, Pong Clássico, Breakout, Fusão de frutas, Cesta de frutas.
Cada um tem sua própria ficha do aluno e seu próprio guia do professor.

## Problemas comuns

| Sintoma | Causa e solução |
|---|---|
| O objeto não se mexe | Nenhum bloco embaixo do evento, ou o objeto não foi colocado na sala |
| O herói desliza sem parar | Precisa de **Teclado: nenhuma tecla** com **parar o movimento** |
| O sprite não aparece | Nenhum sprite escolhido no objeto |
| "Nome já em uso" | Já existe um sprite com esse nome. Escolher outro |
| Um nome é recusado | Usar letras, algarismos e sublinhados, sem espaços nem caracteres especiais |
| Apagado sem querer | Ferramentas > Restaurar recursos excluídos |
| Janela do jogo cinza | Muitas vezes um computador lento ou com pouca memória. Esperar e tentar de novo |
| A pontuação não sobe (parte 7) | O evento de colisão precisa estar em **obj_hero** (não em obj_fruit), com obj_fruit escolhido na lista |
| O jogo exportado precisa de internet | Jogos com código Python carregam um ambiente de execução online. Se for perguntado, escolher incluí-lo para usar offline |
| Um exemplo usa um bloco que os alunos não encontram | Os exemplos podem usar blocos fora da seleção Junior. Eles funcionam do mesmo jeito; só não dá para adicionar aquele bloco de novo |

## Limites que vale conhecer

- Os alunos não podem adicionar os blocos que o Beginner tem e o Junior não, por exemplo
  Definir gravidade, Se colisão e Pausa, mesmo que um exemplo os use.
- Um sprite começa com 32 por 32 pixels. Dá para aumentá-lo no editor de sprites.
- HTML5 é a única forma de compartilhar. Se você precisar de outro formato, mude para a
  edição Beginner e use **Compilar > Exportar Jogo...**.

## Verificar o trabalho

Peça a cada aluno que mostre: um sprite desenhado por ele, um objeto que se mexe, uma sala e
o arquivo `.html` exportado funcionando no navegador.
