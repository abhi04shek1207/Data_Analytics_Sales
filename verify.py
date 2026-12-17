from playwright.sync_api import sync_playwright
from build import ROOT,clean,generate
import pandas as pd
raw=generate()
df,bad=clean(raw)
assert (len(raw),len(df),len(bad),df.id.nunique())==(6060,6000,12,6000)
assert (df.refund.sum(),df.retained.sum(),df.handling.sum())==(1570000,13291803,68297)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page(viewport={'width':1240,'height':900})
    p.goto((ROOT/'dashboard.html').as_uri())
    assert p.locator('b').first.inner_text()=='6,000'
    p.screenshot(path='preview.png')
    for key,v in [('category','Footwear'),('region','East'),('channel','Direct'),('month','2025-05'),('delivery','Late')]:
        p.select_option('#'+key,v)
    expected=df[(df.category=='Footwear')&(df.region=='East')&(df.channel=='Direct')&df.date.str.startswith('2025-05')&(df.delay>0)]
    with p.expect_download() as info:
        p.click('#download')
    pd.testing.assert_frame_equal(pd.read_csv(info.value.path()),expected.reset_index(drop=True),check_dtype=False)
    p.click('#reset')
    p.locator('input').fill('100')
    assert '13,360,100' in p.inner_text('#scenario')
    b.close()
print('Checks passed')
