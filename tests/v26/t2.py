import asyncio,sys,json,time,urllib.request
sys.path.insert(0,'/tmp/g26')
import t1
from t1 import *
PORT=8263
def ctl(**k):
    q='&'.join(f'{a}={b}' for a,b in k.items());return json.load(urllib.request.urlopen('http://localhost:9302/__ctl?'+q))
async def np(pw):
    b=await pw.chromium.launch();ctx=await b.new_context(viewport={'width':1100,'height':900});pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));reqs=[];pg.on('request',lambda r:reqs.append(r.url))
    await ctx.route('**/api.groq.com/**',mock.handle_factory())
    await pg.goto(f'http://localhost:{PORT}/index.html');await pg.wait_for_timeout(800)
    await pg.evaluate("()=>{$('key').value='test-key-123';$('fix').checked=false;$('micro').checked=false;TXS.win=2500;$('qrpm').value=6;window.confirm=()=>true;PX.poll=150;PX.bo=.1;$('pxurl').value='http://localhost:9302';$('pxurl').dispatchEvent(new Event('change'))}")
    return b,ctx,pg,errs,reqs
async def captions(pg):
    await pg.set_input_files('#file','/tmp/g26/tone75.wav');await pg.wait_for_function("()=>!busy && window.__txmsg && /✅/.test(window.__txmsg)",timeout=60000)
async def wait_idle(pg,t=60000):
    await pg.wait_for_function("()=>!PX.ctl",timeout=t)
async def main(which):
    t1.server(PORT);await asyncio.sleep(1)
    async with async_playwright() as pw:
        for n in which:
            mock.ST.update({'mode':'ok','calls':[],'n':0,'drop':0,'lang':'hindi'});ctl(mode='ok',reset=1,nokey=0)
            b,ctx,pg,errs,reqs=await np(pw)
            try:r=await globals()['P_'+n](pg,reqs)
            except Exception as e:r='EXC '+repr(e)[:400]
            print(n,json.dumps(r,ensure_ascii=False,default=lambda o:sorted(map(str,o)))[:1400],'pageerrors:',errs[:2],flush=True);await b.close()
async def P_plan(pg,reqs):
    await captions(pg)
    r=await pg.evaluate("""async()=>{$('pxmax').value=60;$('pxden').value='dynamic';pxCfgRead();const ok=await pxPlanClick();const S=PX.scenes;
      let ov=0,gap=0,intg=true,inline=true;for(let i=0;i<S.length;i++){if(!Number.isInteger(S[i].startMs)||!Number.isInteger(S[i].endMs))intg=false;if(S[i].endMs<=S[i].startMs)gap++;if(i&&S[i].startMs<S[i-1].endMs)ov++;
        const L=lines[+S[i].segIds[0].slice(1)];if(Math.abs(L.s*1000-S[i].startMs)>1)inline=false}
      return {ok,n:S.length,ov,badDur:gap,ints:intg,startsAtCaption:inline,last:S[S.length-1].endMs,dur:dur(),emos:[...new Set(S.map(s=>s.emotion))],styles:[...new Set(S.map(s=>s.style))],char:PX.char,subj:S[0].subject,prompt:S[0].prompt.slice(0,260),note:PX.note,status:$('status').textContent.slice(0,90)}}""")
    return r
async def P_single(pg,reqs):
    await pg.evaluate("()=>pxTest()");await pg.wait_for_function("()=>!PX.ctl",timeout=30000);st=await pg.evaluate("()=>$('status').textContent");c=ctl()
    return {'status':st,'upstream':[l['u'] for l in c['log']][:3],'sentKey':set(l.get('key') for l in c['log'])}
async def P_batch(pg,reqs):
    await captions(pg)
    await pg.evaluate("()=>{$('pxmax').value=3;$('pxden').value='balanced';$('pxq').value='high';pxCfgRead()}")
    await pg.evaluate("()=>$('pxgen').click()");await pg.wait_for_function("()=>PX.scenes.length>0 && !PX.ctl && PX.scenes.every(s=>s.status==='done'||s.status==='error')",timeout=90000)
    r=await pg.evaluate("""()=>{const S=PX.scenes;return {n:S.length,st:S.map(s=>s.status),items:VT.items.filter(i=>i.pix).map(i=>[i.t0,i.t1,i.fx.pre,i.fx.ent,i.fit,i.w+'x'+i.h,!!i.thumb]),sceneMs:S.map(s=>[s.startMs,s.endMs,s.emotion,s.style,s.model,s.requestId]),cost:PX.cfg.spent,count:PX.cfg.count,statusTxt:$('status').textContent.slice(0,100)}}""")
    c=ctl();r['upstream']=[l['u'] for l in c['log'] if l['m']=='POST'];r['keys']=set(l.get('key') for l in c['log'] if l.get('key'));
    # draw check: seek preview and ensure canvas non-blank at first scene
    r['draw']=await pg.evaluate("""async()=>{const it=VT.items.find(i=>i.pix);media.currentTime=it.t0+.5;await vtWarm(it.t0+.5);vtDraw(it.t0+.5);const d=x.getImageData(cv.width/2,cv.height/2,1,1).data;return Array.from(d)}""")
    return r
async def P_cancel(pg,reqs):
    await captions(pg);ctl(mode='never')
    await pg.evaluate("()=>{$('pxmax').value=3;pxCfgRead();$('pxgen').click()}");await pg.wait_for_function("()=>PX.ctl&&PX.scenes.some(s=>s.status==='generating')",timeout=30000);await pg.wait_for_timeout(600)
    t=time.time();await pg.evaluate("()=>$('pxcancel').click()");await pg.wait_for_function("()=>!PX.ctl",timeout=5000)
    return await pg.evaluate("()=>({ms:0,st:PX.scenes.map(s=>s.status),status:$('status').textContent.slice(0,140),disabled:$('pxgen').disabled})")|{'cancel_ms':int((time.time()-t)*1000)}
async def P_errors(pg,reqs):
    await captions(pg);out={}
    await pg.evaluate("()=>{$('pxmax').value=2;pxCfgRead()}");await pg.evaluate("async()=>{await pxPlanClick()}")
    for mode in ['402','jobfail','malformed','500']:
        ctl(mode=mode)
        await pg.evaluate("()=>{PX.scenes.forEach(s=>{s.status='planned';s.err=''});$('pxgen').click()}");await pg.wait_for_function("()=>PX.scenes.length&&!PX.ctl&&PX.scenes.every(s=>s.status!=='queued'&&s.status!=='generating')",timeout=60000)
        out[mode]=await pg.evaluate("()=>({st:PX.scenes.map(s=>s.status),err:(PX.scenes[0].err||PX.fatal||'').slice(0,90),busy:!!PX.ctl})")
    ctl(mode='ok');await pg.evaluate("()=>{PX.scenes.forEach(s=>{s.status='planned';s.err=''});$('pxgen').click()}");await pg.wait_for_function("()=>!PX.ctl&&PX.scenes.every(s=>s.status==='done')",timeout=60000)
    out['retry_ok']=await pg.evaluate("()=>PX.scenes.map(s=>s.status)")
    ctl(nokey=1);await pg.evaluate("()=>{PX.scenes[0].status='planned';PX.pxk=1;pxRun([PX.scenes[0]],'one')}");await pg.wait_for_function("()=>!PX.ctl",timeout=30000)
    out['nokey']=await pg.evaluate("()=>PX.scenes[0].err||PX.fatal")
    return out
async def P_lockedit(pg,reqs):
    await captions(pg)
    await pg.evaluate("()=>{$('pxmax').value=3;pxCfgRead();$('pxgen').click()}");await pg.wait_for_function("()=>PX.scenes.length&&!PX.ctl&&PX.scenes.every(s=>s.status==='done')",timeout=60000)
    n0=ctl()['n']
    await pg.evaluate("()=>{const it=VT.items.find(i=>i.id===PX.scenes[0].itemId);it.t0+=0.4;it.t1-=0.2;window.__ed=[it.t0,it.t1];PX.scenes[1].locked=true;pxRender();$('pxregall').click()}")
    await pg.wait_for_function("()=>!PX.ctl && PX.scenes.every(s=>s.status==='done'||s.status==='planned')",timeout=60000);await pg.wait_for_timeout(300)
    r=await pg.evaluate("()=>{const it=VT.items.find(i=>i.id===PX.scenes[0].itemId);return {edited_kept:Math.abs(it.t0-__ed[0])<1e-9&&Math.abs(it.t1-__ed[1])<1e-9,locked_status:PX.scenes[1].status,locked:PX.scenes[1].locked,items:VT.items.filter(i=>i.pix).length}}")
    r['new_submits']=ctl()['n']-n0;return r
async def P_project(pg,reqs):
    await captions(pg)
    await pg.evaluate("()=>{$('pxmax').value=2;pxCfgRead();$('pxgen').click()}");await pg.wait_for_function("()=>PX.scenes.length&&!PX.ctl&&PX.scenes.every(s=>s.status==='done')",timeout=60000)
    P=await pg.evaluate("""async()=>{let cap=null;const old=window.save;window.save=(f)=>{cap=f};await gotoTab('all');await $('projsave').onclick();window.save=old;return cap?JSON.parse(await cap.text()):null}""")
    r={'has_pix':bool(P and P.get('pix')),'scenes':len(P['pix']['scenes']) if P and P.get('pix') else 0,'has_vt':bool(P and P.get('vt')),'key_in_project':'gsk_' in json.dumps(P) or 'TESTKEY' in json.dumps(P)}
    # new page: load project (with pix) and old-style project (without)
    for label,pp in [('with_pix',P),('old_no_pix',{k:v for k,v in P.items() if k not in('pix',)})]:
        open('/tmp/g26/proj.json','w').write(json.dumps(pp))
        await pg.reload();await pg.wait_for_timeout(800)
        await pg.set_input_files('#projfile','/tmp/g26/proj.json');await pg.wait_for_timeout(1500)
        r[label]=await pg.evaluate("()=>({pxScenes:PX.scenes.length,vt:VT.items.length,words:words.length,lines:lines.length,status:$('status').textContent.slice(0,80)})")
    return r
async def P_audit(pg,reqs):
    await captions(pg)
    await pg.evaluate("()=>{$('pxmax').value=2;pxCfgRead();$('pxgen').click()}");await pg.wait_for_function("()=>PX.scenes.length&&!PX.ctl&&PX.scenes.every(s=>s.status==='done')",timeout=60000)
    hosts=sorted(set(u.split('/')[2] for u in reqs if u.startswith('http')))
    ls=await pg.evaluate("()=>JSON.stringify(Object.assign({},localStorage))")
    return {'hosts':hosts,'direct_pixazo':any('pixazo' in h for h in hosts),'localStorage_has_secret':('TESTKEY' in ls),'ls_keys':list(json.loads(ls).keys())}
if __name__=='__main__':asyncio.run(main(sys.argv[1:]))
