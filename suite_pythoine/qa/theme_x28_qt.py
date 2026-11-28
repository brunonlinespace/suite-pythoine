"""Optional real-Qt offscreen smoke for x2.8 (not part of the Qt-free gate).

Run on a PyQt6-equipped Linux host:
QT_QPA_PLATFORM=offscreen python3 -m suite_pythoine.qa.theme_x28_qt
This simulates Qt palette resets; a KDE session must separately test actual
Light/Dark system changes and native widget painting.
"""
from __future__ import annotations

import os
import sys


def run() -> None:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtGui import QPalette, QColor
    from PyQt6.QtCore import QEvent
    from PyQt6.QtWidgets import QApplication, QLabel, QPushButton, QWidget
    from suite_pythoine.ui.shell.suite_theme import apply_theme, theme_palette_matches
    from suite_pythoine.ui.shell.theme_guard import AppearanceThemeGuard
    from suite_pythoine.ui.diagnostic_helpers import _style_destructive_button

    app = QApplication.instance() or QApplication(["suite-x28-theme-smoke"])
    for theme, accent in (("dark", "#F08A24"), ("light", "#C05800")):
        apply_theme(app, theme)
        p = app.palette()
        disabled = QPalette.ColorGroup.Disabled
        assert p.color(QPalette.ColorRole.Highlight) == QColor(accent)
        assert p.color(disabled, QPalette.ColorRole.Highlight) != QColor(accent)
        assert p.color(disabled, QPalette.ColorRole.Link) != p.color(QPalette.ColorRole.Link)
        assert p.color(disabled, QPalette.ColorRole.ButtonText) != p.color(QPalette.ColorRole.ButtonText)
        button = QPushButton("Remove")
        _style_destructive_button(button)
        button.setEnabled(False)
        assert "QPushButton:disabled" in button.styleSheet()
        assert button.palette().color(disabled, QPalette.ColorRole.ButtonText) == p.color(disabled, QPalette.ColorRole.ButtonText)
        button.close()
        print(f"PASS: real Qt {theme} enabled/disabled palette and danger style")

    class Config:
        value="dark"
        def get(self,key,default=None): return self.value
        def set(self,*args,**kwargs): raise AssertionError("theme restore saved preferences")
    class Surface:
        def __init__(self): self.count=0
        def refresh_theme(self): self.count+=1
    class Window(QWidget):
        def __init__(self):
            super().__init__()
            self._closing=False
            self.config=Config()
            self.dashboard=Surface()
            self._sidebar_launcher=Surface()
            self.dev_status_badge=QLabel("DEV",self)
            self.dev_sidebar_badge=QLabel("DEV",self)
    window=Window()
    guard=AppearanceThemeGuard(window)
    apply_theme(app,"dark")
    app.processEvents()
    assert theme_palette_matches(app,"dark")
    # A native palette overwrite must be corrected without restart.
    app.setPalette(app.style().standardPalette())
    guard.eventFilter(window,QEvent(QEvent.Type.PaletteChange))
    for _ in range(5): app.processEvents()
    assert theme_palette_matches(app,"dark"), "Explicit theme not restored after palette reset"
    assert window.dashboard.count>0 and window._sidebar_launcher.count>0
    print("PASS: real Qt palette-reset persistence, dashboard and launcher repaint")
    window.config.value="system"
    apply_theme(app,"system")
    guard._system_scheme_changed()
    for _ in range(5): app.processEvents()
    assert app.palette().color(QPalette.ColorRole.Window) == app.style().standardPalette().color(QPalette.ColorRole.Window)
    print("PASS: real Qt native System appearance")
    window.close()


if __name__ == "__main__":
    try:
        run()
    except ImportError as exc:
        print(f"Cannot run Qt test: {exc}",file=sys.stderr)
        sys.exit(2)
