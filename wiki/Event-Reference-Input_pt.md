# Eventos de Entrada

*[Início](Home_pt) | [Referência de Eventos](Event-Reference_pt) | [Referência completa de ações](Full-Action-Reference_pt)*

### Teclado (Contínuo)
| Propriedade | Valor |
|-------------|-------|
| **Nome** | `keyboard` |
| **Ícone** | ⌨️ |
| **Categoria** | Entrada |
| **Preset** | Iniciante |

**Descrição:** Dispara continuamente enquanto uma tecla está pressionada.

**Ideal para:** Movimento suave e contínuo

**Teclas Suportadas:**
- Teclas de seta (cima, baixo, esquerda, direita)
- Letras (A-Z)
- Números (0-9)
- Espaço, Enter, Escape
- Teclas de função (F1-F12)
- Teclas modificadoras (Shift, Ctrl, Alt)

---

### Pressionar Teclado
| Propriedade | Valor |
|-------------|-------|
| **Nome** | `keyboard_press` |
| **Ícone** | 🔘 |
| **Categoria** | Entrada |
| **Preset** | Intermediário |

**Descrição:** Dispara uma vez quando uma tecla é pressionada pela primeira vez.

**Ideal para:** Ações únicas (pular, atirar, selecionar no menu)

**Diferença do Teclado:** Só dispara uma vez por pressionamento, não enquanto mantido.

---

### Soltar Teclado
| Propriedade | Valor |
|-------------|-------|
| **Nome** | `keyboard_release` |
| **Ícone** | ⬆️ |
| **Categoria** | Entrada |
| **Preset** | Completo (Edição Desenvolvimento) |

**Descrição:** Dispara uma vez quando uma tecla é solta.

**Usos comuns:**
- Parar movimento quando tecla é solta
- Terminar ataques carregados
- Alternar estados

---

### Teclado (Nenhuma tecla)
| Propriedade | Valor |
|-------------|-------|
| **Nome** | `keyboard_no_key` |
| **Ícone** | ⌨️ |
| **Categoria** | Entrada |
| **Preset** | Iniciante |

**Descrição:** Dispara a cada quadro enquanto **nenhuma** tecla está sendo mantida.

**Quando dispara:** A cada quadro em que o teclado está inativo, *antes* do evento Step.

**Usos comuns:**
- Parar o movimento quando o jogador solta todas as teclas (jogos de grade/labirintos)
- Animações em repouso

---

### Mouse
| Propriedade | Valor |
|-------------|-------|
| **Nome** | `mouse` |
| **Ícone** | 🖱️ |
| **Categoria** | Entrada |
| **Preset** | Completo (Edição Desenvolvimento) |

**Descrição:** Eventos de botão do mouse e movimento.

**Tipos de Eventos:**

| Tipo | Descrição |
|------|-----------|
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

---

## Outras Categorias de Eventos

- [Eventos de Objeto](Event-Reference-Object_pt) - Create, Step, Destroy
- [Eventos de Colisão](Event-Reference-Collision_pt) - Colisões de objetos
- [Eventos de Tempo](Event-Reference-Timing_pt) - Alarmes, Variantes de Step
- [Eventos de Desenho](Event-Reference-Drawing_pt) - Renderização personalizada
- [Eventos de Sala](Event-Reference-Room_pt) - Transições de sala
- [Eventos de Jogo](Event-Reference-Game_pt) - Início/Fim do jogo
- [Outros Eventos](Event-Reference-Other_pt) - Limites, Vidas, Saúde

[← Voltar à Referência de Eventos](Event-Reference_pt)
