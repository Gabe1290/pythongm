#!/usr/bin/env python3
"""Collect every visible text of every Blockly block, as the IDE shows it.

Builds the real object-editor Blockly widget (QtWebEngine, offscreen) in a
given language with every extension switched on, creates one block of each
registered type, and prints a JSON map
``{block_type: [visible texts...]}``, each block's tooltip under
``"tooltip:<block_type>"`` and the toolbox category names under
``"__categories__"``. Visible texts are label fields and drop-down option
labels (images and editable values are skipped).

Compare two runs to find text a language leaves untranslated:

    python tools/blockly_text_audit.py en fr

prints one ``RESULT <lang> <json>`` line per language.

tests/test_blockly_text_translated.py does exactly that. Run with a
throwaway HOME: switching the language writes the user config.
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

COLLECT_JS = r"""
(function() {
  var out = {};
  function texts(block) {
    var found = [];
    block.inputList.forEach(function(input) {
      input.fieldRow.forEach(function(f) {
        if (f instanceof Blockly.FieldDropdown) {
          var opts = [];
          try { opts = f.getOptions(false); } catch (e) {}
          opts.forEach(function(o) {
            if (typeof o[0] === 'string') found.push(o[0]);
            else if (o[0] && typeof o[0].alt === 'string') found.push(o[0].alt);
          });
        } else if (f instanceof Blockly.FieldLabel) {
          var t = f.getText();
          if (t) found.push(t);
        }
      });
    });
    return found;
  }
  workspace.clear();
  Object.keys(Blockly.Blocks).sort().forEach(function(type) {
    try {
      var b = workspace.newBlock(type);
      b.initSvg(); b.render();
      out[type] = texts(b);
      var tip = b.tooltip;
      while (typeof tip === 'function') tip = tip.call(b);
      if (tip && typeof tip === 'string') out['tooltip:' + type] = [tip];
      b.dispose(false);
    } catch (e) {
      out[type] = ['!error ' + e];
    }
  });
  var cats = [];
  var tb = workspace.getToolbox && workspace.getToolbox();
  if (tb) {
    (function walk(items) {
      items.forEach(function(item) {
        if (item.getName) cats.push(item.getName());
        if (item.getChildToolboxItems) walk(item.getChildToolboxItems());
      });
    })(tb.getToolboxItems());
  }
  out['__categories__'] = cats;
  return JSON.stringify(out);
})()
"""


def main(langs):
    import events.plugin_loader as plugin_loader
    plugin_loader.is_extension_enabled = lambda *a, **k: True

    from PySide6.QtWidgets import QApplication
    app = QApplication([])
    from utils.config import Config
    Config.set("edition", "development")
    from core.language_manager import get_language_manager
    plugin_loader.load_all_plugins()

    from editors.object_editor.blockly_widget import BlocklyWidget

    def spin(seconds, done=lambda: False):
        end = time.time() + seconds
        while time.time() < end and not done():
            app.processEvents()
            time.sleep(0.02)

    for lang in langs:
        get_language_manager().set_language(lang)
        w = BlocklyWidget()
        w.resize(1200, 900)
        w.show()
        spin(60, lambda: w._page_ready)
        result = []
        if w._page_ready:
            spin(2)
            w.web_view.page().runJavaScript(COLLECT_JS, result.append)
            spin(60, lambda: bool(result))
        print("RESULT %s %s" % (lang, result[0] if result else "null"))
        sys.stdout.flush()
        w.hide()
        w.deleteLater()
        spin(0.5)
    os._exit(0)


if __name__ == "__main__":
    main(sys.argv[1:] or ["en"])
