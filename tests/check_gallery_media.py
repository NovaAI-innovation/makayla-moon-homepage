"""Built Studio + Worker + synthetic provider fixture; no external calls."""
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright
import os
import socket

ROOT = Path(__file__).resolve().parents[1]
BACKEND = Path(os.environ.get("MAKAYLA_API_DIR", "/a0/usr/workdir/backend"))
ESBUILD = BACKEND / "node_modules/.bin/esbuild"

def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]

REF = 'managed-20202020-2020-4020-8020-202020202020'


def run():
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        bundle, dist = Path(temp) / 'worker.mjs', Path(temp) / 'dist'
        port = free_port()
        base = f'http://127.0.0.1:{port}'
        subprocess.run([str(ESBUILD), 'src/index.ts', '--bundle', '--platform=node',
                        '--format=esm', f'--outfile={bundle}'], cwd=BACKEND, check=True)
        subprocess.run([sys.executable, '-I', str(ROOT / 'tools/build.py'), str(dist),
                        f'--api={base}'], cwd=ROOT, check=True)
        with subprocess.Popen(['node', str(ROOT / 'tests/services_cms_harness.mjs'),
                               str(bundle), str(dist), str(port)]) as harness:
            print(f'Gallery fixture PID: {harness.pid}', flush=True)
            try:
                for _ in range(100):
                    try:
                        with urlopen(base + '/v1/content', timeout=1):
                            break
                    except URLError:
                        time.sleep(.1)
                else:
                    raise RuntimeError('Gallery fixture did not start')
                browser = pw.chromium.launch()
                try:
                    for width, height in [(1440, 900), (390, 844)]:
                        run_viewport(browser, base, width, height)
                finally:
                    browser.close()
            finally:
                harness.terminate()
                try:
                    harness.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    harness.kill()
                    harness.wait()


def run_viewport(browser, base, width, height):
    context = browser.new_context(viewport={'width': width, 'height': height})
    context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(base + '/') else route.abort())
    try:
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(base + '/studio.html')
        expect(page.locator('#galleryCmsBox')).to_contain_text('Sign in')
        page.click('#signin')
        page.fill('#signemail', 'owner@example.test')
        page.click('#signgo')
        page.fill('#signcode', '123456')
        page.click('#signgo')
        expect(page.locator('#session')).to_contain_text('Signed in as')
        page.select_option('#galleryCmsForm [name=src]', REF)
        page.get_by_role('button', name='Preview managed photo').click(timeout=4000)
        photo = page.locator('#galleryMediaImage')
        expect(photo).to_be_visible()
        page.wait_for_function("document.querySelector('#galleryMediaImage').naturalWidth === 16")
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
        page.fill('#galleryCmsForm [name=alt]', 'Fixture portrait')
        page.get_by_role('button', name='Save draft', exact=True).click()
        expect(page.locator('#galleryCmsStatus')).to_contain_text('Draft saved')
        public_url = base + '/v1/media/' + REF
        try:
            with urlopen(public_url, timeout=2):
                raise AssertionError('Draft asset was accessible')
        except HTTPError as err:
            assert err.code == 404
        page.click('#galleryPublish')
        expect(page.locator('#galleryCmsStatus')).to_have_text('Publication confirmed.')
        with urlopen(public_url, timeout=2) as response:
            assert response.headers['content-type'] == 'image/webp' and response.read().startswith(b'RIFF')
        page.once('dialog', lambda dialog: dialog.accept())
        page.click('#galleryRemove')
        expect(page.locator('#galleryCmsStatus')).to_have_text('Removal confirmed.')
        try:
            with urlopen(public_url, timeout=2):
                raise AssertionError('Removed asset was accessible')
        except HTTPError as err:
            assert err.code == 404
        assert not errors, errors
        print(f'PASS {width}×{height}: private preview, draft, publish, removal and no horizontal overflow')
    finally:
        context.close()


if __name__ == '__main__':
    run()
