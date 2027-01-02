#!/usr/bin/env python3
"""Runtime handlers for the LAN multiplayer extension.

Mirrors extensions/block_world/handlers.py: a plugin's action handlers run
as methods of a PluginExecutor instance, reaching the engine through
instance.action_executor (the plugins/audio_actions pattern), not through
ActionExecutor directly. The two frame-update functions are plain
``(game_runner) -> None`` callables (see runtime/extension_hooks.py),
registered via PLUGIN_FRAME_UPDATES in __init__.py.

Two paths coexist, keyed off ``room.extension_state["multiplayer_lan"]``:

* **v1** (``set_network_mode`` action, or the ``PYGM_NET_*`` env vars set
  by run_game.py's --net-host/--net-client flags) -- a raw
  ``NetworkHost``/``NetworkClient`` in ``st["host"]``/``st["client"]``,
  spectator-only position sync. Unchanged.
* **v2 Tier A** (``host_game`` / ``join_game``) -- a ``NetworkSession`` in
  ``st["session"]``: shared variables, custom messages, player identity,
  and the ``PLUGIN_EVENTS`` lifecycle events. When a session is present it
  takes over both frame-update hooks and the v1 path is skipped.
"""

import os

from core.logger import get_logger
from .network import NetworkClient, NetworkHost
from .session import NetworkSession
from .state import DEFAULT_PORT, MULTIPLAYER_KEY, multiplayer_state, peek_multiplayer

try:
    import pygame
except ImportError:                        # schema-only import in the IDE
    pygame = None

logger = get_logger(__name__)

# Named inputs every session starts with, so a trivial sample needs no
# bind_network_input call. Overridable per name.
_DEFAULT_INPUT_NAMES = {
    "left": "K_LEFT", "right": "K_RIGHT", "up": "K_UP", "down": "K_DOWN",
    "space": "K_SPACE",
}

# Env vars run_game.py's --net-host/--net-client/--net-port CLI flags set
# (docs/MULTIPLAYER_LAN_PLAN.md (deleted) Phase 2) -- a fallback for when no
# set_network_mode action was ever authored, so a game with zero
# multiplayer UI still works purely from the command line for quick
# testing. run_game.py sets these directly; it does NOT import this
# extension, keeping that generic bootstrap script unaware networking
# exists at all.
ENV_MODE = "PYGM_NET_MODE"
ENV_HOST = "PYGM_NET_HOST_ADDR"
ENV_PORT = "PYGM_NET_PORT"

# Globals the session mirrors into game_runner.global_variables every frame
# so an author can read identity / connection state with an ordinary
# ``global.<name>`` expression (no core change -- see the plan's "Core
# changes"). Cleared by leave_game.
_NETWORK_GLOBALS = (
    "player_id", "player_count", "network_role", "is_host", "is_client",
    "network_connected", "network_event", "network_data", "network_sender",
    "network_player_name",
)


def _env_config():
    """(mode, host, port) from the PYGM_NET_* env vars, or None if
    PYGM_NET_MODE isn't set to a recognized value."""
    mode = os.environ.get(ENV_MODE)
    if mode not in ("host", "client"):
        return None
    host = os.environ.get(ENV_HOST) or None
    try:
        port = int(os.environ.get(ENV_PORT, DEFAULT_PORT))
    except (TypeError, ValueError):
        port = DEFAULT_PORT
    return mode, host, port


def _assign_sync_ids(room):
    """Deterministic sync IDs: enumerate the room's current instances in
    order. Both sides load the same project and start from the same room,
    so indices match without any negotiation -- mirrors the stashed
    prototype's own _init_network exactly."""
    for idx, inst in enumerate(room.instances):
        inst._sync_id = idx


def _start_network(room, mode, host, port):
    """v1 connect/listen step, shared by set_network_mode and the env-var
    fallback. Never raises -- a failed connect/listen degrades to "no
    networking this session" rather than crashing the game."""
    st = multiplayer_state(room)
    if st["mode"] is not None:
        return  # already initialized for this room -- don't double-connect
    st["mode"] = mode

    if not st["sync_ids_assigned"]:
        _assign_sync_ids(room)
        st["sync_ids_assigned"] = True

    try:
        if mode == "host":
            net_host = NetworkHost(port=port)
            net_host.start()
            st["host"] = net_host
        elif mode == "client":
            net_client = NetworkClient(host or "127.0.0.1", port=port)
            net_client.connect()
            st["client"] = net_client
    except OSError:
        st["mode"] = None
        st["host"] = None
        st["client"] = None
        return

    st["enabled"] = True


# ---------------------------------------------------------------------------
# v2 helpers
# ---------------------------------------------------------------------------

def _pv(ae, instance, raw, default):
    """Parse an action param through the expression evaluator, falling back
    to ``default`` when it's missing/blank/unparseable. For *value* params
    (a shared-var's value, a message's data) -- NOT for names/labels, which
    must stay literal (``_parse_value`` turns the bare word ``score`` into
    the number 0)."""
    if raw is None or raw == "":
        return default
    try:
        val = ae._parse_value(raw, instance)
    except Exception:
        return default
    return default if val is None or val == "" else val


def _pv_int(ae, instance, raw, default):
    try:
        return int(float(_pv(ae, instance, raw, default)))
    except (TypeError, ValueError):
        return default


def _raw(parameters, key, default=""):
    """A param taken literally -- a name, label or address, never run
    through the expression evaluator."""
    val = parameters.get(key)
    if val is None:
        return default
    val = str(val).strip()
    return val if val else default


def _name_to_key(name):
    """A key-name string ("space", "left", "a", "5", "lshift") -> a pygame
    key constant, or None."""
    if pygame is None or not name:
        return None
    n = str(name).strip().lower()
    aliases = {
        "left": "K_LEFT", "right": "K_RIGHT", "up": "K_UP", "down": "K_DOWN",
        "space": "K_SPACE", "enter": "K_RETURN", "return": "K_RETURN",
        "escape": "K_ESCAPE", "tab": "K_TAB", "shift": "K_LSHIFT",
        "ctrl": "K_LCTRL", "control": "K_LCTRL", "alt": "K_LALT",
    }
    if n in aliases:
        return getattr(pygame, aliases[n], None)
    if n.startswith("k_"):
        return getattr(pygame, n.upper(), None)
    if len(n) == 1 and (n.isalpha() or n.isdigit()):
        return getattr(pygame, "K_" + n, None)
    return getattr(pygame, "K_" + n.upper(), None)


def _input_binds(st):
    binds = st.get("input_binds")
    if binds is None:
        binds = {name: _name_to_key(default_key)
                 for name, default_key in _DEFAULT_INPUT_NAMES.items()}
        st["input_binds"] = binds
    return binds


def _poll_held_inputs(st):
    """The set of bound named inputs whose key is currently held down."""
    if pygame is None:
        return set()
    try:
        pressed = pygame.key.get_pressed()
    except pygame.error:
        return set()
    held = set()
    for name, key_code in _input_binds(st).items():
        if key_code is not None and 0 <= key_code < len(pressed) and pressed[key_code]:
            held.add(name)
    return held


def _player_name(game_runner, explicit):
    if explicit:
        return str(explicit)
    gv = getattr(game_runner, "global_variables", {}) or {}
    return str(gv.get("player_name") or "Joueur")


def _truthy(v):
    return v not in (None, False, 0, "", "0", "false", "False", "no")


def _start_beacon(game_name, tcp_port, max_players):
    try:
        from .discovery import DiscoveryBeacon
        b = DiscoveryBeacon(game_name, tcp_port, players=1, max_players=max_players)
        b.start()
        return b
    except Exception as exc:
        logger.debug("multiplayer: discovery beacon unavailable: %s", exc)
        return None


def _start_listener():
    try:
        from .discovery import DiscoveryListener
        li = DiscoveryListener()
        li.start()
        return li
    except OSError as exc:
        logger.debug("multiplayer: discovery listener unavailable: %s", exc)
        return None


def _run_connect_flow(mode, game_runner, *, listener=None, roster_fn=None,
                      tick_fn=None, default_port=DEFAULT_PORT, game_name=""):
    """Build and run the modal connect/lobby screen. Returns its result
    string ("connect:<ip>:<port>" / "start" / "cancel"). On a headless
    runner ConnectScreen.run() short-circuits to a sensible default."""
    from .connect_screen import ConnectScreen
    cs = ConnectScreen(
        mode, getattr(game_runner, "screen", None),
        discovery_listener=listener, roster_fn=roster_fn, tick_fn=tick_fn,
        default_port=default_port, game_name=game_name)
    return cs.run()


def _lobby_tick(session, beacon):
    session.pump_before_step()
    session.pump_after_update()
    if beacon is not None:
        beacon.update(players=session.player_count, max_players=session.max_players)


def _room_and_executor(instance):
    ae = getattr(instance, "action_executor", None)
    if ae is None or not getattr(ae, "game_runner", None):
        return None, None
    return getattr(ae.game_runner, "current_room", None), ae


def _notify(ae, message):
    """Surface a networking failure to the player instead of the action
    silently doing nothing. Uses the runtime's blocking message dialog
    when there's one, falls back to a log line (headless / tests)."""
    logger.warning("multiplayer: %s", message.replace("\n", " "))
    gr = getattr(ae, "game_runner", None)
    fn = getattr(gr, "show_message_dialog", None)
    if callable(fn) and getattr(gr, "screen", None) is not None:
        try:
            fn(message)
        except Exception:
            pass


def _start_session(room, session):
    """Try to start a NetworkSession; stash it on room state or discard it
    on failure. Never raises."""
    try:
        session.start()
    except OSError as exc:
        logger.warning("multiplayer: could not start %s session: %s", session.mode, exc)
        try:
            session.close()
        except Exception:
            pass
        return False
    st = multiplayer_state(room)
    st["session"] = session
    st["mode"] = session.mode
    st["enabled"] = True
    return True


class PluginExecutor:
    """Handles execution of the LAN multiplayer actions."""

    @staticmethod
    def _executor(instance):
        return getattr(instance, "action_executor", None)

    # -- v1 --------------------------------------------------------------

    def execute_set_network_mode_action(self, instance, parameters):
        """v1 low-level: start this room as a raw host or client (spectator
        position sync only). A no-op if this room already has any
        networking configured."""
        ae = self._executor(instance)
        if ae is None or not ae.game_runner or not ae.game_runner.current_room:
            return
        room = ae.game_runner.current_room
        if peek_multiplayer(room) and peek_multiplayer(room).get("session") is not None:
            return  # a v2 session already owns this room

        mode = ae._parse_value(parameters.get("mode", ""), instance)
        mode = str(mode) if mode else ""
        if mode not in ("host", "client"):
            return

        host = parameters.get("host")
        host = str(ae._parse_value(host, instance)) if host else None

        try:
            port = int(float(ae._parse_value(parameters.get("port", DEFAULT_PORT), instance)))
        except (TypeError, ValueError):
            port = DEFAULT_PORT

        _start_network(room, mode, host, port)

    # -- v2 Tier A: lifecycle ----------------------------------------

    def execute_host_game_action(self, instance, parameters):
        room, ae = _room_and_executor(instance)
        if room is None:
            return
        st = peek_multiplayer(room)
        if st and (st.get("session") is not None or st.get("mode") is not None):
            return  # already networked
        game_name = _raw(parameters, "game_name", "PyGameMaker")
        max_players = _pv_int(ae, instance, parameters.get("max_players"), 8)
        session = NetworkSession(
            mode="host",
            port=_pv_int(ae, instance, parameters.get("port"), DEFAULT_PORT),
            max_players=max_players,
            player_name=_player_name(ae.game_runner, _raw(parameters, "player_name")),
        )
        if not _start_session(room, session):
            _notify(ae,
                    "Impossible d'héberger sur le port %d.\n\n"
                    "Le port est peut-être déjà utilisé, ou le pare-feu du "
                    "système bloque les connexions entrantes pour Python "
                    "(autorisez-le sur le réseau privé)." % session.port)
            return
        st = multiplayer_state(room)

        # A discovery beacon runs for the whole session so late joiners can
        # still find the game -- not just during the lobby.
        beacon = _start_beacon(game_name, session.bound_port, session.max_players)
        st["beacon"] = beacon

        if _truthy(parameters.get("show_lobby")):
            result = _run_connect_flow(
                "host", ae.game_runner, game_name=game_name,
                roster_fn=lambda: session.roster,
                tick_fn=lambda: _lobby_tick(session, beacon))
            if result == "start":
                session.start_game()
            elif result == "cancel":
                self._teardown(room, ae)

    def execute_join_game_action(self, instance, parameters):
        room, ae = _room_and_executor(instance)
        if room is None:
            return
        st = peek_multiplayer(room)
        if st and (st.get("session") is not None or st.get("mode") is not None):
            return
        port = _pv_int(ae, instance, parameters.get("port"), DEFAULT_PORT)
        player_name = _player_name(ae.game_runner, _raw(parameters, "player_name"))
        host = _raw(parameters, "host", "127.0.0.1")

        if host == "auto":
            listener = _start_listener()
            try:
                result = _run_connect_flow(
                    "client", ae.game_runner, listener=listener, default_port=port)
            finally:
                if listener is not None:
                    listener.stop()
            if not result or not result.startswith("connect:"):
                return                     # cancelled -- game continues single-player
            _, _, rest = result.partition("connect:")
            addr, _, rport = rest.rpartition(":")
            host = addr or "127.0.0.1"
            try:
                port = int(rport)
            except ValueError:
                pass

        session = NetworkSession(
            mode="client", host=host, port=port, player_name=player_name)
        if not _start_session(room, session):
            _notify(ae,
                    "Impossible de se connecter à %s:%d.\n\n"
                    "Vérifiez que l'hôte a bien lancé la partie (touche H) et "
                    "que les deux machines sont sur le même réseau filaire ; "
                    "un pare-feu peut aussi bloquer le port." % (host, port))

    def execute_leave_game_action(self, instance, parameters):
        room, ae = _room_and_executor(instance)
        if room is not None:
            self._teardown(room, ae)

    def _teardown(self, room, ae):
        st = peek_multiplayer(room)
        if not st:
            return
        for key in ("session", "beacon", "listener"):
            obj = st.get(key)
            if obj is not None:
                try:
                    (obj.stop if key != "session" else obj.close)()
                except Exception:
                    pass
        for inst in (st.get("ghosts") or {}).values():
            inst.to_destroy = True
        gr = getattr(ae, "game_runner", None)
        if gr is not None and st.get("_orig_caption") is not None:
            gr.window_caption = st["_orig_caption"]
        for key in ("session", "host", "client", "beacon", "listener", "synced",
                    "ghosts", "synced_local", "sync_ord", "input_binds", "mode",
                    "_orig_caption"):
            st[key] = None
        st["enabled"] = False
        gv = getattr(getattr(ae, "game_runner", None), "global_variables", None)
        if isinstance(gv, dict):
            for key in _NETWORK_GLOBALS:
                gv.pop(key, None)

    def execute_start_networked_game_action(self, instance, parameters):
        session = self._session_for(instance)
        if session is not None:
            session.start_game()

    # -- v2 Tier A: shared blackboard + messages -------------------

    def execute_set_shared_var_action(self, instance, parameters):
        session = self._session_for(instance)
        if session is None:
            return
        ae = self._executor(instance)
        name = _raw(parameters, "name")
        if not name:
            return
        value = _pv(ae, instance, parameters.get("value"), 0)
        session.set_shared(name, value)
        # Reflect the host's own write locally this frame so a following
        # action in the same event sees it (the mirror otherwise lands next
        # frame). A client write is only a request -- don't fake it.
        if session.is_host():
            gv = getattr(ae.game_runner, "global_variables", None)
            if isinstance(gv, dict) and name in session.shared:
                gv[name] = session.shared[name]

    def execute_get_shared_var_action(self, instance, parameters):
        session = self._session_for(instance)
        ae = self._executor(instance)
        if ae is None:
            return
        name = _raw(parameters, "name")
        into = _raw(parameters, "into")
        if not into:
            return
        value = session.get_shared(name) if session is not None else None
        gv = getattr(ae.game_runner, "global_variables", None)
        if isinstance(gv, dict):
            gv[into] = value

    def execute_send_network_message_action(self, instance, parameters):
        session = self._session_for(instance)
        if session is None:
            return
        ae = self._executor(instance)
        event = _raw(parameters, "event")
        if not event:
            return
        data = _pv(ae, instance, parameters.get("data"), None)
        target = parameters.get("target", "all")
        target = target if target in ("all", "host") else "all"
        session.send_message(event, data, target)

    # -- v2 Tier B: networked instances --------------------------

    def execute_network_spawn_action(self, instance, parameters):
        """Host-only replicated create. Reuses the engine's own
        create_instance path (so the host copy is a fully normal instance,
        create event and all), then tags it with a network id so the
        frame-update hook includes it in the snapshot."""
        session = self._session_for(instance)
        if session is None or not session.is_host():
            return
        ae = self._executor(instance)
        room = getattr(ae.game_runner, "current_room", None)
        if room is None:
            return
        object_name = _raw(parameters, "object")
        if not object_name:
            return

        before = {id(i) for i in room.instances}
        ae.execute_create_instance_action(instance, {
            "object": object_name,
            "x": parameters.get("x", 0),
            "y": parameters.get("y", 0),
            "relative": parameters.get("relative", False),
        })
        new_insts = [i for i in room.instances if id(i) not in before]
        if not new_insts:
            return
        try:
            owner = int(float(_pv(ae, instance, parameters.get("owner"), 0)))
        except (TypeError, ValueError):
            owner = 0
        synced = multiplayer_state(room).setdefault("synced", {})
        for inst in new_insts:
            nid = session.next_netid()
            inst._net_id = nid
            inst._net_owner = owner
            synced[nid] = inst

    def execute_set_sync_rate_action(self, instance, parameters):
        session = self._session_for(instance)
        if session is None:
            return
        ae = self._executor(instance)
        session.set_sync_rate(
            _pv(ae, instance, parameters.get("hz"), 20.0),
            _pv(ae, instance, parameters.get("interp_ms"), 100.0),
        )

    def execute_sync_instance_action(self, instance, parameters):
        """Mark the acting instance as network-synced. Host: it becomes a
        host-owned replicated instance. Client: it's registered as the
        local stand-in for a shared netid (driven by snapshots unless this
        player owns it). The netid is ``<object>#<ordinal>`` -- deterministic
        across machines because both load the same room and run this action
        in the same create-event order."""
        session = self._session_for(instance)
        if session is None:
            return
        ae = self._executor(instance)
        room = getattr(ae.game_runner, "current_room", None)
        if room is None:
            return
        st = multiplayer_state(room)
        nid = getattr(instance, "_net_id", None) or _deterministic_netid(st, instance.object_name)
        instance._net_id = nid
        if getattr(instance, "_net_owner", None) is None:
            instance._net_owner = 0            # host by default

        raw_vars = _raw(parameters, "vars")
        if raw_vars:
            instance._net_sync_vars = [v.strip() for v in raw_vars.split(",") if v.strip()]

        if session.is_host():
            st.setdefault("synced", {})[nid] = instance
        else:
            st.setdefault("synced_local", {})[nid] = instance

    def execute_set_instance_owner_action(self, instance, parameters):
        session = self._session_for(instance)
        if session is None:
            return
        ae = self._executor(instance)
        try:
            instance._net_owner = int(float(_pv(ae, instance, parameters.get("player"), 0)))
        except (TypeError, ValueError):
            instance._net_owner = 0

    def execute_is_instance_owner_action(self, instance, parameters):
        """Condition: True iff this machine owns the acting instance. With
        no session at all (single-player) it's True -- you own everything,
        so control logic guarded by it still runs."""
        session = self._session_for(instance)
        if session is None:
            return True
        owner = getattr(instance, "_net_owner", None)
        return owner is not None and owner == session.player_id

    def execute_bind_network_input_action(self, instance, parameters):
        """Map a local key to a named input reported to the host."""
        ae = self._executor(instance)
        room = getattr(ae.game_runner, "current_room", None) if ae else None
        if room is None:
            return
        name = _raw(parameters, "name")
        if not name:
            return
        _input_binds(multiplayer_state(room))[name] = _name_to_key(_raw(parameters, "key"))

    def execute_remote_input_action(self, instance, parameters):
        """Condition (host-side): is the given player holding the named
        input right now?"""
        session = self._session_for(instance)
        if session is None:
            return False
        ae = self._executor(instance)
        player = _pv(ae, instance, parameters.get("player"), 0)
        name = _raw(parameters, "name")
        return session.remote_input(player, name)

    # -- internals -----------------------------------------------

    @staticmethod
    def _session_for(instance):
        ae = getattr(instance, "action_executor", None)
        if ae is None or not getattr(ae, "game_runner", None):
            return None
        room = getattr(ae.game_runner, "current_room", None)
        st = peek_multiplayer(room) if room is not None else None
        return st.get("session") if st else None


# ---------------------------------------------------------------------------
# Frame-update hooks
# ---------------------------------------------------------------------------

def _destroy_ghosts_on_connection_lost(room):
    """Phase 8.6 "clean client teardown": a lost host will never send
    another snapshot, so a ghost frozen in its last position reads as a
    bug (a stuck phantom player), not as network reality. Destroy every
    ghost puppet -- the client's OWN locally-owned avatar
    (``synced_local``) is left running, matching this repo's "the game
    continues single-player" precedent (join_game host="auto" cancel):
    losing the host doesn't mean the client's own play session ends, just
    that other players vanish. The session/identity globals are left
    alone (network_connected is already 0, set by the caller) so an
    author's own connection_lost handler can still read
    global.player_id/network_role while reacting to the loss; a full
    reset only happens if the author calls leave_game explicitly."""
    st = peek_multiplayer(room)
    if not st:
        return
    ghosts = st.get("ghosts")
    if not ghosts:
        return
    for inst in ghosts.values():
        inst.to_destroy = True
    ghosts.clear()


def _fire_network_event(room, event_name):
    """Run ``event_name`` on every instance in the room that handles it."""
    for inst in list(getattr(room, "instances", ())):
        ae = getattr(inst, "action_executor", None)
        obj_data = getattr(inst, "object_data", None)
        if ae is None or not isinstance(obj_data, dict):
            continue
        events = obj_data.get("events")
        if not isinstance(events, dict) or event_name not in events:
            continue
        try:
            ae.execute_event(inst, event_name, events)
        except Exception:
            logger.exception("multiplayer: %s handler raised", event_name)


def _apply_session_state(game_runner, session):
    """Mirror the session's identity + shared vars into globals, then fire
    any queued lifecycle events. Runs in the before_step phase."""
    gv = getattr(game_runner, "global_variables", None)
    room = getattr(game_runner, "current_room", None)
    if not isinstance(gv, dict) or room is None:
        return

    connected = not session.connection_lost and (
        session.mode == "host" or session.player_id >= 0)
    gv["player_id"] = session.player_id
    gv["player_count"] = session.player_count
    gv["network_role"] = session.mode
    gv["is_host"] = 1 if session.mode == "host" else 0
    gv["is_client"] = 1 if session.mode == "client" else 0
    gv["network_connected"] = 1 if connected else 0
    for key, val in session.shared.items():
        gv[key] = val

    for event in session.take_events():
        name = event[0]
        if name == "network_message":
            _, ev_name, data, sender = event
            gv["network_event"] = ev_name
            gv["network_data"] = data
            gv["network_sender"] = sender
        elif name in ("player_joined", "player_left"):
            _, slot, pname = event
            gv["network_sender"] = slot
            gv["network_player_name"] = pname
        elif name == "connection_lost":
            gv["network_connected"] = 0
            _destroy_ghosts_on_connection_lost(room)
        _fire_network_event(room, name)

    _update_network_caption(game_runner, session)


def _network_caption(session):
    if session.mode == "host":
        n = session.player_count
        return "\U0001F310 Hôte — %d joueur%s" % (n, "s" if n != 1 else "")
    if session.connection_lost:
        return "\U0001F310 Client — déconnecté"
    if session.player_id >= 0:
        return "\U0001F310 Client — connecté (joueur %d)" % session.player_id
    return "\U0001F310 Client — connexion…"


def _update_network_caption(game_runner, session):
    """Append a live "Hôte — N joueurs" / "Client — connecté" tag to the
    window caption via game_runner.window_caption (which GameRunner.
    update_caption prepends and caches -- no flicker, no core change)."""
    if not hasattr(game_runner, "window_caption"):
        return
    room = getattr(game_runner, "current_room", None)
    st = peek_multiplayer(room) if room is not None else None
    if st is None:
        return
    if "_orig_caption" not in st or st["_orig_caption"] is None:
        st["_orig_caption"] = game_runner.window_caption or ""
    base = st["_orig_caption"]
    tag = _network_caption(session)
    want = ("%s · %s" % (base, tag)) if base else tag
    if game_runner.window_caption != want:
        game_runner.window_caption = want


_GHOST_VAR_WHITELIST_TYPES = (int, float, str, bool)

# H4, docs/FULL_AUDIT_2026-09-07.md: a networked instance's replicated
# `vars` dict is applied with setattr(inst, key, val) -- the value's TYPE
# is checked (_GHOST_VAR_WHITELIST_TYPES above) but the key never was, so
# a peer (a malicious client sending "own" rows to the host, or a
# compromised host sending ghost rows to a client) could name an actual
# engine-internal attribute -- "object_data", "action_executor", "sprite",
# "x" (a property, not a plain attribute, so it isn't caught by checking
# instance __dict__ alone) -- and clobber it with an unrelated int/float/
# str/bool, corrupting the instance for every later use (typically an
# AttributeError/TypeError the next time engine code touches that
# attribute, which crashes the whole game loop on whichever machine holds
# the corrupted instance).
#
# Built from a real throwaway GameInstance rather than hand-listed, so it
# can't silently drift out of sync with the engine the way a
# hand-maintained key list does elsewhere in this codebase (see the audit's
# own H5 finding about exactly that failure mode) -- covers every plain
# instance attribute GameInstance.__init__ sets, plus every property
# defined anywhere in its MRO (x/y and friends), which never show up in
# vars(instance) but are exactly as dangerous to smuggle through.
_ENGINE_INSTANCE_ATTRS = None


def _engine_instance_attrs():
    global _ENGINE_INSTANCE_ATTRS
    if _ENGINE_INSTANCE_ATTRS is None:
        from runtime.game_runner import GameInstance
        probe = GameInstance("__pygm_net_probe__", 0.0, 0.0, {})
        attrs = set(vars(probe).keys())
        for klass in type(probe).__mro__:
            for name, member in vars(klass).items():
                if isinstance(member, property):
                    attrs.add(name)
        _ENGINE_INSTANCE_ATTRS = frozenset(attrs)
    return _ENGINE_INSTANCE_ATTRS


def _is_safe_replicated_var_key(key) -> bool:
    """A `vars` dict key is safe to setattr onto a live GameInstance only
    if it's a plain identifier that isn't one of the engine's own
    attributes/properties -- i.e. an author's own game-state variable
    (health, ammo, a custom flag), never an engine internal."""
    return (isinstance(key, str) and key.isidentifier()
            and not key.startswith("_")
            and key not in _engine_instance_attrs())


def _coerce_finite_float(value, default):
    """Best-effort float coercion for a value that arrived over the wire
    and is about to be assigned straight to an instance's x/y/rotation/
    frame -- these fields get plain arithmetic done on them every frame
    (movement, collision), so a non-numeric value (a client sending a
    string, list, dict or None instead of a number) would raise a
    TypeError deep in engine code on the very next step, crashing the game
    loop for everyone. Falls back to ``default`` (the instance's current
    value) on anything that isn't a finite real number."""
    try:
        f = float(value)
    except (TypeError, ValueError):
        return default
    if f != f or f in (float("inf"), float("-inf")):  # NaN / +-inf
        return default
    return f


def _deterministic_netid(st, object_name):
    """``<object>#<ordinal>`` -- ordinal counted per room per object type in
    the order ``sync_instance`` is called. Both machines load the same room
    and run create events in the same order, so the same instance gets the
    same id on every machine with no coordination."""
    ords = st.setdefault("sync_ord", {})
    n = ords.get(object_name, 0)
    ords[object_name] = n + 1
    return "{}#{}".format(object_name, n)


def _instance_vars_row(inst):
    names = getattr(inst, "_net_sync_vars", None)
    if not names:
        return None
    out = {}
    for name in names:
        if hasattr(inst, name):
            val = getattr(inst, name)
            if isinstance(val, _GHOST_VAR_WHITELIST_TYPES):
                out[name] = val
    return out or None


def _row_from_instance(nid, inst):
    row = {
        "nid": nid, "o": inst.object_name,
        "x": inst.x, "y": inst.y,
        "r": getattr(inst, "rotation", 0),
        "f": getattr(inst, "image_index", 0),
        "v": bool(getattr(inst, "visible", True)),
        "own": getattr(inst, "_net_owner", 0),
    }
    iv = _instance_vars_row(inst)
    if iv:
        row["vars"] = iv
    return row


def _spawn_ghost(game_runner, object_name, x, y, nid):
    """Create a client-side puppet of a host-owned networked instance. Like
    execute_create_instance_action's build path, but the ``create`` event
    is suppressed -- a ghost is driven entirely by snapshots, not by its
    own authored logic (open Q#3). Returns the instance or None."""
    room = getattr(game_runner, "current_room", None)
    if room is None:
        return None
    objects_data = (getattr(game_runner, "project_data", {}) or {}).get(
        "assets", {}).get("objects", {})
    if object_name not in objects_data:
        logger.warning("multiplayer: ghost object %r not in project", object_name)
        return None
    object_data = objects_data[object_name]

    from runtime.game_runner import GameInstance, resolve_parent_inheritance

    inst = GameInstance(object_name, float(x), float(y),
                        {"visible": True}, action_executor=game_runner.action_executor)
    merged = resolve_parent_inheritance(object_data, getattr(game_runner, "_objects_data", {}))
    inst.set_object_data(merged)
    sprite_name = object_data.get("sprite", "")
    sprites = getattr(game_runner, "sprites", {}) or {}
    if sprite_name and sprite_name in sprites:
        inst.set_sprite(sprites[sprite_name])
    inst._create_fired = True          # a ghost never runs its create event
    inst._net_ghost = nid

    room.instances.append(inst)
    if hasattr(room, "_add_to_grid"):
        room._add_to_grid(inst)
    room._depth_dirty = True
    if hasattr(room, "invalidate_collision_listened_types"):
        room.invalidate_collision_listened_types()
    return inst


def _apply_host_own_state(st, session):
    """Host, before_step: fold each client's latest reported state for the
    instances it owns into the host's own copy, so the host sim and the
    outgoing snapshot agree. A row is only accepted if the claiming client
    really is the recorded owner."""
    synced = st.get("synced")
    if not synced:
        return
    for nid, row in session.take_own_state().items():
        inst = synced.get(nid)
        if inst is None:
            continue
        if getattr(inst, "_net_owner", 0) != row.get("_from"):
            continue                       # a client can't grab an instance it doesn't own
        inst.x = _coerce_finite_float(row.get("x"), inst.x)
        inst.y = _coerce_finite_float(row.get("y"), inst.y)
        inst.rotation = _coerce_finite_float(row.get("r"), getattr(inst, "rotation", 0))
        inst.image_index = _coerce_finite_float(row.get("f"), getattr(inst, "image_index", 0))
        inst.visible = bool(row.get("v", getattr(inst, "visible", True)))
        for key, val in (row.get("vars") or {}).items():
            if isinstance(val, _GHOST_VAR_WHITELIST_TYPES) and _is_safe_replicated_var_key(key):
                setattr(inst, key, val)


def _collect_synced_rows(room, st):
    """Host: primitive rows for every live networked instance, pruning any
    that were destroyed."""
    synced = st.get("synced")
    if not synced:
        return []
    live = set(id(i) for i in getattr(room, "instances", ()))
    rows = []
    for nid in list(synced):
        inst = synced[nid]
        if id(inst) not in live or getattr(inst, "to_destroy", False):
            del synced[nid]
            continue
        rows.append(_row_from_instance(nid, inst))
    return rows


def _apply_ghosts(game_runner, st, session):
    """Client: create / destroy / interpolate the ghost instances that
    mirror the host's networked instances. Runs after _apply_session_state
    in the before_step phase, so Step events see this frame's positions."""
    room = getattr(game_runner, "current_room", None)
    if room is None:
        return
    ghosts = st.setdefault("ghosts", {})

    synced_local = st.get("synced_local") or {}
    to_create, to_destroy = session.take_ghost_changes()
    for nid, obj, x, y in to_create:
        if nid in ghosts or nid in synced_local:
            continue                       # client already has a real copy of this netid
        inst = _spawn_ghost(game_runner, obj, x, y, nid)
        if inst is not None:
            ghosts[nid] = inst
    for nid in to_destroy:
        inst = ghosts.pop(nid, None)
        if inst is not None:
            inst.to_destroy = True

    for nid in list(ghosts):
        inst = ghosts[nid]
        if getattr(inst, "to_destroy", False):
            del ghosts[nid]
            continue
        # A host-spawned instance the snapshot says THIS player owns is
        # promoted from a passive ghost to a locally-simulated avatar:
        # _apply_synced_local leaves its position alone and _send_owned
        # reports it back up. Its Step still runs (guard control logic
        # with is_instance_owner).
        if session.ghost_owner(nid) == session.player_id:
            inst._net_owner = session.player_id
            st.setdefault("synced_local", {})[nid] = ghosts.pop(nid)
            continue
        pos = session.sample_ghost(nid)
        if pos is None:
            continue
        gx, gy, gr, gf, gv = pos
        inst.x = _coerce_finite_float(gx, inst.x)
        inst.y = _coerce_finite_float(gy, inst.y)
        inst.rotation = _coerce_finite_float(gr, getattr(inst, "rotation", 0))
        inst.image_index = _coerce_finite_float(gf, getattr(inst, "image_index", 0))
        inst.visible = bool(gv)
        for key, val in session.ghost_vars(nid).items():
            if isinstance(val, _GHOST_VAR_WHITELIST_TYPES) and _is_safe_replicated_var_key(key):
                setattr(inst, key, val)


def _apply_synced_local(game_runner, st, session):
    """Client, before_step: for each room instance registered via
    sync_instance, either leave it under local control (this player owns
    it) or drive it from the interpolated snapshot (a ghost of the host's
    / another player's copy)."""
    synced_local = st.get("synced_local")
    if not synced_local:
        return
    room = getattr(game_runner, "current_room", None)
    live = set(id(i) for i in getattr(room, "instances", ())) if room else set()
    for nid in list(synced_local):
        inst = synced_local[nid]
        if id(inst) not in live or getattr(inst, "to_destroy", False):
            del synced_local[nid]
            continue
        owner = session.ghost_owner(nid)
        inst._net_owner = 0 if owner is None else owner
        if inst._net_owner == session.player_id:
            continue                       # mine -- local sim is authoritative here
        pos = session.sample_ghost(nid)
        if pos is None:
            continue
        gx, gy, gr, gf, gv = pos
        inst.x = _coerce_finite_float(gx, inst.x)
        inst.y = _coerce_finite_float(gy, inst.y)
        inst.rotation = _coerce_finite_float(gr, getattr(inst, "rotation", 0))
        inst.image_index = _coerce_finite_float(gf, getattr(inst, "image_index", 0))
        inst.visible = bool(gv)
        for key, val in session.ghost_vars(nid).items():
            if isinstance(val, _GHOST_VAR_WHITELIST_TYPES) and _is_safe_replicated_var_key(key):
                setattr(inst, key, val)


def _send_owned(st, session):
    """Client, after_update: report this frame's state for every synced
    instance this player owns, up to the host."""
    synced_local = st.get("synced_local")
    if not synced_local:
        return
    rows = [
        _row_from_instance(nid, inst)
        for nid, inst in synced_local.items()
        if getattr(inst, "_net_owner", 0) == session.player_id
        and not getattr(inst, "to_destroy", False)
    ]
    session.push_own_instances(rows)


ENV_AUTOHOST = "PYGM_NET_AUTOHOST"       # set (any value) -> this game hosts a v2 session
ENV_AUTOJOIN = "PYGM_NET_AUTOJOIN"       # set to a host IP -> this game joins as a v2 client


def _env_v2_config():
    """(mode, host) for a v2 NetworkSession from PYGM_NET_AUTOHOST /
    PYGM_NET_AUTOJOIN, or None. For the IDE's "Test Game (2 players)" and
    quick two-process iteration -- a game with zero multiplayer authoring
    still runs networked purely from the environment."""
    if os.environ.get(ENV_AUTOHOST):
        return "host", None
    join = os.environ.get(ENV_AUTOJOIN)
    if join:
        return "client", join
    return None


def _env_v2_port():
    try:
        return int(os.environ.get(ENV_PORT, DEFAULT_PORT))
    except (TypeError, ValueError):
        return DEFAULT_PORT


def _resolve_state(game_runner):
    """This room's multiplayer state, auto-initialising from the env vars
    if configured (v2 PYGM_NET_AUTO* first, then the v1 PYGM_NET_MODE
    path). None if this room has no networking."""
    room = getattr(game_runner, "current_room", None)
    if room is None:
        return None, None
    st = peek_multiplayer(room)
    if st is None:
        v2 = _env_v2_config()
        if v2 is not None:
            mode, host = v2
            session = NetworkSession(
                mode=mode, host=host, port=_env_v2_port(),
                player_name=_player_name(game_runner, ""))
            _start_session(room, session)
            st = peek_multiplayer(room)
            if st is not None and st.get("session") is not None and mode == "host":
                st["beacon"] = _start_beacon(
                    "PyGameMaker", session.bound_port, session.max_players)
        elif _env_config() is not None:
            _start_network(room, *_env_config())
            st = peek_multiplayer(room)
    return room, st


def _on_room_change(old_room, new_room):
    """Room-change hook (runtime/extension_hooks.py): migrate a live
    multiplayer session from the room being left onto the new one, so a
    room change (or restart) doesn't orphan it (M1,
    docs/FULL_AUDIT_2026-09-07.md).

    Without this, the session's sockets and its discovery-beacon thread
    kept running, but nothing pointed _resolve_state at them any more --
    the new room reported "not connected", and with PYGM_NET_AUTOHOST set
    it would go on to auto-start a SECOND session for the new room,
    fighting the first over the same port.

    A room with no networking (peek_multiplayer returns None, or a state
    dict with no active session and no v1 mode) has nothing to carry, so
    this is a no-op for every ordinary, non-networked room change -- and
    leaves PYGM_NET_AUTOHOST free to auto-start normally the first time a
    genuinely fresh room needs it.

    Deliberately scoped to the session/connection state only (the exact
    thing the finding describes) -- NOT the room's own networked ghost/
    synced-instance objects. Those already self-clean the frame after a
    migration: _apply_synced_local and _collect_synced_rows both prune
    any instance no longer present in the CURRENT room's live instance
    list, which becomes true for every old-room instance the moment
    current_room changes, with no extra code needed here.
    """
    if old_room is None:
        return
    old_state = peek_multiplayer(old_room)
    if old_state is None:
        return
    if old_state.get("session") is None and old_state.get("mode") is None:
        return  # nothing live to carry (e.g. a session that already ended)

    new_es = getattr(new_room, "extension_state", None)
    if new_es is None:
        new_es = {}
        setattr(new_room, "extension_state", new_es)
    new_es[MULTIPLAYER_KEY] = old_state

    # The old room must not keep claiming a resource it no longer owns --
    # matters if it's persistent and gets revisited later without ever
    # going through another room-change hook call in between.
    old_es = getattr(old_room, "extension_state", None)
    if old_es is not None:
        old_es.pop(MULTIPLAYER_KEY, None)

    logger.debug(
        "multiplayer: migrated session from room %r to room %r on room change",
        getattr(old_room, "name", old_room), getattr(new_room, "name", new_room))


def _frame_update_apply_inbound(game_runner):
    """before_step: drain inbound network state so Step events see it.

    v2 session present -> pump it and refresh globals/events. Otherwise the
    v1 spectator path: a client applies the latest position snapshot to
    its ``_sync_id``-matched instances."""
    room, st = _resolve_state(game_runner)
    if st is None:
        return

    session = st.get("session")
    if session is not None:
        session.pump_before_step()
        _apply_session_state(game_runner, session)
        if session.mode == "host":
            _apply_host_own_state(st, session)
        else:
            _apply_ghosts(game_runner, st, session)
            _apply_synced_local(game_runner, st, session)
        return

    if st.get("mode") != "client":
        return
    client = st.get("client")
    if client is None:
        return

    msg = client.poll()
    if not msg or msg.get("t") != "snap":
        return

    by_id = {}
    for inst in room.instances:
        sid = getattr(inst, "_sync_id", None)
        if sid is not None:
            by_id[sid] = inst

    for row in msg.get("i", ()):
        try:
            sid, x, y, rot, frame, vis = row
        except (TypeError, ValueError):
            continue
        inst = by_id.get(sid)
        if inst is None:
            continue
        inst.x = x
        inst.y = y
        inst.rotation = rot
        inst.image_index = frame
        inst.visible = bool(vis)


def _frame_update_broadcast(game_runner):
    """after_update: send this frame's outbound network state.

    v2 session present -> pump it (host snapshot / client flush). Otherwise
    the v1 spectator path: a host broadcasts every synced instance's
    position."""
    room, st = _resolve_state(game_runner)
    if st is None:
        return

    session = st.get("session")
    if session is not None:
        if session.mode == "host":
            session.set_local_input(_poll_held_inputs(st))
            session.push_local_instances(_collect_synced_rows(room, st))
            beacon = st.get("beacon")
            if beacon is not None:
                beacon.update(players=session.player_count,
                              max_players=session.max_players)
        else:
            session.send_input(_poll_held_inputs(st))
            _send_owned(st, session)
        session.pump_after_update()
        return

    if st.get("mode") != "host":
        return
    net_host = st.get("host")
    if net_host is None:
        return

    rows = []
    for inst in room.instances:
        sid = getattr(inst, "_sync_id", None)
        if sid is None:
            continue
        rows.append((sid, inst.x, inst.y, inst.rotation, inst.image_index, bool(inst.visible)))
    net_host.broadcast_snapshot(rows)
