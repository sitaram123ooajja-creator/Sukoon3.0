from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);ctx=b.new_context(accept_downloads=True,viewport={'width':1300,'height':900});g=ctx.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.on('dialog',lambda d:d.accept())
    g.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    g.goto('http://localhost:8125/');g.wait_for_timeout(1500);g.set_input_files('#file','vt/beep12.wav');g.wait_for_timeout(1200);g.evaluate("$('auto').checked=false;gotoTab('vt')")
    g.click('#vtig');g.evaluate("$('useIntro').checked=false;$('useOutro').checked=false");g.set_input_files('#vtdir','vt/sync');g.wait_for_timeout(1500);g.click('#vtgo');g.wait_for_timeout(1500)
    print(g.evaluate("VT.items.map(i=>[i.name,i.t0,i.t1])"))
    with g.expect_download(timeout=300000) as d:g.click('#vtexs')
    d.value.save_as('vt/sync_out.mp4');print(g.inner_text('#status'),errs,g.evaluate('expF.wcInfo'));b.close()
