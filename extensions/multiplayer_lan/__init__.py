#!/usr/bin/env python3
"""LAN multiplayer.

v1 (docs/MULTIPLAYER_LAN_PLAN.md, deleted): authoritative-host position sync over
TCP -- "see where the other player is", spectator-only.

v2 Tier A (docs/MULTIPLAYER_LAN_V2_PLAN.md): a shared-variable blackboard,
custom messages, and player identity, so students can actually build
multiplayer games (quizzes, turn-based, draw-together, co-op-lite). Tier B
(networked instances, owned avatars, named input) is still to come.

Hooks used: the generic per-frame hook (runtime/extension_hooks.py's
register_frame_update) -- a client applies inbound state before Step, a
host sends after the frame settles. Also the room-change hook
(register_room_change_hook, M1 docs/FULL_AUDIT_2026-09-07.md) -- migrates
a live session across change_room/restart_current_room instead of it
being orphaned on the room object being left. No room renderer (this
draws nothing; the Phase 6 connect screen will add one).
"""

PLUGIN_NAME = "LAN Multiplayer"

# Labels of its events in the generic Blockly "extension event" drop-down
_EVENT_LABELS = {          # language -> {event: label}; one entry per further language
    "fr": {
        "network_started": "Réseau prêt",
        "player_joined": "Joueur arrivé",
        "player_left": "Joueur parti",
        "network_message": "Message réseau",
        "network_game_started": "Partie en réseau lancée",
        "connection_lost": "Connexion perdue",
    },
    "de": {
        "network_started": "Netzwerk bereit",
        "player_joined": "Spieler beigetreten",
        "player_left": "Spieler gegangen",
        "network_message": "Netzwerknachricht",
        "network_game_started": "Netzwerkspiel gestartet",
        "connection_lost": "Verbindung verloren",
    },
    "es": {
        "network_started": "Red lista",
        "player_joined": "Jugador unido",
        "player_left": "Jugador salido",
        "network_message": "Mensaje de red",
        "network_game_started": "Partida en red iniciada",
        "connection_lost": "Conexión perdida",
    },
    "it": {
        "network_started": "Rete pronta",
        "player_joined": "Giocatore entrato",
        "player_left": "Giocatore uscito",
        "network_message": "Messaggio di rete",
        "network_game_started": "Partita in rete avviata",
        "connection_lost": "Connessione persa",
    },
    "pt": {
        "network_started": "Rede pronta",
        "player_joined": "Jogador entrou",
        "player_left": "Jogador saiu",
        "network_message": "Mensagem de rede",
        "network_game_started": "Partida em rede iniciada",
        "connection_lost": "Conexão perdida",
    },
    "ru": {
        "network_started": "Сеть готова",
        "player_joined": "Игрок присоединился",
        "player_left": "Игрок вышел",
        "network_message": "Сообщение по сети",
        "network_game_started": "Сетевая игра началась",
        "connection_lost": "Соединение потеряно",
    },
    "uk": {
        "network_started": "Мережа готова",
        "player_joined": "Гравець приєднався",
        "player_left": "Гравець вийшов",
        "network_message": "Повідомлення мережею",
        "network_game_started": "Мережеву гру розпочато",
        "connection_lost": "З'єднання втрачено",
    },
    "sl": {
        "network_started": "Omrežje pripravljeno",
        "player_joined": "Igralec se je pridružil",
        "player_left": "Igralec je odšel",
        "network_message": "Omrežno sporočilo",
        "network_game_started": "Omrežna igra se je začela",
        "connection_lost": "Povezava izgubljena",
    },
    "ja": {
        "network_started": "ネットワーク準備完了",
        "player_joined": "プレイヤーが参加",
        "player_left": "プレイヤーが退出",
        "network_message": "ネットワークメッセージ",
        "network_game_started": "ネットワークゲーム開始",
        "connection_lost": "接続が切れた",
    },
    "zh": {
        "network_started": "网络就绪",
        "player_joined": "玩家加入",
        "player_left": "玩家离开",
        "network_message": "网络消息",
        "network_game_started": "网络游戏已开始",
        "connection_lost": "连接丢失",
    },
}
PLUGIN_GENERATED_BLOCK_TRANSLATIONS = {"events": {
    name: {lang: labels[name] for lang, labels in _EVENT_LABELS.items() if name in labels}
    for name in _EVENT_LABELS["fr"]}}

# colour of its generated Blockly blocks and drawer (else grey)
PLUGIN_BLOCK_CATEGORY_COLORS = {"Network": "#2D93C8"}

from events.event_types import EventType

from .actions import PLUGIN_ACTIONS
from .handlers import (
    PluginExecutor, _frame_update_apply_inbound, _frame_update_broadcast,
    _on_room_change,
)

_CATEGORY = "Network"

PLUGIN_EVENTS = {
    "network_started": EventType(
        name="network_started", display_name="Network Ready",
        description="The network session is up -- the host accepted "
                        "this client, or the host started. "
                        "global.player_id is set.",
        category=_CATEGORY, icon="🌐", parameters=[]),
    "player_joined": EventType(
        name="player_joined", display_name="Player Joined",
        description="A player joined the game. global.network_sender "
                        "is their number, global.network_player_name "
                        "their name.",
        category=_CATEGORY, icon="➕", parameters=[]),
    "player_left": EventType(
        name="player_left", display_name="Player Left",
        description="A player left the game. global.network_sender is "
                        "their number.",
        category=_CATEGORY, icon="➖", parameters=[]),
    "network_message": EventType(
        name="network_message", display_name="Network Message",
        description="A custom message arrived. global.network_event "
                        "is its label, global.network_data its data, "
                        "global.network_sender the sender.",
        category=_CATEGORY, icon="✉️", parameters=[]),
    "network_game_started": EventType(
        name="network_game_started", display_name="Networked Game Started",
        description="The host called \"Start the Networked Game\". "
                        "Fires on every machine.",
        category=_CATEGORY, icon="🚦", parameters=[]),
    "connection_lost": EventType(
        name="connection_lost", display_name="Connection Lost",
        description="The link to the host broke -- host closed, cable "
                        "unplugged, Wi-Fi client isolation, and so on.",
        category=_CATEGORY, icon="⚠️", parameters=[]),
}

PLUGIN_FRAME_UPDATES = [
    (_frame_update_apply_inbound, "before_step"),
    (_frame_update_broadcast, "after_update"),
]

# Migrates a live session across a room change instead of it being silently
# orphaned on the room object being left (M1, docs/FULL_AUDIT_2026-09-07.md).
PLUGIN_ROOM_CHANGE_HOOKS = [_on_room_change]
