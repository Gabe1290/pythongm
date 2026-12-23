"""The action definitions the Blockly page turns into auto-generated blocks.

One source for two consumers: the desktop's BlocklyWidget (sends them to the QtWebEngine page, in
the IDE's language) and tools/gen_web_data.py (writes them to web/data/actions.json for the browser
editor, docs/WEB_IDE_LITE_PLAN.md, D3). Both feed ``window.blocklyApi.registerCustomBlocks``.
"""
from typing import Any, Dict, List


def build_action_defs(language: str = 'en') -> List[Dict[str, Any]]:
    """Every entry of ``ACTION_TYPES`` as the dict ``registerCustomBlocks`` expects, with the
    block label, tooltip and each parameter's label translated for ``language``
    (tables: config/blockly_generated_block_i18n.py). ``registerCustomBlocks`` treats these as
    opaque strings, so no JS change is needed per language."""
    from events.action_types import ACTION_TYPES
    from config.blockly_generated_block_i18n import (
        get_translated_action_display_name,
        get_translated_action_description,
        get_translated_param_label,
        get_translated_choice_label,
    )

    action_defs = []
    for name, action_type in ACTION_TYPES.items():
        params = []
        for p in (action_type.parameters or []):
            param_dict = {
                'name': p.name,
                'display_name': get_translated_param_label(p.display_name, language),
                'param_type': p.param_type,
                'default_value': p.default_value,
            }
            if isinstance(p.default_value, str) and p.default_value:
                # How a generated asset drop-down shows its default
                # ("all" -> "tous"); the block still stores the value.
                param_dict['default_label'] = get_translated_choice_label(
                    p.default_value, language)
            if hasattr(p, 'choices') and p.choices:
                param_dict['choices'] = p.choices
                param_dict['choice_labels'] = [
                    get_translated_choice_label(c, language) for c in p.choices]
            params.append(param_dict)

        action_defs.append({
            'name': name,
            'display_name': get_translated_action_display_name(
                name, language, action_type.display_name),
            'description': get_translated_action_description(
                name, language, action_type.description),
            'category': action_type.category,
            'icon': action_type.icon or '',
            'parameters': params,
            # GM's "Applies to" (Self / Other / Object): the block gets the same selector as the
            # Event List's action dialog, saved as `target` / `target_object` (TODO.md, 2026-12-06).
            'supports_applies_to': bool(getattr(action_type, 'supports_applies_to', False)),
        })
    return action_defs
