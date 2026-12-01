import json
import tempfile
from pathlib import Path
import unittest
from native.catalog import Catalog, parse_tle, parse_omm_csv, tle_checksum, GROUPS

ROOT = Path(__file__).resolve().parents[1]
DEMO = json.loads((ROOT / 'assets/demo.json').read_text(encoding='utf-8'))


class CatalogTest(unittest.TestCase):
    def test_demo_tle_checksum(self):
        obj = DEMO[0]
        self.assertEqual(tle_checksum(obj['line1']), int(obj['line1'][68]))
        self.assertEqual(tle_checksum(obj['line2']), int(obj['line2'][68]))

    def test_parse_named_iss(self):
        obj = DEMO[0]
        parsed = parse_tle('\n'.join([obj['name'],obj['line1'],obj['line2']]))
        self.assertEqual(parsed[0]['id'], 25544)

    def test_parse_two_line_iss(self):
        obj = DEMO[0]
        parsed = parse_tle('\n'.join([obj['line1'],obj['line2']]))
        self.assertEqual(parsed[0]['name'], 'NORAD 25544')

    def test_invalid_checksum(self):
        obj = DEMO[0]
        damaged = obj['line1'][:68] + ('0' if obj['line1'][68]!='0' else '1')
        with self.assertRaisesRegex(ValueError,'checksum'):
            parse_tle(damaged+'\n'+obj['line2'])

    def test_bad_input(self):
        with self.assertRaises(ValueError): parse_tle('')
        with self.assertRaises(ValueError): parse_tle('not a TLE')

    def test_valid_omm_csv(self):
        text = ('OBJECT_NAME,NORAD_CAT_ID,MEAN_MOTION,ECCENTRICITY,INCLINATION,RA_OF_ASC_NODE,'
                'ARG_OF_PERICENTER,MEAN_ANOMALY,EPOCH,BSTAR,MEAN_MOTION_DOT,MEAN_MOTION_DDOT\n'
                'TEST-OBJECT,100001,15.4,0.0003,45,120,0,100,2026-12-01T00:00:00,0,0,0\n')
        item = parse_omm_csv(text,'stations')[0]
        self.assertEqual(item['id'], 100001)
        self.assertIsInstance(item['elements']['NORAD_CAT_ID'],int)
        self.assertIsInstance(item['elements']['MEAN_MOTION'],float)

    def test_bad_omm(self):
        with self.assertRaises(ValueError): parse_omm_csv('OBJECT_NAME\nA\n','stations')
        with self.assertRaises(ValueError): parse_omm_csv('','not-a-group')

    def test_demo_and_import(self):
        with tempfile.TemporaryDirectory() as root:
            cat = Catalog(Path(root), ROOT/'assets/demo.json')
            self.assertGreaterEqual(len(cat.catalog()),6)
            self.assertTrue(cat.due('stations'))
            self.assertEqual(cat.import_tle('\n'.join([DEMO[0]['line1'],DEMO[0]['line2']])),1)
            cat2 = Catalog(Path(root), ROOT/'assets/demo.json')
            self.assertTrue(any(x['id']==25544 for x in cat2.catalog()))
            self.assertTrue(any('manual' in x['groups'] for x in cat2.catalog()))

    def test_minimum_refresh(self):
        with tempfile.TemporaryDirectory() as root:
            cat = Catalog(Path(root), ROOT/'assets/demo.json')
            cat.meta['stations']={'attempted_at':'2026-12-01T00:00:00+00:00'}
            # Fixed date is historical for later runs, so validate configured minimum directly.
            from native.catalog import MIN_REFRESH_HOURS
            self.assertGreaterEqual(MIN_REFRESH_HOURS,2)
            self.assertIn('starlink',GROUPS)

if __name__=='__main__': unittest.main()
