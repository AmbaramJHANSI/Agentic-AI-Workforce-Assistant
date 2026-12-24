"""Run against a fresh local demo server. Uses the demo plan."""
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv('CHROME'))
    t = b.new_page()
    t.set_default_timeout(8000)
    t.goto('http://127.0.0.1:8000')
    t.get_by_text('Recommend courses', exact=False).click()
    t.get_by_text('+ Add to plan').first.click()
    t.get_by_text('My plan · 1').wait_for()
    t.reload()
    t.get_by_text('Remove from plan').click()
    t.get_by_text('My plan · 0').wait_for()
    t.set_viewport_size({'width':375,'height':800})
    t.get_by_text('When can I work from home?').click()
    t.locator('summary').first.wait_for()
    assert 'H03' in t.locator('summary').first.inner_text()
    assert t.evaluate('document.body.scrollWidth') <= 375
    b.close()
    print('Browser checks passed')
