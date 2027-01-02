# Editor web

*[Início](Home_pt) | [Começar](Comecar_pt) | [Exportar jogos](Exportar_Jogos_pt)*

---

O **editor web do PyGameMaker** é um PyGameMaker mais simples que funciona inteiramente em um navegador web: não há
nada para instalar e ele funciona em um Chromebook da escola. Ele foi feito para os níveis **Junior** e **Iniciante**:
objetos com blocos, salas, sprites e planos de fundo que você desenha ou importa, sons e as quatro primeiras lições.
Os projetos passam livremente entre o editor web e o PyGameMaker para desktop.

## Abrir o editor

O editor web está on-line em **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**. Se seu professor ou sua professora lhe der outro endereço (uma cópia própria da escola), use esse. Os professores que quiserem colocar o editor on-line, em
um site da escola ou em um pen drive, encontram os detalhes em
[docs/WEB_HOSTING.md](https://github.com/Gabe1290/pythongm/blob/main/docs/WEB_HOSTING.md).

O editor não abre com um clique duplo no seu arquivo `index.html`; ele precisa vir de um endereço web.

## A disposição

O editor é organizado como o PyGameMaker para desktop:

- **a barra de ferramentas** no alto: pequenas imagens, cada uma com seu nome quando você deixa o mouse sobre ela, e um
  ☰ **Menu** à direita de tudo para o idioma e o tema;
- **a lista do seu projeto** à esquerda: Sprites, Sons, Planos de fundo, Objetos, Salas, Scripts e Fontes, com uma caixa de filtro,
  um **+** para criar um sprite, um plano de fundo, um objeto, uma sala, um script ou uma fonte, e um menu com o clique direito ou um toque longo;
- **os editores** no centro, uma **aba** para cada sprite, plano de fundo, objeto ou sala aberto, depois de uma aba **Bem-vindo**;
- **Propriedades** à direita: o nome, o tipo e a prévia do recurso selecionado, *Renomear* e *Excluir* (e, enquanto
  uma sala está aberta, seu tamanho, sua cor de fundo e sua imagem de fundo);
- **Tutoriais** à direita de tudo quando abertos, e uma barra de status embaixo.

Os painéis podem ser redimensionados arrastando as linhas entre eles. Em uma tela estreita (um tablet, abaixo de uns
1100 pixels de largura) a lista e o painel Propriedades ficam recolhidos e abrem sobre o editor por dois botões a mais
na barra de ferramentas.

## Num celular ou tablet

Num celular o editor se reorganiza para que cada tela caiba:

- a barra de ferramentas mantém a lista do projeto, *Salvar Projeto*, *Testar Jogo*, Propriedades e ☰ **Menu**; *Novo Projeto*, *Abrir Projeto*, *Exportar como HTML5…*, *Importar imagens ou sons* e *Tutoriais* vão para o menu;
- num objeto, Sprite, Pai e as caixas de seleção se recolhem atrás de um botão **Propriedades ▸**, para deixar a tela para os blocos;
- uma lição cobre o editor: **Voltar ao editor** a guarda, e **📖 Mostrar a lição** embaixo a traz de volta na mesma página;
- nos editores de desenho as ferramentas e as cores são faixas acima do desenho (uma coluna ao lado quando o celular está deitado); as outras configurações e os quadros ficam atrás de **Mais ▸**;
- numa sala um dedo coloca objetos; ative **✋ Rolar** para se mover pela sala com um dedo, ou use dois dedos.

Um tablet mantém o layout do computador, com botões maiores. Construir um jogo inteiro é mais confortável num tablet ou computador; um celular serve para pequenas mudanças, as lições e para jogar.

## O que você pode fazer

| | |
|---|---|
| **Novo Projeto** | Começa um projeto vazio (ele já contém uma sala). |
| **Abrir Projeto** | Abre um projeto salvo como `.zip`, pelo editor web ou pelo PyGameMaker para desktop. Você também pode arrastar o `.zip` para a página. |
| **Importar imagens ou sons** | Adicione imagens PNG, JPG, GIF, BMP ou WEBP e sons WAV, OGG, MP3 ou M4A (ou arraste-os para a página). Uma imagem vira um sprite (para um plano de fundo, use *Importar uma imagem* no **+** ao lado de Planos de fundo); um som vira um som. |
| **Objetos** | Um clique no nome (ou *Editar* no menu dele) abre um objeto com duas abas: **Blocos** (os mesmos blocos Blockly do desktop) e **Lista** (eventos e ações em lista, com suas configurações). Acima delas, escolha o sprite do objeto e o seu *Pai* (um objeto do qual ele herda eventos e colisões), e marque *Visível*, *Sólido* ou *Persistente*. |
| **Salas** | Um clique abre a sala: escolha um objeto e clique para colocá-lo, arraste para movê-lo, use a borracha ou o botão direito do mouse para tirá-lo. A grade e o encaixe ficam acima da sala; o tamanho, a cor de fundo e a imagem de fundo (repetida ou esticada), em Propriedades. *Desfazer* e *Refazer* funcionam aqui. |
| **Sprites** | *Desenhar um novo sprite* (o **+** ao lado de Sprites), ou clique em um para abri-lo. Desenhe com lápis, borracha, conta-gotas, preenchimento, linha, retângulo, elipse e seleção, em qualquer cor, também semitransparente; adicione, copie, mova e reproduza quadros de animação; ajuste a velocidade, a origem e a colisão precisa; redimensione; desfaça e refaça. |
| **Planos de fundo** | *Desenhar um novo plano de fundo* (640 x 480) ou importe um, com as mesmas ferramentas. Ajuste *Repetir horizontalmente* e *Repetir verticalmente*, confira as bordas com *Repetido 3 x 3* e defina uma grade de tileset. |
| **Scripts** | O **+** ao lado de Scripts cria um script; um clique abre seu código Python, como no editor de scripts do desktop (Tab recua; Esc e depois Tab sai da caixa). *Executar script* o executa, com `argument0` a `argument4`; renomear um script também o renomeia em *Executar script*. |
| **Fontes** | O **+** ao lado de Fontes cria uma fonte; um clique abre uma: *Família da fonte*, *Tamanho* (de 4 a 200), *Negrito* e *Itálico*, com uma linha de exemplo. Uma fonte indica uma fonte instalada no computador, como no editor de fontes do desktop; renomeá-la também a renomeia em *Definir fonte de desenho*. |
| **▶ Testar Jogo** | Roda o jogo no meio da página, com suas últimas alterações, mesmo as não salvas (F5 dentro de um editor faz o mesmo). *Parar* o encerra. |
| **Exportar como HTML5…** | Baixa o jogo como um único arquivo `.html`: qualquer pessoa pode abri-lo em um navegador para jogar, sem PyGameMaker. É o mesmo arquivo que a exportação HTML5 do desktop cria. |
| **Tutoriais** | Os quatro primeiros tutoriais, ao lado do editor, com um botão *Adicionar as imagens desta lição*. Em inglês, francês, alemão, espanhol, italiano, polonês, português, russo e esloveno eles são escritos para o próprio editor web: cada passo diz seus botões e as gavetas de blocos. Nos outros idiomas as lições são as do desktop, com uma nota que diz como os seus passos são feitos aqui. |
| **Idioma** | No menu ☰: English, Français, Deutsch, Español, Italiano, Polski, Português, Русский, Slovenščina, Українська. |
| **Tema** | No menu ☰: *Padrão*, *Claro* ou *Escuro*, os três do desktop. Enquanto nenhum for escolhido, o editor segue a configuração clara ou escura do computador; a escolha fica guardada neste navegador. |

## Salvar o seu trabalho

- **O editor guarda um rascunho neste navegador** enquanto você trabalha (*Salvamento automático: ligado*). Se a
  página for fechada por acidente, na próxima vez ele oferece **recuperar** o rascunho.
- **O rascunho fica neste navegador, neste computador, neste endereço.** Para guardar o seu trabalho, levá-lo para
  casa ou abri-lo no PyGameMaker para desktop, use **Salvar Projeto** e guarde o arquivo.
- Se o editor disser *O salvamento automático não está disponível aqui* (navegação privada, algumas configurações da
  escola), salve um `.zip` com frequência.
- Abrir outro projeto enquanto o aberto tem alterações não salvas pergunta antes.

## Usar sem internet

Depois de abrir o editor uma vez com conexão, ele também abre e funciona **sem internet** no mesmo endereço: as
lições, todos os idiomas, **▶ Testar Jogo** e **Exportar como HTML5…**.

- Enquanto a rede está fora, a marca **Sem ligação** aparece na barra de ferramentas. O ☰ **Menu** diz *Disponível
  sem ligação* quando o editor está pronto; até lá ele diz *Ainda não está pronto sem ligação*.
- **Guardar neste dispositivo**, no menu ☰, pede ao navegador que não apague o editor e o seu rascunho quando o disco
  estiver cheio. Salvar um `.zip` continua sendo a forma segura de guardar o seu trabalho.
- **Os jogos que usam Python** (os exemplos match-3, e os que têm um script, como *treasure*) precisam de mais um passo: no menu ☰, escolha, com conexão,
  *Fazer os jogos Python funcionarem sem ligação* (uns 14 MB). O menu diz então
  *Os jogos Python funcionam sem ligação neste dispositivo.*, e os jogos que você exportar levam o Python dentro.
- Quando uma nova versão do editor é publicada, um aviso diz *Uma nova versão do editor está pronta.* Aperte
  **Recarregar** quando for conveniente: o seu projeto e a aba aberta voltam como estavam.
- Dentro de uma página de outro site (o editor incorporado no Google Sites, por exemplo), ele só funciona on-line.

## Instalar

Em um Chromebook, ou no Chrome ou no Edge em um computador, o editor pode ser instalado como aplicativo: use o ícone
de instalação à direita da barra de endereços, ou *Instalar* no menu ⋮ do navegador. Ele então abre em sua própria
janela a partir de um ícone na estante, compartilha o seu rascunho com a página e funciona sem internet como ela.
Em um iPad: Compartilhar → *Adicionar à Tela de Início*.

## Passar do editor web para o desktop

Um `.zip` salvo pelo editor web abre sem mudanças no PyGameMaker para desktop, e um projeto do desktop salvo como
`.zip` abre no editor web. O editor web recusa um projeto criado por um PyGameMaker mais novo do que os que ele
conhece, em vez de correr o risco de danificá-lo.

Alguns projetos usam coisas que o editor web ainda não tem. Eles abrem, rodam e são salvos de volta mesmo assim, mas:
- as **extensões** (vista 3D, micro:bit, Thymio, jogos em rede…) não estão disponíveis;
- um objeto cujos blocos o editor web não consegue mostrar por inteiro abre **bloqueado** na aba *Blocos*, com uma
  mensagem dizendo o que seria perdido. A aba *Lista* dele continua funcionando.

## O estilo web no computador

O PyGameMaker de computador pode ter a aparência e o funcionamento do editor web, assim uma turma pode usar os dois com as mesmas lições.
Em *Ferramentas → Preferências… → Aparência*, coloque **Disposição:** em **Estilo web** e reinicie o PyGameMaker. Então:
- a barra de ferramentas tem os botões do editor web na mesma ordem, e os menus ficam no menu **☰**, na extremidade direita;
- cada categoria da árvore de recursos tem um **+** e mostra quantos recursos contém, e um único clique abre um recurso;
- o painel de propriedades tem **Renomear** e **Excluir**;
- um objeto abre na aba **Blocos**, com **Lista** ao lado e as suas configurações numa linha acima.

**Clássico**, o padrão, mantém o computador como sempre foi.

![O PyGameMaker de computador na disposição Estilo web, com um objeto aberto na aba Blocos](images/desktop-web-style.png)

**Pré-visualizar em um tablet ou celular.** No estilo web, **☰ → Pré-visualizar em** mostra a janela no tamanho de um tablet ou de um celular, para que o professor possa mostrar no projetor o que os alunos verão no editor web em seus próprios aparelhos. **Tablet** e **Celular** organizam a janela como o editor web: a árvore de recursos e o painel Propriedades deslizam pelas laterais, um celular mantém uma única fileira de botões (os outros vão para o topo do menu **☰**), as configurações de um objeto se recolhem atrás de **Propriedades ▸** e uma lição cobre o editor (**Voltar ao editor**, **📖 Mostrar a lição**). **Celular na horizontal** gira a tela. Em um celular, **Testar Jogo** executa o jogo do editor web, com suas setas na tela. Os editores de salas, sprites, fundos, sons, fontes e scripts mantêm o layout do computador e rolam. **Computador** devolve a janela de sempre. É uma pré-visualização, não um celular: confira a sensação em um aparelho de verdade.

## O que ele (ainda) não faz

- Editar sons: importe sons feitos em outro lugar.
- Colocar tiles em uma sala, ou mais de um plano de fundo nela (os que já existem são mostrados).
- Os jogos de exemplo não aparecem no editor; abra em vez disso o `.zip` de um exemplo.
- As lições a partir da 5 e os recursos dos níveis mais altos.

## Bom saber

- **Testar Jogo** no editor web usa o mesmo motor de jogo da exportação HTML5, não o do desktop. Um jogo pode se
  comportar de forma um pouco diferente do *Testar Jogo* no PyGameMaker para desktop.
- Os jogos que rodam código Python (a ação *Executar código*, usada pelos exemplos match-3, ou *Executar script*, usada por *treasure*) precisam de internet ao
  começar, a menos que este dispositivo tenha feito *Fazer os jogos Python funcionarem sem ligação* (veja acima).
- Nada do que você faz é enviado a lugar nenhum: os seus projetos ficam no seu navegador e nos arquivos que você salva.
