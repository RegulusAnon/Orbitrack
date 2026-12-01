"""Minimal QWebChannel bridge. Only allowlisted actions; never evaluate JS input.

Everything remains local. Network fetching occurs in a worker thread and exposes
only bounded CelesTrak group names: no arbitrary URL, no listening HTTP server.
"""
import json
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, QTimer, Signal, Slot
from PySide6.QtWidgets import QFileDialog

from native.catalog import Catalog, GROUPS


class WorkerEvents(QObject):
    done = Signal(str)


class RefreshWorker(QRunnable):
    def __init__(self, catalog: Catalog, group: str):
        super().__init__()
        self.catalog = catalog
        self.group = group
        self.signals = WorkerEvents()

    def run(self):
        try:
            payload = self.catalog.refresh(self.group)
        except Exception as ex:
            payload = {'group': self.group, 'status': 'error', 'error': f'Unexpected worker failure: {str(ex)[:140]}'}
        self.signals.done.emit(json.dumps(payload))


class Bridge(QObject):
    nativeEvent = Signal(str)  # JSON messages: {type: 'catalog'|'refresh', ...}

    def __init__(self, catalog: Catalog, settings_path: Path):
        super().__init__()
        self.catalog = catalog
        self.settings_path = settings_path
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(2)
        self.pending: set[str] = set()
        self.workers = []
        self.settings = {'refresh_hours': 3, 'auto_update': True,
                         'observer_lat': -22.9068, 'observer_lon': -43.1729,
                         'theme': 'dark', 'last_group': 'stations'}
        if settings_path.exists():
            try:
                value = json.loads(settings_path.read_text(encoding='utf-8'))
                self.settings.update({k: v for k, v in value.items() if k in self.settings})
            except (OSError, ValueError):
                pass
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.auto_refresh)
        self.timer.start(30 * 60 * 1000)
        QTimer.singleShot(1800, self.auto_refresh)

    @Slot(result=str)
    def bootstrap(self):
        return json.dumps({'records': self.catalog.catalog(), 'groups': self.catalog.groups(),
                           'settings': self.settings}, ensure_ascii=False)

    @Slot(str, result=str)
    def saveSettings(self, raw: str):
        try:
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError('Expected JSON object')
            if 'refresh_hours' in data:
                hours = float(data['refresh_hours'])
                if not 2 <= hours <= 168:
                    raise ValueError('Refresh period must be 2–168 h')
                self.settings['refresh_hours'] = hours
            if 'auto_update' in data:
                self.settings['auto_update'] = bool(data['auto_update'])
            for key, lower, upper in [('observer_lat', -90, 90), ('observer_lon', -180, 180)]:
                if key in data:
                    number = float(data[key])
                    if not lower <= number <= upper:
                        raise ValueError(f'Invalid {key}')
                    self.settings[key] = number
            for key in ('theme', 'last_group'):
                if key in data:
                    if key == 'theme' and data[key] in ('light', 'dark'):
                        self.settings[key] = data[key]
                    if key == 'last_group' and data[key] in GROUPS:
                        self.settings[key] = data[key]
            tmp = self.settings_path.with_suffix('.tmp')
            tmp.write_text(json.dumps(self.settings, indent=2), encoding='utf-8')
            tmp.replace(self.settings_path)
            return json.dumps({'ok': True})
        except (ValueError, TypeError, OSError) as ex:
            return json.dumps({'ok': False, 'error': str(ex)})

    @Slot(str, result=str)
    def importTle(self, value: str):
        try:
            count = self.catalog.import_tle(value)
            self.nativeEvent.emit(json.dumps({'type': 'catalog', 'records': self.catalog.catalog(),
                                        'groups': self.catalog.groups()}, ensure_ascii=False))
            return json.dumps({'ok': True, 'count': count})
        except (ValueError, OSError) as ex:
            return json.dumps({'ok': False, 'error': str(ex)})

    @Slot(result=str)
    def importFile(self):
        filename, _ = QFileDialog.getOpenFileName(None, 'Import TLE', '',
                                                  'Orbit elements (*.tle *.txt);;Text files (*.txt);;All files (*)')
        if not filename:
            return json.dumps({'ok': False, 'cancelled': True})
        try:
            file = Path(filename)
            if file.stat().st_size > 2_000_000:
                raise ValueError('TLE file exceeds 2 MB')
            return self.importTle(file.read_text(encoding='utf-8-sig'))
        except (OSError, UnicodeError, ValueError) as ex:
            return json.dumps({'ok': False, 'error': str(ex)})

    @Slot(str, result=str)
    def updateGroup(self, group: str):
        if group not in GROUPS:
            return json.dumps({'ok': False, 'error': 'Unsupported group'})
        if group in self.pending:
            return json.dumps({'ok': True, 'status': 'already_pending'})
        if not self.catalog.due(group, self.settings['refresh_hours']):
            return json.dumps({'ok': True, 'status': 'cached',
                               'minimum_hours': self.settings['refresh_hours']})
        self.pending.add(group)
        worker = RefreshWorker(self.catalog, group)
        self.workers.append(worker)
        worker.signals.done.connect(lambda result, w=worker: self._finish(w, result))
        self.pool.start(worker)
        return json.dumps({'ok': True, 'status': 'started'})

    def _finish(self, worker, result):
        try:
            data = json.loads(result)
            self.pending.discard(data['group'])
            self.nativeEvent.emit(json.dumps({'type': 'refresh', 'result': data,
                                        'records': self.catalog.catalog(),
                                        'groups': self.catalog.groups()}, ensure_ascii=False))
        finally:
            self.workers = [w for w in self.workers if w is not worker]

    def auto_refresh(self):
        if self.settings.get('auto_update'):
            self.updateGroup('stations')
            self.updateGroup('gps-ops')
            # Other groups are optional/on-demand to reduce CelesTrak traffic.
            group = self.settings.get('last_group', 'stations')
            if group not in ('stations', 'gps-ops'):
                self.updateGroup(group)
