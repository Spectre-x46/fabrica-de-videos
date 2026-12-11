import sys, json, re, numpy as np
from scipy.io import wavfile
from scipy.signal import stft
wav, subs, out = sys.argv[1], sys.argv[2], sys.argv[3]
sr, x = wavfile.read(wav); x = x.astype(np.float32)/32768.0
f,tt,Z=stft(x, fs=sr, nperseg=2048, noverlap=1536); M=np.abs(Z)**2
dt=tt[1]-tt[0]
def band_db(lo,hi): m=(f>=lo)&(f<hi); return 10*np.log10(np.mean(M[m,:],axis=0)+1e-12)
sp=band_db(300,3400); lo=band_db(20,250); hi=band_db(4000,12000); full=band_db(20,16000)
mm=lambda s: f"{int(s//60)}:{s%60:05.2f}"
# --- subtítulos: inicios de línea → huecos
rows=[]
for line in open(subs,encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    t,txt=line.rstrip('\n').split('\t',1); m,s=t.split(':'); rows.append((int(m)*60+float(s),txt))
# --- pausas de voz: banda de voz por debajo de (percentil 15 + 2 dB) durante >= 0.7 s, suavizado 0.2 s
k=int(0.2/dt); sps=np.convolve(sp,np.ones(k)/k,mode='same'); thr=np.percentile(sps,15)+2
pauses=[]; st=None
for i,v in enumerate(sps):
    if v<thr and st is None: st=i
    if (v>=thr or i==len(sps)-1) and st is not None:
        if (i-st)*dt>=0.7: pauses.append((tt[st],tt[i]))
        st=None
# validar contra huecos de subtítulos (>3.5 s entre inicios o antes del primero)
res={"umbral_voz_db":round(float(thr),1),"pausas_voz_>=0.7s":[{"desde":mm(a),"hasta":mm(b),"dur_s":round(b-a,2)} for a,b in pauses]}
# --- cama musical / ambiente: nivel en las pausas de voz (excluyendo el final digital silencioso)
amb=[(a,b) for a,b in pauses if b<150]
lvl=[float(np.mean(full[(tt>=a)&(tt<=b)])) for a,b in amb]
cent=[]
for a,b in amb:
    m=(tt>=a)&(tt<=b); P=np.mean(M[:,m],axis=1); cent.append(float(np.sum(f*P)/np.sum(P)))
res["cama_en_pausas"]={"n_pausas":len(amb),"nivel_medio_db_fullband":round(float(np.mean(lvl)),1),"centroide_espectral_Hz_medio":round(float(np.mean(cent)),0)}
res["voz_nivel_medio_db_banda_voz"]=round(float(np.mean(sps[sps>=thr])),1)
# --- SFX: en cada ventana, z-score de graves y agudos respecto a ±6 s alrededor (excluyendo la ventana)
checks={"0:08-0:10 cubo/tetraedro":(8,10.5),"0:12-0:16 rocas":(12,16),"0:22 destello":(21.5,23),"0:27-0:30 agua NASA":(27,30.5),"0:46-0:49":(46,49.5),"0:51 piedra rodando":(50,53),"1:03 pepino":(62.5,64.5),"1:27 patinador":(86.5,88.5),"2:06 guamazos":(125,128),"2:17 cierre":(136.5,140)}
def z(sig,a,b):
    w=(tt>=a)&(tt<=b); ctx=((tt>=a-6)&(tt<a))|((tt>b)&(tt<=b+6))
    return round(float((sig[w].max()-np.median(sig[ctx]))/ (np.std(sig[ctx])+1e-6)),1), round(float(sig[w].max()-np.median(sig[ctx])),1)
chk={}
for kname,(a,b) in checks.items():
    zl,dl=z(lo,a,b); zh,dh=z(hi,a,b); zf,df=z(full,a,b)
    chk[kname]={"graves_z":zl,"graves_+dB":dl,"agudos_z":zh,"agudos_+dB":dh,"full_z":zf,"full_+dB":df}
res["ventanas_sfx"]=chk
# --- barrido automático: picos de graves y agudos fuera de lo normal en todo el video (z>3.5 sobre ventana móvil de 12 s)
def sweep(sig,name,zthr=3.5):
    ev=[]; n=int(6/dt); i=0
    while i<len(sig):
        a=max(0,i-n); b=min(len(sig),i+n); ctx=np.concatenate([sig[a:i],sig[i+1:b]])
        zz=(sig[i]-np.median(ctx))/(np.std(ctx)+1e-6)
        if zz>zthr: ev.append((tt[i],round(float(zz),1))); i+=int(0.5/dt)
        else: i+=1
    return [{"t":mm(t),"z":v} for t,v in ev]
res["eventos_graves_z>3.5"]=sweep(lo,"graves"); res["eventos_agudos_z>3.5"]=sweep(hi,"agudos")
# --- tempo del cierre (2:22-2:32) por autocorrelación de la envolvente full-band
m=(tt>=142)&(tt<=152); env=full[m]-np.mean(full[m]); ac=np.correlate(env,env,'full')[len(env)-1:]; ac/=ac[0]
lags=np.arange(len(ac))*dt; valid=(lags>0.3)&(lags<1.5); best=lags[valid][np.argmax(ac[valid])]
res["cierre_2:22-2:32_tempo_bpm_estimado"]=round(60/best,0)
json.dump(res,open(out+"/medidas2.json","w"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1))
