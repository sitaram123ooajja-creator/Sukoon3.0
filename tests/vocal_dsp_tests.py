from playwright.sync_api import sync_playwright
import base64,json,sys,random
files=sys.argv[1:] or ['m_speech','m_wide','m_nosnare','m_quiet','m_rap']
profs={'m_speech':['speech','auto'],'m_wide':['speech','music','vocal','auto'],'m_nosnare':['speech','music','vocal','auto'],'m_quiet':['speech','quiet','auto'],'m_rap':['speech','rap','auto']}
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1300,'height':900});errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
    g.route('https://fonts.googleapis.com/**',lambda r:r.abort())
    g.goto('http://localhost:8123/');g.wait_for_timeout(1500);g.evaluate("$('auto').checked=false")
    for f in files:
        truth=json.load(open(f'ct/{f}.json'))['onsets'];random.seed(3);err=[random.uniform(-.12,.12) for _ in truth]
        clean=base64.b64encode(open(f'ct/{f}_clean16.wav','rb').read()).decode()
        g.set_input_files('#file',f'ct/{f}.wav');g.wait_for_timeout(800)
        for pr in profs[f]:
            r=g.evaluate("""async([pr,clean,truth,err])=>{const t0=performance.now();const a=await prepAudio(pr);const prof=GLPROF.mode,info=GLPROF.info;
              const ac=new AudioContext({sampleRate:16000}),cb=await ac.decodeAudioData(Uint8Array.from(atob(clean),c=>c.charCodeAt(0)).buffer);const cl=cb.getChannelData(0);ac.close();
              let n=Math.min(a.length,cl.length),ab=0,cc=0,ac2=0;for(let i=0;i<n;i++){ab+=a[i]*cl[i];cc+=cl[i]*cl[i];ac2+=a[i]*a[i]}const rho=ab/Math.sqrt(cc*ac2+1e-20);
              const lv=level(a,GLPROF.mg||12,GLPROF.gate!=null?GLPROF.gate:1);const res=truth.map((t,i)=>({i,s:t+err[i],e:t+err[i]+.3}));snapOnsets(res,lv.data);const after=res.map(w=>Math.abs(w.s-truth[w.i])),before=err.map(Math.abs);
              const mean=x=>x.reduce((u,v)=>u+v,0)/x.length,within=x=>x.filter(v=>v<=.05).length/x.length*100;
              let pk=0;for(const v of lv.data)pk=Math.max(pk,Math.abs(v));
              return {prof,info,rho:+rho.toFixed(3),err_before_ms:+(mean(before)*1000).toFixed(0),err_after_ms:+(mean(after)*1000).toFixed(0),within50_before:+within(before).toFixed(0),within50_after:+within(after).toFixed(0),peak:+pk.toFixed(2),ms:Math.round(performance.now()-t0)}}""",[pr,clean,truth,err])
            print(f,r)
    print('errs',errs);b.close()
