"""The Tutorial panel's A-/A+ buttons scale the lesson pages' pixel font sizes."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from widgets.tutorial_panel import TutorialPanel


def test_scale_multiplies_every_pixel_font_size():
    html = "<style>body{font-size: 12px} h1{font-size:18px}</style>"
    out = TutorialPanel.scale_font_sizes(html, 1.5)
    assert "font-size: 18.0px" in out and "font-size: 27.0px" in out
    assert TutorialPanel.scale_font_sizes(html, 1.0) == html


def test_buttons_step_and_remember_the_scale(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    from utils.config import Config
    store = {}
    monkeypatch.setattr(Config, "get", classmethod(lambda c, k, d=None: store.get(k, d)))
    monkeypatch.setattr(Config, "set", classmethod(lambda c, k, v: store.__setitem__(k, v)))
    panel = TutorialPanel()
    assert panel.text_scale() == 1.0
    panel.larger_btn.click()
    panel.larger_btn.click()
    assert store["tutorial_text_scale"] == 1.5
    for _ in range(10):
        panel.larger_btn.click()
    assert store["tutorial_text_scale"] == 2.0
    for _ in range(10):
        panel.smaller_btn.click()
    assert store["tutorial_text_scale"] == 1.0
    panel.deleteLater()


def test_buttons_are_narrow_and_have_no_tooltip_like_the_others():
    app = QApplication.instance() or QApplication([])
    panel = TutorialPanel()
    for b in (panel.smaller_btn, panel.larger_btn):
        assert b.maximumWidth() <= 32 and b.toolTip() == ""
    panel.deleteLater()
