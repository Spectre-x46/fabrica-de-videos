#!/usr/bin/env python3
"""Mide stems Demucs (stem_voz_demucs.wav / stem_atmosfera_demucs.wav) en <outdir> contra subtítulos TSV.
Uso: venv/bin/python -I medir_stems.py <outdir> <subs.tsv> [umbral_evento_dB=8]
Salida: <outdir>/stems_medidas.json y <outdir>/stems.png"""
import sys, json, re, numpy as np, soundfile as sf, librosa
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
out, subs = sys.argv[1], sys.argv[2]; ETH=float(sys.argv[3]) if len(sys.argv)>3 else 8.0
v, sr = sf.read(out+"/stem_voz_demucs.wav"); a, _ = sf.read(out+"/stem_atmosfera_demucs.wav")
if v.ndim>1: v=v.mean(1)
if a.ndim>1: a=a.mean(1)
v=v.astype(np.float32); a=a.astype(np.float32); dur=len(v)/sr
mm=lambda s: f"{int(s//60)}:{s%60:05.2f}"
W=int(sr*0.1); n=len(v)//W; t=np.arange(n)*0.1
rms=lambda s: 20*np.log10(np.array([np.sqrt(np.mean(s[i*W:(i+1)*W]**2)) for i in range(n)])+1e-9)
rv, ra = rms(v), rms(a)
rows=[]
for line in open(subs,encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    tt,txt=line.rstrip('\n').split('\t',1); mi,se=tt.split(':'); rows.append((int(mi)*60+float(se),txt))
last_speech = rows[-1][0]+4 if rows else dur
res={"duracion_s":round(dur,1),"fin_voz_aprox_s":round(last_speech,1)}
vt=rv>np.percentile(rv,90)-20
res["voz_dBFS_media_hablando"]=round(float(np.mean(rv[vt])),1)
res["atmosfera_dBFS"]={"mediana_hasta_fin_voz":round(float(np.median(ra[t<last_speech])),1),"p90":round(float(np.percentile(ra[t<last_speech],90)),1),"tras_fin_voz":round(float(np.mean(ra[(t>=last_speech)&(t<dur-1)])),1) if dur-1>last_speech else None}
res["diferencia_voz_menos_atmosfera_dB"]=round(res["voz_dBFS_media_hablando"]-res["atmosfera_dBFS"]["mediana_hasta_fin_voz"],1)
m=(t>=3)&(t<last_speech); res["correlacion_envolventes"]=round(float(np.corrcoef(rv[m],ra[m])[0,1]),2)
# nivel de atmósfera por tramos de 10 s (para ver secciones musicales)
seg=[(mm(i*10),round(float(np.median(ra[(t>=i*10)&(t<(i+1)*10)])),1)) for i in range(int(dur//10))]
res["atmosfera_mediana_por_10s"]=seg
# eventos > ETH dB sobre mediana móvil ±5 s
ev=[]
for i in range(n):
    aa=max(0,i-50); bb=min(n,i+50); base=np.median(np.concatenate([ra[aa:i],ra[i+1:bb]]))
    if ra[i]-base>ETH: ev.append((t[i],round(float(ra[i]-base),1),round(float(ra[i]),1)))
merged=[]
for tt_,d,lv in ev:
    if merged and tt_-merged[-1][0]<0.8: merged[-1]=(merged[-1][0],max(merged[-1][1],d),max(merged[-1][2],lv))
    else: merged.append((tt_,d,lv))
def ctx(x):
    p=[r for r in rows if r[0]<=x]; q=[r for r in rows if r[0]>x]; return (p[-1][1][-40:] if p else '')+' || '+(q[0][1][:25] if q else '')
res["eventos_atmosfera"]=[{"t":mm(x),"+dB":d,"pico_dBFS":lv,"guion":ctx(x)} for x,d,lv in merged]
res["n_eventos"]=len(merged); res["eventos_por_minuto"]=round(len(merged)/(last_speech/60),2)
# carácter espectral de la atmósfera hasta fin de voz
sa=a[int(5*sr):int(last_speech*sr)]
cent=librosa.feature.spectral_centroid(y=sa,sr=sr)[0]; flat=librosa.feature.spectral_flatness(y=sa)[0]
on=librosa.onset.onset_strength(y=sa,sr=sr); ac=librosa.autocorrelate(on); ac=ac/ac[0]; lag=np.arange(len(ac))*512/sr; vm=(lag>0.3)&(lag<2)
res["atmosfera_caracter"]={"centroide_Hz_mediana":round(float(np.median(cent)),0),"planitud_mediana":round(float(np.median(flat)),4),"fuerza_pulso":round(float(ac[vm].max()),2),"tempo_bpm_estimado":round(float(librosa.feature.tempo(onset_envelope=on,sr=sr)[0]),0)}
if dur-1>last_speech+5:
    so=a[int(last_speech*sr):int((dur-1)*sr)]; on2=librosa.onset.onset_strength(y=so,sr=sr); ac2=librosa.autocorrelate(on2); ac2=ac2/ac2[0]
    res["cierre"]={"tempo_bpm":round(float(librosa.feature.tempo(onset_envelope=on2,sr=sr)[0]),0),"fuerza_pulso":round(float(ac2[vm[:len(ac2)]].max()),2),"nivel_dBFS":round(float(np.mean(ra[(t>=last_speech)&(t<dur-1)])),1)}
# prosodia
f0,_,_=librosa.pyin(v,fmin=60,fmax=400,sr=sr,frame_length=2048,hop_length=512); hop=512/sr; tf=np.arange(len(f0))*hop
f0v=f0[~np.isnan(f0)]; med=float(np.median(f0v))
res["voz_f0"]={"mediana_Hz":round(med,1),"p10":round(float(np.percentile(f0v,10)),1),"p90":round(float(np.percentile(f0v,90)),1),"rango_st":round(float(12*np.log2(np.percentile(f0v,90)/np.percentile(f0v,10))),1),"mediana_1a_mitad":round(float(np.nanmedian(f0[:len(f0)//2])),1),"mediana_2a_mitad":round(float(np.nanmedian(f0[len(f0)//2:])),1)}
gaps=[]; st=None
for i in range(len(f0)):
    nan=np.isnan(f0[i])
    if nan and st is None: st=i
    if (not nan or i==len(f0)-1) and st is not None:
        d=(i-st)*hop
        if d>=0.5 and st*hop<last_speech: gaps.append((st*hop,i*hop))
        st=None
d=[y-x for x,y in gaps] or [0]
res["pausas_f0_>=0.5s"]={"n":len(gaps),"mediana_s":round(float(np.median(d)),2),"p90_s":round(float(np.percentile(d,90)),2),"max_s":round(float(max(d)),2),"n_>1s":int(sum(1 for z in d if z>1)),"n_>1.5s":int(sum(1 for z in d if z>1.5)),"por_minuto":round(len(gaps)/(last_speech/60),1)}
res["pausas_mayores_1.2s"]=[{"desde":mm(x),"hasta":mm(y),"dur":round(y-x,2),"guion":ctx(x)} for x,y in gaps if y-x>=1.2]
words=sum(len(re.findall(r"\w+",txt)) for _,txt in rows); syl=sum(len(re.findall(r'[aeiouáéíóúü]+',txt.lower())) for _,txt in rows)
res["ritmo"]={"palabras_subs":words,"ppm_sobre_duracion_voz":round(words/(last_speech/60),0),"silabas_por_s_voz_sonora":round(syl/(float(np.sum(~np.isnan(f0)))*hop),2)}
# entonación final por línea: pendiente del último 30 %
per=[]
for i,(x,txt) in enumerate(rows):
    y=rows[i+1][0] if i+1<len(rows) else x+4
    w=(tf>=x)&(tf<y)&~np.isnan(f0)
    if w.sum()<10: continue
    ff=f0[w]; k=max(5,int(len(ff)*0.3)); end=12*np.log2(ff[-k:]/med); per.append(float(np.polyfit(np.arange(k),end,1)[0]*k))
per=np.array(per); res["entonacion_final_por_linea_st"]={"n":len(per),"mediana":round(float(np.median(per)),1),"pct_suben_>3st":round(float(np.mean(per>3))*100,0),"pct_bajan_<-3st":round(float(np.mean(per<-3))*100,0)}
json.dump(res,open(out+"/stems_medidas.json","w"),ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in res.items() if k not in ("atmosfera_mediana_por_10s","eventos_atmosfera")},ensure_ascii=False,indent=1))
print("atmósfera por 10 s:", " ".join(f"{a_}:{b_}" for a_,b_ in seg))
print(f"eventos ({len(merged)}):"); [print(f"  {e['t']:>8} +{e['+dB']:5.1f} pico {e['pico_dBFS']:6.1f}  {e['guion']}") for e in res["eventos_atmosfera"]]
fig,ax=plt.subplots(2,1,figsize=(20,7),sharex=True)
ax[0].plot(t,rv,lw=0.5,label='voz'); ax[0].plot(t,ra,lw=0.5,label='atmósfera'); ax[0].set_ylim(-80,-10); ax[0].legend(loc='lower left'); ax[0].set_ylabel('dBFS (0.1 s)')
for x,d_,lv in merged: ax[0].axvline(x,color='red',lw=0.5,alpha=0.6)
ax[1].plot(tf,12*np.log2(f0/med),'.',ms=1.5); ax[1].axhline(0,color='k',lw=0.5); ax[1].set_ylabel('f0 st vs mediana'); ax[1].set_xlabel('s')
for x,y in gaps:
    if y-x>=1.2: ax[1].axvspan(x,y,color='orange',alpha=0.5)
ax[0].set_title(out+' — stems Demucs; rojo: eventos de atmósfera; naranja: pausas ≥1,2 s'); plt.tight_layout(); plt.savefig(out+"/stems.png",dpi=80)
