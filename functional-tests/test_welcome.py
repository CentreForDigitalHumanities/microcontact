import re

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.browser_context_args(locale='en-US')
def test_visitor_enters_map(page: Page):
    page.goto('/')

    expect(page).to_have_title('Microcontact')
    expect(page).to_have_url(re.compile(r'/#home$'))
    home = page.locator('#home')
    expect(home.get_by_role('heading', name='Welcome to Microcontact')).to_be_visible()
    image = home.locator('#mapimage')
    expect(image).to_be_visible()
    image.evaluate('img => img.decode()')

    with page.expect_response('**/maps/vt*') as tile:
        home.get_by_role('button', name='Enter', exact=True).click()
    assert tile.value.ok
    expect(page).to_have_url(re.compile(r'/#map$'))
    expect(page.locator('#map').get_by_role('region', name='Map', exact=True)).to_be_visible()
    assert not page.page_errors()
    # A rejected Maps key can still produce a visible map region.
    assert not any(
        'Google Maps JavaScript API error:' in msg.text for msg in page.console_messages()
    ), 'Google Maps reported an API error; check GMAPIKEY.'
