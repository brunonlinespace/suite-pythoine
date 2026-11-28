"""Reverse only x2.10's approved SuiteWindow close-time Qt filter cleanup."""
from __future__ import annotations

ORIGINAL = """        self._closing = True
        self.watcher.stop()
"""
UPDATED = """        self._closing = True
        self._appearance_theme_guard.shutdown()
        app = QApplication.instance()
        if app is not None:
            try:
                app.removeEventFilter(self)
            except RuntimeError:
                pass
        self.watcher.stop()
"""


def x29_app_source(source: str) -> str:
    assert source.count(UPDATED) == 1, 'x2.10 close-time cleanup altered or missing'
    return source.replace(UPDATED, ORIGINAL, 1)
