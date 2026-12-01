"""Offline-first orbital element catalog and CelesTrak CSV importer.

Only CelesTrak's allowlisted HTTPS endpoint is contacted. This module has no Qt
imports so the parser, persistence and update policy can be unit-tested alone.
"""
from __future__ import annotations

import csv
import io
import json
import os
import threading
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

GROUPS = {
    'stations': 'Space stations', 'gps-ops': 'GPS operational',
    'visual': 'Bright satellites', 'weather': 'Weather satellites',
    'science': 'Science satellites', 'starlink': 'Starlink',
    'oneweb': 'OneWeb', 'amateur': 'Amateur radio',
    'galileo': 'Galileo', 'geo': 'Geostationary',
}
CELESTRAK_URL = 'https://celestrak.org/NORAD/elements/gp.php'
NUMERIC = {'MEAN_MOTION', 'ECCENTRICITY', 'INCLINATION', 'RA_OF_ASC_NODE',
           'ARG_OF_PERICENTER', 'MEAN_ANOMALY', 'BSTAR', 'MEAN_MOTION_DOT',
           'MEAN_MOTION_DDOT'}
INTEGER = {'NORAD_CAT_ID', 'ELEMENT_SET_NO', 'REV_AT_EPOCH', 'EPHEMERIS_TYPE'}
MAX_ROWS = 18000
MAX_BYTES = 10_000_000
MIN_REFRESH_HOURS = 2  # CelesTrak usage policy. Do NOT bypass on "refresh".


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def infer_operator(name: str) -> str:
    """Heuristic display hint, not an authenticated operator registry."""
    value = name.upper()
    mapping = (
        ('STARLINK', 'SpaceX'), ('ONEWEB', 'Eutelsat OneWeb'),
        ('GPS', 'US Space Force'), ('GLONASS', 'Roscosmos'),
        ('GALILEO', 'EU / EUSPA'), ('BEIDOU', 'China / BDS'),
        ('NOAA', 'NOAA'), ('GOES', 'NOAA'), ('SENTINEL', 'ESA'),
        ('IRIDIUM', 'Iridium'), ('ISS', 'International partnership'),
        ('HST', 'NASA / ESA'), ('TIANGONG', 'CMSA'),
    )
    return next((operator for prefix, operator in mapping if value.startswith(prefix)), 'Unknown')


def tle_checksum(line: str) -> int:
    return (sum(int(ch) for ch in line[:68] if ch.isdigit()) + line[:68].count('-')) % 10


def norad_from_tle(field: str) -> int:
    if field.isdigit():
        return int(field)
    alphabet = '0123456789ABCDEFGHJKLMNPQRSTUVWXYZ'
    if len(field) == 5 and field[0] in alphabet[10:] and field[1:].isdigit():
        return alphabet.index(field[0]) * 10000 + int(field[1:])
    raise ValueError('Invalid TLE NORAD ID')


def parse_tle(text: str) -> list[dict]:
    if len(text.encode('utf-8')) > 2_000_000:
        raise ValueError('TLE import exceeds 2 MB')
    lines = [s.strip() for s in text.splitlines() if s.strip() and not s.lstrip().startswith('#')]
    if not lines:
        raise ValueError('No TLE lines found')
    output = []
    i = 0
    while i < len(lines):
        if lines[i].startswith('1 '):
            name = ''
        else:
            name = lines[i].removeprefix('0 ').strip()
            i += 1
        if i + 1 >= len(lines):
            raise ValueError('Incomplete TLE pair')
        line1, line2 = lines[i], lines[i + 1]
        i += 2
        if len(line1) < 69 or len(line2) < 69 or not line1.startswith('1 ') or not line2.startswith('2 '):
            raise ValueError('TLE lines must be at least 69 characters and start with 1 / 2')
        if not all(line[68].isdigit() and tle_checksum(line) == int(line[68]) for line in (line1, line2)):
            raise ValueError('TLE checksum failed')
        if line1[2:7] != line2[2:7]:
            raise ValueError('TLE NORAD IDs do not match')
        identifier = norad_from_tle(line1[2:7])
        name = name or f'NORAD {identifier}'
        output.append({'id': identifier, 'name': name[:128], 'source': 'Manual TLE',
                       'format': 'tle', 'line1': line1, 'line2': line2,
                       'epoch': '', 'groups': ['manual'], 'operator': infer_operator(name)})
        if len(output) > 1000:
            raise ValueError('Maximum 1000 TLE records per import')
    return output


def parse_omm_csv(text: str, group: str) -> list[dict]:
    if group not in GROUPS:
        raise ValueError('Unknown group')
    output = []
    for row in csv.DictReader(io.StringIO(text)):
        if len(output) >= MAX_ROWS:
            break
        try:
            omm = dict(row)
            for key in NUMERIC:
                omm[key] = float(omm.get(key) or 0)
            for key in INTEGER:
                omm[key] = int(omm.get(key) or 0)
            if not (omm['NORAD_CAT_ID'] > 0 and omm['MEAN_MOTION'] > 0
                    and 0 <= omm['ECCENTRICITY'] < 1 and omm.get('EPOCH')):
                continue
            name = str(omm.get('OBJECT_NAME') or f'NORAD {omm["NORAD_CAT_ID"]}')[:128]
            output.append({'id': omm['NORAD_CAT_ID'], 'name': name,
                           'source': 'CelesTrak', 'format': 'omm', 'epoch': omm['EPOCH'],
                           'elements': omm, 'groups': [group], 'operator': infer_operator(name)})
        except (ValueError, KeyError, TypeError):
            continue
    if not output:
        raise ValueError('No valid orbital elements in CelesTrak CSV')
    return output


class Catalog:
    """Atomic local cache with durable, bounded, no-bypass upstream refreshes."""
    def __init__(self, directory: Path, demo_path: Path):
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)
        self.file = directory / 'catalog.json'
        self.lock = threading.RLock()
        self.by_group: dict[str, list[dict]] = {}
        self.meta: dict[str, dict] = {}
        self.manual: list[dict] = []
        self.demo = json.loads(demo_path.read_text(encoding='utf-8'))
        if self.file.exists():
            try:
                saved = json.loads(self.file.read_text(encoding='utf-8'))
                self.by_group = saved.get('by_group', {})
                self.meta = saved.get('meta', {})
                self.manual = saved.get('manual', [])
            except (ValueError, OSError, TypeError):
                # Do not delete, rename or overwrite an unreadable user's cache.
                self.file = directory / 'catalog-recovered.json'

    def _save(self):
        with self.lock:
            tmp = self.file.with_suffix('.tmp')
            tmp.write_text(json.dumps({'by_group': self.by_group, 'meta': self.meta,
                                       'manual': self.manual}, ensure_ascii=False), encoding='utf-8')
            os.replace(tmp, self.file)

    def catalog(self) -> list[dict]:
        with self.lock:
            records = {r['id']: {**r, 'groups': list(r['groups'])} for r in self.demo}
            for group_entries in self.by_group.values():
                for item in group_entries:
                    old = records.get(item['id'])
                    groups = sorted(set((old or {}).get('groups', []) + item['groups']))
                    # Prefer fresh OMM to historical demo or older cached sets.
                    if old is None or item.get('epoch', '') >= old.get('epoch', ''):
                        records[item['id']] = {**item, 'groups': groups}
                    else:
                        old['groups'] = groups
            for item in self.manual:
                records[item['id']] = item
            return sorted(records.values(), key=lambda item: item['name'].casefold())

    def groups(self) -> list[dict]:
        with self.lock:
            return [{'slug': slug, 'label': label, 'count': len(self.by_group.get(slug, [])),
                     'updated': self.meta.get(slug, {}).get('fetched_at'),
                     'status': self.meta.get(slug, {}).get('error')}
                    for slug, label in GROUPS.items()]

    def import_tle(self, text: str) -> int:
        items = parse_tle(text)
        with self.lock:
            combined = {item['id']: item for item in self.manual}
            combined.update({item['id']: item for item in items})
            self.manual = list(combined.values())
            self._save()
        return len(items)

    def due(self, group: str, min_hours: float = MIN_REFRESH_HOURS) -> bool:
        if group not in GROUPS:
            raise ValueError('Unsupported CelesTrak group')
        timestamp = self.meta.get(group, {}).get('attempted_at')
        if not timestamp:
            return True
        try:
            return datetime.now(timezone.utc) - datetime.fromisoformat(timestamp) >= timedelta(hours=max(MIN_REFRESH_HOURS, min_hours))
        except ValueError:
            return True

    def refresh(self, group: str) -> dict:
        """Worker-thread method. Never call in the UI thread."""
        with self.lock:
            if not self.due(group):
                return {'group': group, 'status': 'cached', 'count': len(self.by_group.get(group, []))}
            self.meta.setdefault(group, {})['attempted_at'] = now_iso()
            self._save()
        url = CELESTRAK_URL + '?' + urlencode({'GROUP': group.upper(), 'FORMAT': 'CSV'})
        request = Request(url, headers={
            'User-Agent': 'OrbitWatchDesktop/1.0 (personal desktop visualization)',
            'Accept': 'text/csv', 'Accept-Encoding': 'identity'})
        try:
            with urlopen(request, timeout=25) as response:
                if response.status != 200 or response.url.split('?')[0] != CELESTRAK_URL:
                    raise ValueError('Unexpected upstream status or redirect')
                payload = response.read(MAX_BYTES + 1)
            if len(payload) > MAX_BYTES:
                raise ValueError('Upstream CSV exceeds size limit')
            parsed = parse_omm_csv(payload.decode('utf-8-sig'), group)
            with self.lock:
                self.by_group[group] = parsed
                self.meta[group] = {'attempted_at': now_iso(), 'fetched_at': now_iso(), 'error': None}
                self._save()
            return {'group': group, 'status': 'updated', 'count': len(parsed)}
        except (HTTPError, URLError, ValueError, UnicodeError, TimeoutError, OSError) as ex:
            with self.lock:
                self.meta[group]['error'] = f'{type(ex).__name__}: {str(ex)[:160]}'
                self._save()
            return {'group': group, 'status': 'error', 'error': self.meta[group]['error'],
                    'count': len(self.by_group.get(group, []))}
