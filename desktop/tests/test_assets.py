import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_all_screens_have_required_footer():
    html=(ROOT/'frontend/index.html').read_text(encoding='utf-8')
    assert html.count('Powered by Pantheon Team @ 2026') >= 2


def test_packaged_globe_texture():
    assert (ROOT/'frontend/public/earth.jpg').stat().st_size > 100000


def test_offline_demo_disclosed():
    demo=json.loads((ROOT/'assets/demo.json').read_text(encoding='utf-8'))
    assert any('HISTORICAL' in x['name'] for x in demo)
    assert any('SYNTHETIC' in x['source'] for x in demo)


def test_build_script():
    script=(ROOT/'scripts/build.ps1').read_text(encoding='utf-8')
    assert '--onefile' in script and 'ui-dist' in script and 'assets' in script
