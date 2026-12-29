import asyncio,sys,json,time,subprocess,os,signal
sys.path.insert(0,'/tmp/g26')
from playwright.async_api import async_playwright
import mock
SITE='/tmp/g26/site'
def server(port):
    subprocess.Popen(['python3','-m','http.server','-d',SITE,str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
async def newpage(pw,port):
    b=await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx=await b.new_context(viewport={'width':1100,'height':900});pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await ctx.route('**/api.groq.com/**',mock.handle_factory())
    await pg.goto(f'http://localhost:{port}/index.html');await pg.wait_for_timeout(800)
    await pg.evaluate("()=>{$('key').value='test-key-123';$('fix').checked=false;$('micro').checked=false;TXS.win=2500;$('qrpm').value=3;window.confirm=()=>true;$('auto').checked=true}")
    return b,ctx,pg,errs
async def run_gen(pg,wait_for=60000):
    await pg.set_input_files('#file','/tmp/g26/tone75.wav')
    t=time.time()
    await pg.wait_for_function("()=>!busy && window.__txmsg",timeout=wait_for)
    return time.time()-t
async def state(pg):
    return await pg.evaluate("()=>({st:(window.__txmsg||$('status').textContent),busy,n:words.length,txt:words.map(w=>w.t).join(' '),ws:words.map(w=>[w.t,+w.s.toFixed(2),+w.e.toFixed(2),w.est||0]),stat:window.__txlast,dis:$('gen').disabled})")
def truth_ok(ws,n=105):
    names=[w[0].lower() for w in ws];exp=['w%d'%k for k in range(n)]
    miss=[x for x in exp if x not in names];dup=len(names)-len(set(names))
    errs=[abs(w[1]-(0.7*int(w[0][1:])+0.1)) for w in ws if w[0][1:].isdigit()]
    order=all(ws[i][1]<=ws[i+1][1] for i in range(len(ws)-1))
    return dict(miss=miss,dup=dup,order=order,maxerr=round(max(errs),3) if errs else None,count=len(ws))
async def main(which):
    server(8261);await asyncio.sleep(1)
    async with async_playwright() as pw:
        for name in which:
            mock.ST.update({'mode':'ok','calls':[],'n':0,'drop':0,'lang':'hindi'})
            b,ctx,pg,errs=await newpage(pw,8261)
            try:
                r=await globals()['T_'+name](pg,ctx)
            except Exception as e:
                r='EXC '+repr(e)[:300]
            print(name,json.dumps(r,ensure_ascii=False,default=lambda o:sorted(o))[:900],'pageerrors:',errs[:2],flush=True)
            await b.close()
async def T_baseline(pg,ctx):
    d=await run_gen(pg);s=await state(pg);return {'secs':round(d,1),'calls':len(mock.ST['calls']),'langs':[c['lang'] for c in mock.ST['calls']],'models':set(c['model'] for c in mock.ST['calls']),**truth_ok(s['ws']),'stat':s['stat']}
async def T_drop(pg,ctx):
    mock.ST['drop']=4;await run_gen(pg);s=await state(pg);return {**truth_ok(s['ws']),'est':sum(w[3] for w in s['ws']),'stat':s['stat']}
async def T_r429(pg,ctx):
    mock.ST['mode']='429x2';d=await run_gen(pg);s=await state(pg);return {'secs':round(d,1),'calls':len(mock.ST['calls']),**truth_ok(s['ws'])}
async def T_quota(pg,ctx):
    mock.ST['mode']='ok';await run_gen(pg);n0=(await state(pg))['n'];mock.ST['mode']='quota';mock.ST['calls'].clear()
    await pg.evaluate("()=>{TXS.cache.clear();window.__txmsg=null;$('gen').click()}");await pg.wait_for_function("()=>!busy && window.__txmsg",timeout=30000);d=0;s=await state(pg);s['txt']=str(s['n'])+' words kept (before: %d)'%n0;
    await pg.evaluate("()=>gotoTab('vt')");ok=await pg.evaluate("()=>document.querySelector('.card[data-tab=vt]')!==null")
    return {'secs':round(d,1),'calls':len(mock.ST['calls']),'status':s['st'][:160],'busy':s['busy'],'gen_disabled':s['dis'],'kept_old':s['txt'],'tab_ok':ok}
async def T_hang_cancel(pg,ctx):
    mock.ST['mode']='hang'
    await pg.set_input_files('#file','/tmp/g26/tone75.wav');await pg.wait_for_function("()=>busy",timeout=15000);await pg.wait_for_timeout(2500)
    t=time.time();await pg.evaluate("()=>$('gencancel').click()");await pg.wait_for_function("()=>!busy",timeout=5000);s=await state(pg)
    return {'cancel_ms':int((time.time()-t)*1000),'status':s['st'][:120],'dis':s['dis']}
async def T_timeout(pg,ctx):
    mock.ST['mode']='hang';await pg.evaluate("()=>{TXS.timeout=1500;TXS.bo=.2;window.confirm=()=>false}")
    d=await run_gen(pg,90000);s=await state(pg);return {'secs':round(d,1),'calls':len(mock.ST['calls']),'status':s['st'][:160],'busy':s['busy']}
async def T_resume(pg,ctx):
    mock.ST['mode']='quota_after2';d=await run_gen(pg);s1=await state(pg);c1=len(mock.ST['calls'])
    mock.ST['mode']='ok';await pg.evaluate("()=>$('gen').click()");await pg.wait_for_function("()=>!busy && window.__txmsg && /✅/.test(window.__txmsg)",timeout=60000);s=await state(pg)
    return {'run1_status':s1['st'][:140],'run1_partial_words':s1['n'],'calls_run1':c1,'calls_total':len(mock.ST['calls']),'cached_stat':s['stat'],**truth_ok(s['ws'])}
async def T_offline(pg,ctx):
    mock.ST['mode']='ok';await pg.evaluate("()=>{TXS.bo=.2}")
    await pg.set_input_files('#file','/tmp/g26/tone75.wav');await pg.wait_for_function("()=>busy",timeout=15000)
    await ctx.set_offline(True);await pg.wait_for_timeout(4000);s0=await state(pg);await ctx.set_offline(False)
    await pg.wait_for_function("()=>!busy",timeout=90000);s=await state(pg);return {'during_offline':s0['st'][:110],'final':s['st'][:90],**truth_ok(s['ws'])}
async def T_malformed(pg,ctx):
    mock.ST['mode']='malformed';d=await run_gen(pg);s=await state(pg);return {'calls':len(mock.ST['calls']),'status':s['st'][:140],'busy':s['busy']}
async def T_auto(pg,ctx):
    await pg.evaluate("()=>{$('qlang').value='auto';$('qlang').onchange()}");await run_gen(pg);s=await state(pg)
    return {'langs':[c['lang'] for c in mock.ST['calls']],'status':s['st'][-80:],**truth_ok(s['ws'])}
async def T_badmodel(pg,ctx):
    mock.ST['mode']='badmodel';await pg.evaluate("()=>{$('qproc').value='fast'}");await run_gen(pg);s=await state(pg)
    return {'models':[c['model'] for c in mock.ST['calls']],**truth_ok(s['ws'])}
async def T_fast_std(pg,ctx):
    await pg.evaluate("()=>{$('qproc').value='fast';$('qacc').value='standard'}");await run_gen(pg);s=await state(pg)
    return {'calls':len(mock.ST['calls']),'models':set(c['model'] for c in mock.ST['calls']),'lens':[round(c['len'],1) for c in mock.ST['calls']],**truth_ok(s['ws'])}
async def T_full(pg,ctx):
    await pg.evaluate("()=>{$('fix').checked=true;$('micro').checked=true;$('deep').checked=true;$('qsync').value='precise';window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__lt.push(e.duration))).observe({entryTypes:['longtask']})}")
    d=await run_gen(pg);s=await state(pg)
    r=await pg.evaluate("""()=>{const L=lines;let ov=0,bad=0;for(let i=0;i<L.length;i++){if(!(L[i].e>L[i].s))bad++;if(i&&L[i].s<L[i-1].e-1e-6)ov++}
      return {lines:L.length,overlap:ov,bad,maxLT:Math.max(0,...window.__lt),nLT:window.__lt.length}}""")
    return {'secs':round(d,1),'groqcalls':len(mock.ST['calls']),'chat':mock.ST['chat'],**r,**truth_ok(s['ws']),'stat':s['stat']}

async def T_withvt(pg,ctx):
    await pg.evaluate("()=>{for(let i=0;i<6;i++){const it=vtDef({name:'x'+i,path:'x'+i+'.png',kind:'img',t0:i*5,t1:i*5+5,placed:true,missing:1});VT.items.push(it)}vtAfter(false);gotoTab('vt')}")
    d=await run_gen(pg);s=await state(pg);return {'vt_items':await pg.evaluate("()=>VT.items.length"),'groq_calls':len(mock.ST['calls']),**truth_ok(s['ws'])}

if __name__=='__main__':
    asyncio.run(main(sys.argv[1:]))
