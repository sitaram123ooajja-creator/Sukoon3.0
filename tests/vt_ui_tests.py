from playwright.sync_api import sync_playwright
import json,sys,base64,hashlib
R=[]
def ok(n,c,x=''):R.append((n,bool(c)));print(('PASS ' if c else 'FAIL ')+n,x)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);ctx=b.new_context(viewport={'width':1300,'height':1000});g=ctx.new_page();errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and errs.append('C:'+m.text))
    g.on('dialog',lambda d:d.accept())
    g.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    g.goto('http://localhost:8125/');g.wait_for_timeout(1500)
    g.set_input_files('#file','vt/audio16.wav');g.wait_for_timeout(1200)
    g.evaluate("gotoTab('vt')");g.click('#vtig')
    g.set_input_files('#vtdir','vt/folder');g.wait_for_timeout(2000);g.click('#vtgo');g.wait_for_timeout(2500)
    def hsh(t):
        g.evaluate(f"media.pause();media.currentTime={t}");g.wait_for_timeout(450)
        return hashlib.md5(base64.b64decode(g.evaluate("cv.toDataURL('image/png')").split(',')[1])).hexdigest()
    # determinism after play / seek history
    h1=hsh(2.0);g.evaluate("media.currentTime=0;media.play()");g.wait_for_timeout(800);g.evaluate("media.pause()");h0=hsh(7.3);h2=hsh(2.0);ok('deterministic seek/replay (t=2.0 same hash)',h1==h2)
    # global toggle OFF/ON
    base=hsh(2.0);g.evaluate("document.getElementById('vtOnVis').click()");hoff=hsh(2.0);g.evaluate("document.getElementById('vtOnVis').click()");hon=hsh(2.0)
    ok('Imported Visuals OFF changes frame',hoff!=base);ok('ON restores identical frame + data kept',hon==base and g.evaluate("VT.items.length")==8)
    # individual toggle
    g.evaluate("VT.items[0].en=false;vtAfter(true)");hi=hsh(2.0);g.evaluate("VT.items[0].en=true;vtAfter(true)");hr=hsh(2.0);ok('individual OFF/ON',hi!=base and hr==base)
    # Motion graphics toggle effect (slow-zoom disabled => frame differs at mid)
    g.evaluate("document.getElementById('vtOnMg').click()");hm=hsh(2.0);g.evaluate("document.getElementById('vtOnMg').click()");ok('Motion Graphics toggle affects effect',hm!=base)
    g.evaluate("document.getElementById('vtOnKf').click()");hk=hsh(7.0);g.evaluate("document.getElementById('vtOnKf').click()");hk2=hsh(7.0);ok('Keyframes toggle affects keyframed visual',hk!=hk2)
    # spec example numbers
    r=g.evaluate("""()=>{const it=vtDef({t0:0,t1:5,fx:{en:true,pre:'slow-zoom',ent:'fade',ext:'none',I:1,sp:1,dur:0,ed:.5,xd:.5}});const o={};const out={};for(const t of[0,.5,5]){vtState(it,t,o);out[t]=[+o.s.toFixed(3),+o.o.toFixed(3)]}return out}""")
    print(r);ok('spec example slow zoom 5s',r['0']==[1,0] and abs(r['0.5'][0]-1.03)<.005 and r['0.5'][1]==1 and abs(r['5'][0]-1.12)<.001 and r['5'][1]==1)
    # fps independence: state is pure function of t
    ok('effect pure function of time',g.evaluate("(()=>{const it=VT.items[0],a={},b={};vtState(it,1.234,a);for(let i=0;i<5;i++)vtState(VT.items[1],.1*i,{});vtState(it,1.234,b);return JSON.stringify(a)==JSON.stringify(b)})()"))
    # 13 presets run without NaN
    ok('13 presets finite',g.evaluate("Object.keys(VTPRE).length===13&&Object.keys(VTPRE).every(k=>{const it=vtDef({t0:0,t1:6,fx:{en:true,pre:k,ent:'fade',ext:'fade',I:1,sp:1,dur:0,ed:.5,xd:.5}}),o={};for(let t=0;t<=6;t+=.25){vtState(it,t,o);if(![o.s,o.x,o.y,o.r,o.o].every(isFinite))return false}return true})"))
    # beyond audio warn + trim
    g.evaluate("VT.items[3].t1=20;vtAfter(true)");rep=g.inner_text('#vtrep');ok('beyond-audio warning',('audio' in rep and '20' in rep));
    t1=g.evaluate("VT.items[3].t1");g.click('#vttrim');ok('trim only on click',g.evaluate("VT.items[3].t1")==16 and t1==20)
    # drag block in timeline
    g.evaluate("document.getElementById('vtlanes').scrollIntoView({block:'center'})");g.wait_for_timeout(300)
    g.evaluate("vtSel(VT.items[2].id)");box=g.query_selector('.vtblk[data-id="%s"]'%g.evaluate("VT.items[2].id")).bounding_box();pps=g.evaluate("VT.pps")
    g.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);g.mouse.down();g.mouse.move(box['x']+box['width']/2+pps*1.0,box['y']+box['height']/2,steps=6);g.mouse.up();g.wait_for_timeout(200)
    t0,t1_=g.evaluate("[VT.items[2].t0,VT.items[2].t1]");print('dragged',t0,t1_,'pps',pps);ok('drag moves visual ~+1s keeping duration',abs(t0-10)<.2 and abs((t1_-t0)-3)<.01)
    g.evaluate("VT.items[2].t0=9;VT.items[2].t1=12;vtAfter(true)")
    # resize right handle
    box=g.query_selector('.vtblk[data-id="%s"] .h.r'%g.evaluate("VT.items[2].id")).bounding_box()
    g.mouse.move(box['x']+4,box['y']+10);g.mouse.down();g.mouse.move(box['x']+4+pps*.5,box['y']+10,steps=5);g.mouse.up();ok('resize end handle',abs(g.evaluate("VT.items[2].t1")-12.5)<.2)
    g.evaluate("VT.items[2].t1=12;vtAfter(true)")
    # scrub on ruler
    rb=g.query_selector('.vtruler').bounding_box();g.mouse.click(rb['x']+pps*6.0,rb['y']+8);g.wait_for_timeout(300);ok('ruler scrub',abs(g.evaluate("media.currentTime")-6.0)<.35,g.evaluate("media.currentTime"))
    # frame step
    g.evaluate("media.pause();media.currentTime=3");g.click('#vtstepf');ok('frame step +1/30',abs(g.evaluate("media.currentTime")-(3+1/30))<.01)
    # video placement
    g.evaluate("(()=>{const v=VT.items.find(i=>i.name==='clip.mp4');vtSel(v.id)})()");g.click('#vtplace');g.evaluate("(()=>{const v=VT.items.find(i=>i.name==='clip.mp4');v.t0=12.5;v.t1=15.5;v.fit='cover';vtAfter(true)})()")
    g.evaluate("media.currentTime=12.6;media.play()");g.wait_for_timeout(300);a1=hashlib.md5(base64.b64decode(g.evaluate("cv.toDataURL('image/png')").split(',')[1])).hexdigest();g.wait_for_timeout(1200);a2=hashlib.md5(base64.b64decode(g.evaluate("cv.toDataURL('image/png')").split(',')[1])).hexdigest();vt=g.evaluate("(()=>{const r=VTR.get(VT.items.find(i=>i.name==='clip.mp4').id);return r&&r.vid?[r.ready,r.vid.currentTime,r.vid.paused]:null})()");print('video',vt)
    ok('video visual plays in sync (frames change, clock follows)',a1!=a2 and vt and vt[0] and vt[1]>1.0 and not vt[2])
    g.evaluate("media.pause()")
    # safe area
    g.check('#vtsafe');ok('safe overlay visible',g.evaluate("!document.getElementById('vtsafe-o').hidden"));g.uncheck('#vtsafe')
    # persistence reload
    g.wait_for_timeout(800);n=g.evaluate("VT.items.length");pj=g.evaluate("JSON.stringify(vtExport())");pg=ctx.new_page();pg.on('dialog',lambda d:d.accept());pg.route('https://fonts.googleapis.com/**',lambda r:r.abort());pg.goto('http://localhost:8125/');pg.wait_for_timeout(2500)
    ok('reload restores items (IndexedDB)',pg.evaluate("VT.items.length")==n,pg.evaluate("VT.items.length"));
    pg.set_input_files('#file','vt/audio16.wav');pg.wait_for_timeout(1200);pg.evaluate("media.pause();media.currentTime=2.0");pg.wait_for_timeout(1200)
    h_r=hashlib.md5(base64.b64decode(pg.evaluate("cv.toDataURL('image/png')").split(',')[1])).hexdigest();print('same size canvas?',pg.evaluate("[cv.width,cv.height]"))
    ok('restored visual renders after reload (non-empty frame)',pg.evaluate("(()=>{const d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;let s=0;for(let i=0;i<d.length;i+=4000)s+=d[i]+d[i+1]+d[i+2];return s>0})()"))
    pg.close()
    print('errs',errs);print(sum(1 for _,c in R if c),'/',len(R));b.close()
