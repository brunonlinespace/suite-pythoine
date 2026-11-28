"""Optional real-PyQt6 offscreen shutdown smoke; run on the target Linux host.

QT_QPA_PLATFORM=offscreen python3 -m suite_pythoine.qa.theme_x210_qt

This checks Qt object/timer/signal teardown in actual PyQt6. A real KDE
Wayland run of Suite is still needed to verify the reported SIGSEGV is gone.
"""
from __future__ import annotations

import os


def run() -> None:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication, QWidget, QLabel
    from suite_pythoine.ui.shell.theme_guard import AppearanceThemeGuard
    from suite_pythoine.ui.shell.suite_theme import apply_theme

    app = QApplication.instance() or QApplication(["suite-x210-qt-shutdown"])

    class Config:
        def get(self, key, default=None):
            return "dark"

    class Surface:
        def refresh_theme(self):
            pass

    class Window(QWidget):
        def __init__(self):
            super().__init__()
            self._closing = False
            self.config = Config()
            self.dashboard = Surface()
            self._sidebar_launcher = Surface()
            self.dev_status_badge = QLabel("DEV", self)
            self.dev_sidebar_badge = QLabel("DEV", self)
            app.installEventFilter(self)
            self.guard = AppearanceThemeGuard(self)

        def closeEvent(self, event):
            self._closing = True
            self.guard.shutdown()
            app.removeEventFilter(self)
            super().closeEvent(event)

    for _ in range(30):
        window = Window()
        apply_theme(app, "dark")
        window.guard._system_scheme_changed()
        assert window.guard._restore_timer.isActive()
        window.close()  # Also exercises a no-app.exec packaging-style close.
        assert not window.guard._active
        assert not window.guard._restore_timer.isActive()
        app.processEvents()
        window.deleteLater()
        app.processEvents()
    print("PASS: 30 real Qt close/restore-timer shutdown cycles")


if __name__ == "__main__":
    run()
