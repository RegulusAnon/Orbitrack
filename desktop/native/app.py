"""OrbitWatch Desktop QtWebEngine entry point (no web server required)."""
from __future__ import annotations
import os
import sys
from pathlib import Path
from PySide6.QtCore import QCoreApplication, QStandardPaths, QUrl
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox

# Keep the packaged UI read-only; user cache is always stored in AppData.
def bundle_path(relative: str) -> Path:
    root = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent.parent))
    return root / relative


def main():
    QCoreApplication.setOrganizationName('Pantheon Team')
    QCoreApplication.setApplicationName('OrbitWatch Desktop')
    app = QApplication(sys.argv)
    app.setApplicationDisplayName('OrbitWatch Desktop')

    from native.catalog import Catalog
    from native.bridge import Bridge

    data_dir = Path(os.environ.get('ORBITWATCH_DATA_DIR') or
                    QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))
    data_dir.mkdir(parents=True, exist_ok=True)
    catalog = Catalog(data_dir, bundle_path('assets/demo.json'))
    bridge = Bridge(catalog, data_dir / 'settings.json')

    window = QMainWindow()
    window.setWindowTitle('OrbitWatch Desktop — Powered by Pantheon Team @ 2026')
    window.resize(1530, 930)
    window.setMinimumSize(920, 660)
    view = QWebEngineView(window)
    view.settings().setAttribute(view.settings().WebAttribute.LocalContentCanAccessFileUrls, True)
    channel = QWebChannel(view.page())
    channel.registerObject('nativeBridge', bridge)
    view.page().setWebChannel(channel)
    window.setCentralWidget(view)
    index = bundle_path('ui-dist/index.html')
    if not index.exists():
        QMessageBox.critical(None, 'Missing frontend',
                             'Run `npm run build` inside frontend/ first to generate ui-dist.')
        return 1
    view.load(QUrl.fromLocalFile(str(index)))
    window.show()
    return app.exec()


if __name__ == '__main__':
    raise SystemExit(main())
