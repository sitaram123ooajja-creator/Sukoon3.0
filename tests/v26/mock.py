import json,re,struct,asyncio
ST={'mode':'ok','calls':[],'n':0,'okafter':None,'drop':0,'lang':'hindi','chat':0}
NW=105
def wordsfor(off,ln):
    out=[]
    for k in range(NW):
        s=0.7*k+0.1;e=s+0.5
        if s>=off-1e-6 and e<=off+ln+1e-6:out.append((k,s-off,e-off))
    return out
def parse_wav(body):
    i=body.find(b'RIFF');n=struct.unpack('<I',body[i+40:i+44])[0];data=body[i+44:i+44+n]
    import array;a=array.array('h');a.frombytes(data[:len(data)//2*2]);return a
def offset_of(a):
    # estimate freq from first 0.3s zero crossings
    n=min(len(a),4800);z=0
    for k in range(1,n):
        if a[k-1]<0<=a[k]:z+=1
    f=z/(n/16000);return max(0,round((f-300)/40-0.5*n/16000,2))
def handle_factory():
    async def handle(route,req):
        url=req.url
        if 'chat/completions' in url:
            ST['chat']+=1
            if ST['mode']=='chat429':
                return await route.fulfill(status=429,headers={'retry-after':'1','access-control-allow-origin':'*'},body='{"error":"rl"}')
            u=json.loads(json.loads(req.post_data)['messages'][1]['content'])
            if 'scenes' in u:
                ems=['love','sadness','heartbreak','motivation','neutral']
                sc=[{'id':x['id'],'emotion':ems[i%5],'intensity':0.7,'subject':'a poet at a window, scene %d'%i,'location':'old city rooftop'} for i,x in enumerate(u['scenes'])]
                return await route.fulfill(status=200,headers={'access-control-allow-origin':'*'},content_type='application/json',body=json.dumps({'choices':[{'message':{'content':json.dumps({'character':'a young Indian poet, short dark hair, mustard kurta','scenes':sc})}}]}))
            return await route.fulfill(status=200,headers={'access-control-allow-origin':'*'},content_type='application/json',body=json.dumps({'choices':[{'message':{'content':json.dumps({'words':u['words'],'roman':u['words']})}}]}))
        body=req.post_data_buffer;txt=body.decode('latin1')
        lang=re.search(r'name="language"\r\n\r\n(\w+)',txt);model=re.search(r'name="model"\r\n\r\n([\w.-]+)',txt)
        a=parse_wav(body);ln=len(a)/16000;off=offset_of(a)
        ST['calls'].append({'lang':lang.group(1) if lang else None,'model':model.group(1) if model else None,'len':ln,'off':off,'prompt':'name="prompt"' in txt})
        ST['n']+=1;m=ST['mode'];H={'access-control-allow-origin':'*'}
        if m=='hang':await asyncio.sleep(120);return
        if m=='429x2' and ST['n']<=2:return await route.fulfill(status=429,headers={**H,'retry-after':'1'},body='{"error":{"message":"rate"}}')
        if m=='quota' or (m=='quota_after2' and ST['n']>2):return await route.fulfill(status=429,headers={**H,'retry-after':'4000'},body='{"error":{"message":"Rate limit reached ... ASH ... Please try again in 66m40s"}}')
        if m=='500':return await route.fulfill(status=503,headers=H,body='busy')
        if m=='malformed':return await route.fulfill(status=200,headers=H,body='<<not json')
        if m=='badmodel' and model and model.group(1)=='whisper-large-v3-turbo':return await route.fulfill(status=400,headers=H,body='{"error":{"message":"The model `whisper-large-v3-turbo` has been decommissioned"}}')
        W=wordsfor(off,ln);words=[{'word':'w%d'%k,'start':s,'end':e} for k,s,e in W]
        segs=[]
        for i in range(0,len(W),6):
            g=W[i:i+6];segs.append({'start':g[0][1],'end':g[-1][2],'text':' '.join('w%d'%k for k,_,_ in g),'avg_logprob':-.2,'no_speech_prob':.01,'compression_ratio':1.2})
        if ST['drop']:words=[w for j,w in enumerate(words) if j%ST['drop']!=ST['drop']-1]
        return await route.fulfill(status=200,headers=H,content_type='application/json',body=json.dumps({'language':ST['lang'],'text':' '.join(s['text'] for s in segs),'words':words,'segments':segs}))
    return handle
