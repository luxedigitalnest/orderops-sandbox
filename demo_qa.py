import threading,json,urllib.request
from pathlib import Path
from demo_server import Handler
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
s=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}'
try:
    with urllib.request.urlopen(url+'/api/run?seed=44&difficulty=hard&policy=reference') as r:assert json.load(r)['passed']
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge',headless=True)
        for width,height,name in [(1280,920,'desktop'),(390,844,'mobile')]:
            page=b.new_page(viewport={'width':width,'height':height})
            failures=[];external=[]
            page.on('pageerror',lambda e:failures.append(str(e)))
            page.on('request',lambda r:external.append(r.url) if not r.url.startswith(url) else None)
            page.goto(url); page.get_by_text('PASS — evidence verified').wait_for()
            assert page.locator('#metrics .metric').count()==3
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.screenshot(path=f'artifacts/demo-{name}.png',full_page=True)
            page.locator('#policy').select_option('cheat');page.locator('#run').click()
            page.get_by_text('FAIL — no valid completion').wait_for()
            assert page.locator('#trace tr').count()==1
            assert not failures and not external,(failures,external)
            page.close()
        b.close()
    print('PASS: API; desktop/mobile render; reference and cheat interaction; zero external requests or JS errors; no horizontal overflow.')
finally:
    s.shutdown();s.server_close()

