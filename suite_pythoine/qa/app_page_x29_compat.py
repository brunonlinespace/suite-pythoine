"""Restore x2.8 App Page source for retained historical source/AST tests.

The x2.9 regression verifies all three permitted changes in the live source,
then checks byte-for-byte reconstruction against the issued x2.8 page.
"""
from __future__ import annotations

X28_PORTABLE = '    open_portable = QPushButton("Open Folder")\n    portable_root = version_info.portable_root\n    open_portable.setEnabled(bool(portable_root and portable_root.is_dir() and not portable_root.is_symlink()))\n    if portable_root is not None:\n        open_portable.clicked.connect(lambda _checked=False, target=portable_root: self.launcher.open_path(target))\n    add_runtime_row("Portable", "Installed" if version_info.has_portable else "Not installed", (launch_portable, open_portable))'
X29_PORTABLE = '    add_runtime_row("Portable", "Installed" if version_info.has_portable else "Not installed", (launch_portable,))'
X28_APPIMAGE = '    appimage_folder = version_info.appimage_path.parent if version_info.appimage_path is not None else None\n    open_appimage = QPushButton("Open Folder")\n    open_appimage.setEnabled(bool(appimage_folder and appimage_folder.is_dir() and not appimage_folder.is_symlink()))\n    if appimage_folder is not None:\n        open_appimage.clicked.connect(lambda _checked=False, target=appimage_folder: self.launcher.open_path(target))\n    add_runtime_row("AppImage", "Installed" if version_info.has_appimage else "Not installed", (launch_appimage, open_appimage))'
X29_APPIMAGE = '    add_runtime_row("AppImage", "Installed" if version_info.has_appimage else "Not installed", (launch_appimage,))'
X28_LABEL = '("New File…", lambda: self.create_file_for_editor(editor), editor.available, ""),'
X29_LABEL = '("Launch", lambda: self.create_file_for_editor(editor), editor.available, ""),'


def x28_application_source(current: str) -> str:
    for previous, changed in ((X28_PORTABLE, X29_PORTABLE),
                              (X28_APPIMAGE, X29_APPIMAGE),
                              (X28_LABEL, X29_LABEL)):
        assert current.count(changed) == 1, changed
        current = current.replace(changed, previous)
    return current
