# Multijogador por troca de arquivos

*[Início](Home_pt) | [Rede](Network_pt) | [Extensões](Extensions_pt)*

---

O PyGameMaker também pode transformar um projeto em um **jogo multijogador por
turnos que troca seu estado por meio de arquivos em uma unidade compartilhada**,
em vez de uma conexão de rede ao vivo. É uma boa opção para uma escola onde a
conexão direta de máquina para máquina do [multijogador LAN](Network_pt) é
bloqueada por um firewall (comum em um perfil de rede gerenciado «Público»), mas
a unidade compartilhada da turma já está aberta para todas as máquinas. Isso é
fornecido pela extensão **Multijogador por troca de arquivos** (veja
[Extensões](Extensions_pt)).

O exemplo incluído **`fichier_1`, «Troca de ficheiros — Jogo do Galo»** é um
exemplo completo e jogável: dois jogadores jogam em turnos alternados, cada
jogada é escrita em um arquivo na unidade compartilhada e lida pela outra
máquina. Aperte **Testar Jogo** nas duas máquinas, depois **H** para hospedar em
uma e **J** para entrar na outra.

Suportado hoje: a exportação para **desktop** (pygame), como host ou como
cliente, e a exportação **Kivy/Android**, também como host ou como cliente (a
sessão é só leitura e escrita de arquivos, então um telefone pode fazer as duas
coisas). Duas coisas continuam só no desktop em um telefone: a tela da sala de
espera (`show_lobby` é ignorado) e `folder="auto"` (informe a pasta na ação).
Veja «Por que não todas as exportações» mais abaixo para HTML5 e para o que
limita um telefone.

---

## Em que é diferente do multijogador LAN

O [multijogador LAN](Network_pt) consulta uma conexão de socket ao vivo cerca de
60 vezes por segundo — perfeito para um avatar compartilhado que se move com
fluidez por uma sala, mas precisa de uma conexão direta entre as máquinas que
algumas redes escolares bloqueiam totalmente.

O multijogador por troca de arquivos, em vez disso, lê e escreve arquivos
pequenos em uma unidade de rede compartilhada — a mesma unidade que as duas
máquinas já usam para seus próprios arquivos, que quase sempre fica aberta mesmo
quando as conexões diretas ponto a ponto não ficam. Ele procura uma nova jogada
mais ou menos uma vez por segundo, não uma vez por quadro, porque uma leitura ou
escrita real em uma unidade de rede pode levar de alguns milissegundos a muito
mais, dependendo do servidor da escola — um movimento fluido e contínuo não é
possível assim, só um jogo **por turnos**: um quiz, o jogo da velha, a batalha
naval, um jogo de negociação — qualquer coisa em que um jogador age e depois
espera os outros.

**Use o multijogador LAN quando** quiser avatares se movendo ao vivo. **Use o
multijogador por troca de arquivos quando** turnos bastarem e você precisar
contornar um firewall da escola.

---

## De onde vem a ideia

Trocar o estado de um jogo por meio de arquivos, em vez de uma conexão ao vivo,
não é uma ideia nova — era assim que funcionava todo um gênero de jogos
multijogador antes que as conexões permanentes à internet fossem comuns:

- **Os jogos por correspondência (e depois por e-mail)**, que vêm de décadas
  atrás, são a verdadeira origem: um «juiz» humano ou de computador recolhia a
  jogada que cada jogador mandava pelo correio, processava todas juntas e
  devolvia os resultados. Ninguém precisava estar on-line — nem mesmo acordado —
  ao mesmo tempo.
- **VGA Planets** (1992) e **Stars!** (1995), dois jogos clássicos de estratégia
  para DOS/Windows, automatizaram exatamente esse processo: o turno de cada
  jogador gerava um arquivo pequeno, um programa «host» juntava os arquivos de
  todos em um resultado para o turno seguinte, e os jogadores trocavam os
  arquivos em disquete, por modem ou mais tarde por e-mail — o arquivo *era* o
  protocolo inteiro.
- Os jogos «door» das BBS por linha discada, como *Trade Wars 2002* e *Legend of
  the Red Dragon*, usavam uma ideia parecida — o turno de cada jogador era
  gravado e lido mais tarde por quem precisasse, quando fosse, em vez de todos
  precisarem estar conectados ao mesmo tempo.

O multijogador por troca de arquivos traz essa mesma ideia para uma unidade
compartilhada da turma, com os jogos dos dois jogadores já rodando ao mesmo
tempo: **a jogada de cada jogador é o seu próprio arquivo, e dois jogadores
nunca escrevem o mesmo arquivo** — então nunca há uma corrida com que se
preocupar, a mesma proteção que os jogos por correspondência tinham de graça
porque se lia sempre uma carta de cada vez.

---

## Como funciona

- Um jogador chama **Alojar um jogo (troca de ficheiros)**, indicando uma pasta
  compartilhada que as duas máquinas alcançam. Essa máquina vira o **host** e o
  árbitro do jogo (`global.player_id` passa a ser `0`).
- Os outros jogadores chamam **Entrar num jogo (troca de ficheiros)** com a
  mesma pasta. Se o host não puder ser alcançado, **o jogo continua com um só
  jogador**, a mesma promessa do [multijogador LAN](Network_pt).
  `global.player_id` é atribuído pelo host (`1`, `2`, ...).
- A cada rodada, cada jogador escreve sua jogada no próprio arquivo e chama
  **Terminar a vez (troca de ficheiros)** — até um jogador que passa sem nada
  preparado precisa chamá-la, para que a rodada se resolva logo em vez de esperar
  o prazo inteiro. Assim que o host tem a jogada de cada jogador esperado (ou o
  prazo acaba), ele publica o novo estado do jogo para todos lerem.
- A identidade do jogador e o estado da rodada sempre podem ser lidos como
  variáveis globais: `global.is_host`, `global.player_id`, `global.player_count`,
  `global.round_number` (começa em **1**, não em 0), `global.turn_ready`,
  `global.waiting_for_players`.
- Uma variável compartilhada definida com **Definir variável partilhada (troca
  de ficheiros)** pode ser lida *em todo lugar* como `global.<name>` — mas só
  quando o host publica a rodada seguinte, não na hora como no [multijogador
  LAN](Network_pt). A sua própria mudança também não aparece antes na sua tela.
  **Uma variável compartilhada não definida vale `0`**, não um texto vazio —
  verifique `global.<name> != 0` para perguntar «ela já foi definida?».

---

## As ações

| Ação | O que faz |
|------|-----------|
| **Alojar um jogo (troca de ficheiros)** | Virar o host; criar ou assumir a pasta compartilhada do jogo. |
| **Entrar num jogo (troca de ficheiros)** | Conectar-se à pasta compartilhada de um host. |
| **Sair do jogo (troca de ficheiros)** | Parar de jogar; não mexe nos arquivos dos outros jogadores. |
| **Definir variável partilhada (troca de ficheiros)** | Preparar uma variável para publicar com a sua próxima vez. |
| **Ler variável partilhada (troca de ficheiros)** | Copiar uma variável compartilhada para uma variável global (para um cálculo). |
| **Terminar a vez (troca de ficheiros)** | Entregar como a sua jogada tudo o que foi preparado nesta rodada. |
| **Enviar mensagem de rede (troca de ficheiros)** | Anexar um pequeno evento próprio à sua próxima vez. |

Cada parâmetro está na [Referência completa de ações](Full-Action-Reference_pt).

## Os eventos

| Evento | Dispara quando |
|--------|----------------|
| **Sessão por arquivos iniciada** *(File Session Started)* | Um cliente termina de se conectar à pasta compartilhada do host. |
| **Jogador entrou (arquivos)** *(Player Joined (Files))* | O pedido de um novo jogador é aceito. `global.network_sender` / `global.network_player_name` o identificam. |
| **Rodada encerrada** *(Round Resolved)* | O host publicou o estado de uma nova rodada e esta máquina o leu. |
| **Jogador pulou a rodada** *(Player Skipped Round)* | A vez de um jogador não foi entregue antes do fim do tempo de espera da rodada. |
| **Mensagem de rede (troca de arquivos)** *(Network Message (File Exchange))* | Chega um **Enviar mensagem de rede (troca de ficheiros)** — `global.network_event` / `global.network_data` / `global.network_sender`. |
| **Sessão por arquivos perdida** *(File Session Lost)* | A pasta compartilhada ficou ilegível (unidade desconectada, permissões alteradas). |

Os nomes entre parênteses são os da lista de eventos do editor de objetos; os nomes em português, os do bloco de evento do Blockly.

---

## Uma vez mínima de jogo da velha (rodadas decididas pelo host)

Em um objeto que controla a sala:

- **Criar:** `Alojar um jogo (troca de ficheiros)` com a pasta compartilhada, se
  esta for a máquina do professor, senão `Entrar num jogo (troca de ficheiros)`
  com a mesma pasta — depois registre `my_mark` («X» para o host, «O» para quem
  entrou) uma vez, ali mesmo.
- No clique em uma casa, só se for a vez deste jogador: `Definir variável
  partilhada (troca de ficheiros)` guardando a casa escolhida como `my_mark`,
  depois `Terminar a vez (troca de ficheiros)`.
- Em cada rodada em que *não* for a sua vez, chame também `Terminar a vez (troca
  de ficheiros)` sem nada preparado — um «passo» — para a rodada avançar logo em
  vez de esperar o prazo inteiro.
- **Rodada encerrada:** redesenhe o tabuleiro a partir das variáveis
  compartilhadas publicadas (lembrando a verificação `!= 0` acima para as casas
  vazias) e verifique se alguém venceu.

O exemplo incluído **`examples/fichier_1`** («Troca de ficheiros — Jogo do
Galo») mostra isso por inteiro, com a verificação da vitória.

---

## Por que não todas as exportações

**HTML5** — uma página do navegador não consegue escrever em um caminho
qualquer de uma unidade compartilhada sem permissões extras que um laboratório
de informática da escola dificilmente terá concedido, então esta extensão nem
tenta lá.

**Kivy/Android** — o código roda lá, mas escrever em uma pasta de rede a partir
de um aplicativo de telefone ou tablet esbarra nas restrições de armazenamento
de hoje: o aplicativo só pode usar pastas próprias ou que lhe foram concedidas,
e uma pasta do Dropbox ou da escola que o seu desktop vê geralmente não é
visível para ele. Além disso, um dispositivo móvel muitas vezes nem está na
mesma rede local da unidade compartilhada. Ainda não foi testado em um
dispositivo real.

Veja a nota «Suportado hoje» da página [Rede](Network_pt) para a mesma história
com o multijogador LAN.

---

## Notas e limites

- **Uma unidade de rede compartilhada em que as duas máquinas já podem
  escrever** — sem internet, sem servidor, sem porta para abrir, mas essa
  unidade precisa ser alcançável e gravável de verdade pelas duas máquinas.
- **Só por turnos.** Com esta extensão não dá para mover nada com fluidez —
  para isso existe o [multijogador LAN](Network_pt).
- **O host decide.** Se as jogadas de dois jogadores realmente entrarem em
  conflito (escolher a mesma casa, por exemplo), a lógica do jogo do host decide
  — a mesma regra de «vence a primeira jogada válida» que um jogo comum por
  turnos no mesmo computador usaria.
- Se a extensão Multijogador por troca de arquivos estiver **desativada**,
  essas ações e eventos simplesmente não fazem nada — veja
  [Extensões](Extensions_pt).

---

## Veja também

- [Rede](Network_pt) — o irmão com conexão ao vivo, para jogos que precisam de
  movimento fluido em tempo real
- [Extensões](Extensions_pt) — como o multijogador por troca de arquivos é
  distribuído e como desligá-lo
- [Referência completa de ações](Full-Action-Reference_pt) — cada ação e cada
  parâmetro
- [Referência de eventos](Event-Reference_pt) — os eventos da troca de arquivos no contexto
