# PyGameMaker IDE

> **Select your language / Choisissez votre langue / Wählen Sie Ihre Sprache:**
>
> [English](Home) | [Français](Home_fr) | [Deutsch](Home_de) | [Italiano](Home_it) | [Español](Home_es) | [Português](Home_pt) | [Slovenščina](Home_sl) | [Українська](Home_uk) | [Русский](Home_ru)

---

**Um ambiente de desenvolvimento de jogos visual inspirado no GameMaker 7.0**

PyGameMaker é uma IDE de código aberto que torna a criação de jogos 2D acessível através de programação visual baseada em blocos (Google Blockly) e um sistema de eventos-ações. Crie jogos sem conhecimentos profundos de programação e depois exporte-os para Windows, Linux, HTML5 ou plataformas móveis.

![O IDE PyGameMaker com um projeto de plataformas aberto — árvore de recursos preenchida à esquerda, painel de propriedades à direita](images/ide-main-window.png)

---

## Escolha Seu Nível

PyGameMaker usa **predefinições** para controlar quais eventos e ações estão disponíveis. Isso ajuda iniciantes a focar nas funcionalidades essenciais enquanto permite que usuários experientes acessem o conjunto completo de ferramentas.

| Predefinição | Ideal Para | Funcionalidades |
|--------------|------------|-----------------|
| [**Iniciante**](Beginner-Preset_pt) | Novos em desenvolvimento de jogos | O essencial — movimento, colisões, pontuação, salas |
| [**Intermediário**](Intermediate-Preset_pt) | Alguma experiência | Adiciona vidas, saúde, som, alarmes, desenho |
| **Avançado (Completo)** | Usuários experientes | Tudo — os 37 eventos e 109 ações |

**Novos usuários:** Comece com a [Predefinição Iniciante](Beginner-Preset_pt) para aprender os fundamentos sem se sentir sobrecarregado.

Veja o [Guia de Predefinições](Preset-Guide_pt) para uma visão completa do sistema de predefinições.

---

## Funcionalidades em Destaque

| Funcionalidade | Descrição |
|----------------|-----------|
| **Programação Visual** | Codificação arrastar e soltar com Google Blockly 12.x |
| **Sistema Eventos-Ações** | Lógica baseada em eventos compatível com GameMaker 7.0 |
| **Predefinições por Nível** | Conjuntos de funcionalidades Iniciante, Intermediário e Avançado |
| **Vista 2.5D / Primeira pessoa** | Renderização raycast opcional no estilo Doom/Wolfenstein — veja [Vista 3D](3D-View_pt) |
| **Simulador de micro:bit** | Uma BBC micro:bit simulada no seu jogo — tela de LEDs, botões, sensores, som e rádio — veja [micro:bit](Microbit_pt) |
| **Multijogador LAN** | Hospede ou entre em um jogo na rede local, variáveis compartilhadas e avatares em rede — veja [Rede](Network_pt) |
| **Multijogador por troca de arquivos** | Multijogador por turnos por meio de uma unidade compartilhada — funciona mesmo quando um firewall escolar bloqueia as conexões diretas, veja [Multijogador por troca de arquivos](FileExchange_pt) |
| **Exportação Multi-Plataforma** | Windows EXE, app macOS, HTML5, Linux, Kivy (móvel/desktop) |
| **Gestão de Recursos** | Sprites, sons, fundos, fontes e salas |
| **Interface Multilingue** | Inglês, Francês, Alemão, Italiano, Espanhol, Português, Esloveno, Ucraniano, Russo |
| **Extensível** | Sistema de [extensões](Extensions_pt) e plugins para ações e renderizadores personalizados |

---

## Primeiros Passos

### Requisitos do Sistema

- **Python** 3.10 ou superior
- **Sistema Operacional:** Windows, Linux ou macOS

### Instalação

1. Clone o repositório:
   ```bash
   git clone https://github.com/Gabe1290/pythongm.git
   cd pythongm
   ```

2. Crie um ambiente virtual (recomendado):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # ou
   venv\Scripts\activate     # Windows
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Execute o PyGameMaker:
   ```bash
   python main.py
   ```

---

## Conceitos Fundamentais

### Objetos
Entidades do jogo com sprites, propriedades e comportamentos. Cada objeto pode ter múltiplos eventos com ações associadas.

### Eventos
Gatilhos que executam ações quando condições específicas ocorrem:
- **Criação** - Quando uma instância é criada
- **Passo** - Cada frame (tipicamente 60 FPS)
- **Desenho** - Fase de renderização personalizada
- **Destruição** - Quando uma instância é destruída
- **Keyboard** - Tecla pressionada, solta ou mantida
- **Mouse** - Cliques, movimento, entrada/saída
- **Collision** - Quando instâncias se tocam
- **Alarme** - Temporizadores de contagem regressiva (12 disponíveis)

Veja a [Referência de Eventos](Event-Reference_pt) para documentação completa.

### Ações
Operações realizadas quando eventos são disparados. **109** ações integradas para:
- Movimento e física
- Desenho e sprites
- Pontuação, vidas e saúde
- Som e música
- Gestão de instâncias e salas
- Vista 3D (renderização em primeira pessoa com raycast)
- Rede (multijogador em LAN)
- micro:bit (placa simulada: tela, botões, sensores, som, rádio)

Veja a [Referência Completa de Ações](Full-Action-Reference_pt) para documentação completa.

### Salas
Níveis do jogo onde você posiciona instâncias de objetos, define fundos e a área de jogo.

---

## Programação Visual com Blockly

PyGameMaker integra Google Blockly para programação visual. Os blocos são organizados em categorias:

- **Eventos** - Create, Step, Draw, Keyboard, Mouse
- **Movimento** - Velocidade, direção, posição, gravidade
- **Temporização** - Alarmes e atrasos
- **Desenho** - Formas, texto, sprites
- **Pontuação/Vidas/Saúde** - Rastreamento do estado do jogo
- **Instância** - Criar e destruir objetos
- **Sala** - Navegação e gestão
- **Valores** - Variáveis e expressões
- **Som** - Reprodução de áudio
- **Saída** - Debug e exibição

---

## Opções de Exportação

### Windows EXE
Executáveis Windows independentes usando PyInstaller. Nenhum Python necessário na máquina de destino.

### App macOS
Pacotes `.app` nativos para macOS via PyInstaller.

### HTML5
Jogos web de arquivo único que funcionam em qualquer navegador moderno. Comprimidos com gzip para carregamento rápido.

### Linux
Executáveis Linux nativos para ambientes Python 3.10+.

### Kivy
Aplicações multiplataforma para móvel (iOS/Android) e desktop via Buildozer.

---

## Estrutura do Projeto

```
nome_projeto/
├── project.json      # Configuração do projeto
├── backgrounds/      # Imagens de fundo e metadados
├── data/             # Arquivos de dados personalizados
├── fonts/            # Definições de fontes
├── objects/          # Definições de objetos (JSON)
├── rooms/            # Layouts de salas (JSON)
├── scripts/          # Scripts personalizados
├── sounds/           # Arquivos de áudio e metadados
├── sprites/          # Imagens de sprites e metadados
└── thumbnails/       # Miniaturas de recursos geradas
```

---

## Conteúdo da Wiki

### Predefinições e Referência
- [Guia de Predefinições](Preset-Guide_pt) - Visão geral do sistema de predefinições
- [Predefinição Iniciante](Beginner-Preset_pt) - Funcionalidades essenciais para novos usuários
- [Predefinição Intermediário](Intermediate-Preset_pt) - Funcionalidades adicionais
- [Referência de Eventos](Event-Reference_pt) - Documentação completa de eventos
- [Referência de Ações](Full-Action-Reference_pt) - Documentação completa de ações

### Funcionalidades Avançadas
- [Vista 3D](3D-View_pt) - Renderização em primeira pessoa no estilo Doom (raycast)
- [Rede](Network_pt) - Multijogador LAN: hospedar/entrar, variáveis compartilhadas, avatares em rede
- [micro:bit](Microbit_pt) - Uma BBC micro:bit simulada: tela de LEDs, botões, sensores, som, rádio
- [Multijogador por troca de arquivos](FileExchange_pt) - Multijogador por turnos por meio de uma unidade compartilhada, compatível com firewall
- [Extensões](Extensions_pt) - Ações e renderizadores adicionais (como a Vista 3D, a Rede, o File Exchange Multiplayer e o micro:bit são distribuídos)

### Guias
- [Editor web](Web-Editor_pt) - PyGameMaker em um navegador web, nada para instalar (níveis Junior e Iniciante): **[gabe1290.github.io/pythongm](https://gabe1290.github.io/pythongm/)**
- [Labirinto 3, nível a nível](Course-maze-3_pt) e [Labirinto 3 com Blockly](Course-maze-3-blockly_pt) - Um curso de sete lições sobre o exemplo «Labirinto — Nível 3» (as lições existem em inglês e em francês)
- [Edição Junior: ficha do aluno](Junior-Student-Handout_pt) e [guia do professor](Junior-Teacher-Guide_pt) - Usar a edição Junior simplificada com alunos de 8 a 9 anos
- [Lição Junior: Meu primeiro labirinto](Junior-Maze-Lesson-Student_pt) e [guia do professor](Junior-Maze-Lesson-Teacher_pt) - Uma lição de 90 minutos que termina com um jogo exportado num único arquivo HTML
- [Lição Junior: Labirinto do tesouro](Junior-Treasure-Lesson-Student_pt) e [guia do professor](Junior-Treasure-Lesson-Teacher_pt) - Uma segunda lição de labirinto de 90 minutos: portas, chaves, gemas e bombas, exportada num único arquivo HTML
- [Editor de Objetos](Editor_Objetos_pt) - Trabalhar com objetos do jogo
- [Editor de Salas](Editor_Salas_pt) - Projetar níveis
- [Editor de Sprites](Sprite-Editor_pt) - Desenhar e animar sprites
- [Editor de Código](Code-Editor_pt) - Escrever (e gerar) Python real para um objeto
- [Eventos e Ações](Eventos_e_Acoes_pt) - Referência de lógica do jogo
- [Programação Visual](Programacao_Visual_pt) - Usar blocos Blockly
- [Gestor de Recursos](Asset-Manager_pt) - Rastreio de utilização, Lixo, e procura de ficheiros não utilizados/órfãos
- [Exportar Jogos](Exportar_Jogos_pt) - Compilar para diferentes plataformas
- [Atalhos de Teclado](Keyboard-Shortcuts_pt) - Referência dos atalhos do editor
- [Resolução de Problemas](Troubleshooting_pt) - Problemas comuns e onde procurar
- [FAQ](FAQ_pt) - Perguntas frequentes

### Tutoriais
- [**Tutoriais**](Tutorials_pt) - Todos os tutoriais em um só lugar
- [Primeiros Passos](Comecar_pt) - Primeiros passos com PyGameMaker
- [Crie Seu Primeiro Jogo](Primeiro_Jogo_pt) - Tutorial passo a passo
- [Tutorial Pong](Tutorial-Pong_pt) - Crie um jogo Pong clássico para dois jogadores
- [Tutorial Breakout](Tutorial-Breakout_pt) - Crie um jogo Breakout clássico
- [Tutorial Sokoban](Tutorial-Sokoban_pt) - Crie um jogo de puzzle de empurrar caixas
- [Tutorial Labirinto](Tutorial-Maze_pt) - Navegue pelos corredores até a saída
- [Tutorial Platformer](Tutorial-Platformer_pt) - Corra, pule e colete moedas
- [Tutorial Pouso Lunar](Tutorial-LunarLander_pt) - Pouse uma nave na lua
- [Introdução à Criação de Jogos](Getting-Started-Breakout_pt) - Tutorial completo para iniciantes

### Onde encontro...?

A documentação do PyGameMaker está dividida em três lugares, cada um adequado a um tipo de pergunta diferente:

| Se você quer... | Consulte aqui |
|---|---|
| Aprofundar um conceito ou funcionalidade (editores, eventos, ações, exportação) | **Este wiki** |
| Seguir uma lição guiada, clique a clique, dentro do aplicativo | O painel **Tutoriais** do IDE (`Ajuda > Tutoriais`) — um currículo de 9 lições, do primeiro projeto até um jogo completo com vitória/derrota |
| Entender um projeto de exemplo específico (`examples/`) incluído com o PyGameMaker | O **guia** próprio desse exemplo — clique em **📖 Sample guides** na aba de Boas-vindas *(botão ainda não traduzido para o português — ver `TODO.md`)*; cada exemplo inclui um `README.md` (traduzido por idioma) escrito especificamente para ele |

---

## Contribuir

Relatórios de bugs, solicitações de funcionalidades e pull requests
são bem-vindos no [issue tracker](https://github.com/Gabe1290/pythongm/issues).

---

## Licença

O código-fonte do PyGameMaker é licenciado sob a **Licença MIT**.  Esta documentação é licenciada sob **CC BY 4.0**.

Gabriel Thullen, 2025-2026

---

## Links

- [Repositório GitHub](https://github.com/Gabe1290/pythongm)
- [Rastreador de Issues](https://github.com/Gabe1290/pythongm/issues)
- [Lançamentos](https://github.com/Gabe1290/pythongm/releases)
