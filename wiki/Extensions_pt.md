# Extensões

*[Início](Home_pt) | [Vista 3D](3D-View_pt) | [Rede](Network_pt) | [micro:bit](Microbit_pt) | [Multijogador por troca de arquivos](FileExchange_pt) | [Referência completa de ações](Full-Action-Reference_pt)*

---

Uma **extensão** é um complemento autônomo que adiciona capacidades ao PyGameMaker
sem modificar o motor base. Uma extensão pode contribuir:

- novas **ações** (aparecem no seletor de ações como qualquer ação integrada),
- uma nova forma de **desenhar uma sala** (um renderizador personalizado), e
- o **código de exportação** correspondente, para que os jogos que a usam continuem
  exportando para HTML5 e Kivy/Android.

A extensão integrada **2.5D Raycast** (a função [Vista 3D](3D-View_pt)) é o exemplo de
referência: adiciona quatro ações "Vista 3D" e um renderizador em primeira pessoa, e
exporta para os três destinos.

A extensão integrada **LAN Multiplayer** (a função [Rede](Network_pt)) é uma segunda, maior: ela adiciona 15 ações de «Rede» e seis eventos, e coloca um jogo em rede pela rede local a partir da exportação para desktop (como anfitrião ou cliente) e da exportação HTML5 (como cliente).

A extensão **File Exchange Multiplayer** (a função [Multijogador por troca de arquivos](FileExchange_pt)) é uma irmã por turnos do LAN Multiplayer: ela adiciona 7 ações de «Rede» e seis eventos, e troca o estado do jogo por arquivos em uma unidade compartilhada em vez de uma conexão ao vivo, para uma sala de aula em que um firewall bloqueia as conexões diretas do LAN Multiplayer. Exportação para desktop e Kivy/Android — veja a seção «Por que não todas as exportações» da própria página.

A extensão integrada **micro:bit** (a função [micro:bit](Microbit_pt)) coloca uma BBC micro:bit simulada na janela do jogo: 16 ações, 24 eventos, uma placa desenhada com botões clicáveis e uma faixa de sensores, som e rádio. Ela já vem incluída, mas é ligada por projeto (**Configurações do Projeto → Extensões**) e funciona em «Testar Jogo» e nas exportações para desktop, HTML5 e Android (Kivy).

---

## Ativar e desativar

As extensões são entregues **ativadas**. Você pode desativar uma (ou ativar uma que é
entregue desativada) sem editar código, através da chave `extensions` na sua
configuração — um mapa `nome da pasta → ativado/desativado`:

```json
"extensions": { "raycast_2_5d": false }
```

Uma entrada **ausente** significa "usar o valor padrão da extensão", então nada nunca
desaparece porque uma chave estava faltando. As mudanças têm efeito na próxima
inicialização (as ações se registram na inicialização).

Com a extensão 2.5D Raycast desativada, uma sala que ativa a vista em primeira pessoa
simplesmente renderiza de cima.

---

## Quando um projeto precisa de uma extensão

Como uma extensão pode ser desativada, o PyGameMaker ajuda você a evitar surpresas:

- **Ao carregar**, se um projeto usa ações de uma extensão atualmente desativada, o
  IDE mostra um aviso que nomeia a extensão e as funções afetadas (para que um jogo 3D
  não renderize de cima silenciosamente).
- **Ao salvar**, o projeto registra as extensões das quais suas ações dependem em
  `project.json` (uma lista `requires_extensions`) — uma nota duradoura que qualquer
  pessoa com quem você compartilhe o projeto pode ver. Um projeto que não usa ações de
  extensões simplesmente omite o campo.

---

## Que ações de extensão aparecem na caixa de ferramentas

Uma extensão estar ativada (ver acima) decide se as suas ações existem. Uma **segunda** configuração, por projeto, decide se elas aparecem na caixa de ferramentas do Blockly *deste* projeto e nos menus «Adicionar Ação» / «Adicionar Evento»: **Arquivo → Configurações do Projeto → Extensões**, uma caixa de seleção por extensão ativada.

- Um projeto que **já usa** as ações de uma extensão mostra a caixa dela marcada e bloqueada — o projeto depende dela, por isso a opção de desligá-la não é oferecida. Ao passar o mouse (ou no rótulo) é possível ver quantas ações dependem dela.
- Marcar uma extensão que ainda não usou deixa as suas ações disponíveis para arrastar, sem precisar usar uma manualmente antes.
- Isso se soma ao preset de blocos (Iniciante, Intermediário, …) do projeto — as ações de uma extensão ativa aparecem em **todos** os presets, também no Iniciante, porque o preset não conhece essa extensão e não tem opinião sobre ela.

A mudança vale de imediato nos editores já abertos — sem reiniciar (ao contrário do interruptor global acima, que precisa de reinício porque as ações são registradas na inicialização).

---

## Extensões e plugins

Ambos adicionam ações; diferem apenas no empacotamento:

| | Plugin | Extensão |
|---|--------|-----------|
| Forma | um único arquivo `.py` em `plugins/` | uma pasta em `extensions/` com um manifesto |
| Ideal para | um pequeno conjunto de ações | uma função que abrange vários arquivos e/ou que desenha/exporta |
| Exemplo | as ações **Audio** (`plugins/audio_actions.py`) | **2.5D Raycast** (`extensions/raycast_2_5d/`) |

---

## Como é uma pasta de extensão

Para os curiosos (e para quem escreve uma), uma extensão é uma pasta legível:

```
extensions/raycast_2_5d/
├── extension.json     # manifesto: nome, versão, ativado, provides_actions
├── actions.py         # os esquemas de ações (mostrados no seletor)
├── handlers.py        # o que as ações fazem em execução
├── renderer.py        # o renderizador de sala personalizado (o raycaster)
├── state.py           # o estado por sala (no espaço de nomes da sala)
├── hud.py             # os geradores de geometria de minimapa / barra DOOM
├── export_html5.js    # o port HTML5, injetado na exportação web
├── export_kivy.py     # o port Kivy, injetado na exportação móvel/computador
└── README.md          # como tudo se encaixa
```

A lista `provides_actions` do manifesto é o que permite ao IDE nomear a extensão exata
quando um projeto precisa de uma desativada.

---

## Veja também

- [Vista 3D](3D-View_pt) — a função que a extensão integrada fornece
- [Rede](Network_pt) — a função que a extensão LAN Multiplayer fornece
- [micro:bit](Microbit_pt) — a função que a extensão micro:bit fornece
- [Multijogador por troca de arquivos](FileExchange_pt) — a função que a extensão File Exchange Multiplayer fornece
- [Referência completa de ações](Full-Action-Reference_pt) — as ações de extensão também aparecem aqui
- [Exportar jogos](Exportar_Jogos_pt) — as funções de extensão são transferidas para as exportações
