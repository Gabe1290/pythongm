# Vista 3D (renderização em primeira pessoa com raycast)

*[Início](Home_pt) | [Referência completa de ações](Full-Action-Reference_pt) | [Extensões](Extensions_pt)*

---

O PyGameMaker pode renderizar uma sala como uma **vista 3D em primeira pessoa no
estilo Doom/Wolfenstein** em vez da habitual vista de cima — muros como faixas
verticais, um chão e um teto coloridos ou com textura, um céu panorâmico opcional e
sprites "billboard" para objetos e monstros. A *lógica* do jogo (movimento,
colisões, eventos) não muda; muda apenas **como** a sala é desenhada.

Isso é fornecido pela **extensão 2.5D Raycast** integrada (a função
[Vista 3D](Extensions_pt)), ativada por padrão. Ela exporta para os três destinos —
computador, HTML5 e Kivy/Android — então um jogo em primeira pessoa funciona igual em
todos os lugares.

Os exemplos incluídos **`raycast_1`–`raycast_4`** são jogos completos e jogáveis (um
labirinto simples, um jogo de dois níveis com objetos e um monstro, uma variante com
saúde e kits médicos e uma demonstração de barra de status no estilo DOOM).

---

## Como funciona

- Uma sala se torna em primeira pessoa quando um objeto executa a ação **Ativar vista
  Raycast** (geralmente no seu evento **Criação**). Esse objeto é a **câmera** por padrão —
  sua posição é o ponto de vista e seu `facing_angle` (ângulo de visão) é a direção
  do olhar.
- **Os muros são suas instâncias sólidas.** O renderizador deriva finas *arestas* de
  muro de cada objeto sólido na sala, em uma grade cujo tamanho é o parâmetro
  `cell_size` da ação (32 por padrão — o tamanho que todos os exemplos
  `maze_*`/`raycast_*` usam). Um objeto sólido com sprite de muro texturiza o muro;
  caso contrário, usa-se uma cor `wall_color` uniforme.
- **A câmera gira** ao mudar `facing_angle` (ver **Definir ângulo de visão**) e se
  move com as ações de movimento habituais (ex. `set_direction_speed` com
  `direction = "facing_angle"` para andar para frente).
- **As instâncias não sólidas com sprite** (objetivos, objetos, monstros) são
  desenhadas como **billboards** voltados para a câmera, corretamente ocultados pelos
  muros.

---

## As ações (categoria **Vista 3D**)

| Ação | O que faz |
|------|-----------|
| **Ativar vista Raycast** (`enable_raycast_view`) | Passa a sala atual para a vista em primeira pessoa (ou de volta) e configura a câmera: `camera_object`, `fov`, `render_distance`, `cell_size`, cores e texturas de paredes/chão/teto, uma `sky_texture` opcional, `viewport_height` (uma moldura para a barra DOOM), `wall_height` (altura das paredes e do teto em células, 1,5 por padrão) e `max_step` (o degrau mais alto que se pode subir, em pixels, 12 por padrão). |
| **Definir ângulo de visão** (`set_facing_angle`) | Gira a câmera. Ângulo em graus do GameMaker (0 = direita, 90 = para cima); `relative` soma ao ângulo atual. |
| **Desenhar minimapa** (`draw_minimap`) | Desenha um minimapa das paredes da sala com o norte para cima e uma marca de «você está aqui». É uma ação de HUD — coloque-a num evento **Desenho**. |
| **Definir altura do piso** (`set_floor_height`) | Transforma esta instância num **degrau**: as células da grade cobertas pelo seu sprite passam a ser piso elevado dessa altura (pixels). Coloque-a no evento **Criação** de um objeto não sólido. Texturas opcionais para o topo e os lados. Veja *Escadas e plataformas* abaixo. |
| **Definir altura do teto** (`set_ceiling_height`) | Baixa o **teto** sobre as células cobertas pelo sprite desta instância (uma altura em pixels acima do chão). Coloque-a no evento **Criação** de um objeto não sólido. Textura opcional. Veja *Tetos baixos e saltos sem transição* abaixo. |
| **Definir textura do chão** (`set_floor_texture`) | Dá ao **chão** sob o sprite desta instância uma textura própria, ao nível do chão (um tapete, uma poça, um salão de azulejos). Coloque-a no evento **Criação** de um objeto não sólido. Veja *Texturas do chão por área* abaixo. |
| **Ir para uma sala sem transição** (`go_to_room_seamlessly`) | Muda de sala sem esmaecimento e sem salto visível: a câmera chega à mesma distância de um objeto marcador colocado nas duas salas, mantendo a direção, a velocidade, as teclas mantidas e a altura da vista. Veja *Tetos baixos e saltos sem transição* abaixo. |
| **Definir rotação do sprite** (`set_billboard_rotation`) | Dá a um cartaz várias imagens conforme o ângulo de vista, para que mostre os lados quando você anda à volta dele. |
| **Desenhar HUD DOOM** (`draw_doom_hud`) | Desenha uma barra de estado inferior no estilo DOOM: barra de vida + número, um rosto que reage à vida, pontuação, vidas e um contador de objetivo. Combina com `viewport_height` de `enable_raycast_view`. |

Veja a [Referência completa de ações](Full-Action-Reference-3D-View-Actions_pt) para
todos os parâmetros.

---

## Um controlador mínimo em primeira pessoa

No objeto do jogador:

- **Criação:** `Ativar vista Raycast` (deixe `camera_object` vazio para que o jogador
  *seja* a câmera).
- **Teclado Esquerda / Direita:** `Definir ângulo de visão` com `relative` ativado
  (por exemplo ±3°).
- **Teclado Cima:** `Definir direção e velocidade` com `direction = facing_angle` e
  uma velocidade pequena para andar para a frente.

Construa a sala com objetos-muro sólidos numa grade de 32 pixels, exatamente como os
exemplos `maze_*` — o raycaster transforma essas paredes nos corredores 3D.

---

## Escadas e plataformas

Um **degrau** é um objeto comum que *não é sólido*, com **Definir altura do piso** no
seu evento **Criação** (`height` em pixels). Cada célula da grade coberta pelo seu
sprite passa a ser piso elevado; coloque os degraus na grade como as paredes — um
objeto por altura é o jeito mais simples (`obj_step_8`, `obj_step_16`, …).

- **Subir:** tudo o que se move (o jogador, os monstros) pode subir um degrau de no
  máximo **Degrau máximo** pixels (em Ativar vista Raycast, 12 por padrão); um degrau
  mais alto o detém como uma parede, e ele desliza ao longo dela. **Descer** é sempre
  permitido. A vista sobe e desce suavemente.
- **Espaço acima da cabeça:** aumente **Altura das paredes** (por exemplo `3`) — no
  valor padrão 1,5 só cabem 20 px de piso sob o teto (pisos mais altos são limitados).
- **Duas variáveis em cada instância que se move:** `raycast_step_blocked` (1 num
  quadro em que um degrau era alto demais — um degrau recusado não dispara nenhum
  evento, então um monstro pode verificá-lo com *Testar variável* em **Fim do passo**
  para dar meia-volta) e `raycast_floor_z` (a altura do piso sob ela).
- Objetos e monstros ficam sobre o piso da sua célula, e os degraus escondem o que
  está atrás deles. O minimapa sombreia as células elevadas conforme a altura.

O exemplo **raycast_5** (*2.5 D — Level 5*) é um pequeno nível construído em volta de
escadas. As escadas funcionam nas exportações para desktop, HTML5 e Kivy
(Android/iOS).

---

## Texturas do chão por área

**Textura do chão** em Ativar vista Raycast cobre o chão inteiro. Para dar a uma parte
outro aspecto **ao nível do chão**, crie um objeto *não sólido* com **Definir textura
do chão** no seu evento **Criação** (`texture`: um sprite). Cada célula coberta pelo
seu sprite usa esse sprite no lugar — coloque esses objetos na grade como as paredes.
Onde dois se sobrepõem, vence o colocado por último. São planos: anda-se sobre eles,
não escondem nada e nunca são desenhados como sprites.

Uma célula elevada (um degrau) mantém a sua própria **Textura superior** (vazia = a
textura do chão da sala), não a área sob ela. Funciona nas exportações para desktop,
HTML5 e Kivy (Android/iOS).

---

## Tetos baixos e saltos sem transição

A vista 2.5D não consegue pôr um piso por cima de outro, por isso dois truques dos
jogos da época do Doom escondem esse limite.

**Um teto baixo.** **Definir altura do teto** (`height` em pixels acima do chão, uma
textura opcional) no evento **Criação** de um objeto não sólido baixa o teto sobre
cada célula coberta pelo seu sprite: um túnel, um nicho, uma passagem. Onde começa um
teto mais baixo vê-se uma **verga** (a textura da parede pendurada), e os cartazes
atrás dela perdem as linhas de cima. Um teto nunca é mais baixo do que o piso da
célula mais o olho mais 4 px, por isso em cada célula dá para ficar de pé; a vista
baixa para caber quando você entra num túnel baixo. Cada instância que se move lê
`raycast_ceiling_z` (o teto sobre ela) ao lado de `raycast_floor_z`.

**Um salto sem transição.** **Ir para uma sala sem transição** recebe uma `room` e um
objeto `marker`. Coloque uma instância do marcador em **cada** sala, no mesmo ponto da
geometria que as duas salas compartilham. A câmera chega à outra sala à mesma distância
do marcador, olhando na mesma direção, à mesma velocidade, com as mesmas teclas
mantidas e a mesma altura de vista; nenhum quadro é desenhado no início próprio da
nova sala, e não há esmaecimento nem pausa. Duas salas construídas para coincidir em
volta de um cruzamento parecem então um só lugar — «debaixo da plataforma» pode ser
uma segunda sala. Dispare a ação a partir de uma colisão com um objeto portão
invisível, e mantenha cada portão longe do ponto onde a *outra* sala faz você chegar.
Se faltar a sala ou um marcador, a ação vira uma troca de sala normal.

O exemplo **raycast_6** (*2.5 D — Level 6*) usa os dois. Os tetos baixos e o salto sem
transição funcionam nas exportações para desktop, HTML5 e Kivy (Android/iOS).

---

## Notas e limites

- As ações de HUD (`draw_minimap`, `draw_doom_hud` e as habituais
  `draw_score` / `draw_lives` / `draw_text`) são desenhadas **por cima** da imagem em
  primeira pessoa, em coordenadas de tela.
- Paredes e degraus são reconstruídos a cada quadro, por isso uma parede ou um degrau
  criado ou destruído durante o jogo (uma porta, uma ponte) aparece imediatamente.
- Há uma só altura de teto por sala (Altura das paredes), não dá para olhar para cima
  ou para baixo, não há pulos nem rampas inclinadas — construa rampas com degraus
  pequenos.
- Se a extensão 2.5D Raycast estiver **desativada**, uma sala que ativa a vista é
  simplesmente desenhada vista de cima e o IDE avisa você ao carregar — veja
  [Extensões](Extensions_pt).

---

## Veja também

- [Extensões](Extensions_pt) — como a Vista 3D é entregue e como desativá-la
- [Referência completa de ações](Full-Action-Reference-3D-View-Actions_pt) — todas as ações da Vista 3D em detalhe
- [Editor de salas](Editor_Salas_pt) — posicionar os objetos-muro a partir dos quais a vista é construída

## Tutoriais

O painel de tutoriais do IDE tem uma série 2.5D de quatro lições: Primeiros passos, Texturas/céu/chão, Objetivos/gemas/monstros e HUD/minimapa (lições 11–14). Ficam ocultas na edição para iniciantes.
