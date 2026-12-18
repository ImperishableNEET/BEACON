from pathlib import Path
from base64 import b64encode
from html import escape
from notices import distribution_notices
def encoded(path):
 return b64encode(Path(path).read_bytes()).decode()
html=Path('web/player.html').read_text(encoding='utf8')
import json
preset_text=Path('game.c').read_text().split('shortcuts[]={')[1].split('};')[0]
html=html.replace('@@PRESETS@@',json.dumps(json.loads('['+preset_text+']')))
notices=distribution_notices()
Path('Beacon-NOTICES.txt').write_bytes(notices.encode('utf8'))
for key,value in dict(NOTICES=escape(notices),ROM=encoded('Beacon.sfc'),WASM=encoded('web/vendor/snes9x.wasm'),CORE=Path('web/vendor/snes9x.js').read_text(),BASE=Path('web/snes-base.js').read_text()).items():
 html=html.replace('@@'+key+'@@',value)
Path('Beacon.html').write_bytes(html.encode('utf8'))
