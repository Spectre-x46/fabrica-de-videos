import sys, json, numpy as np
from scipy.io import wavfile
from scipy.signal import stft, find_peaks
wav, out = sys.argv[1], sys.argv[2]
sr, x = wavfile.read(wav); x = x.astype(np.float32)/32768.0
dur = len(x)/sr
# RMS por ventana de 0.25 s
W=int(sr*0.25); n=len(x)//W
rms=np.array([np.sqrt(np.mean(x[i*W:(i+1)*W]**2)) for i in range(n)]); rms_db=20*np.log10(rms+1e-9); t_rms=np.arange(n)*0.25
# STFT para flujo espectral (onsets) y bandas
f,tt,Z=stft(x, fs=sr, nperseg=2048, noverlap=1536); M=np.abs(Z)
flux=np.sum(np.maximum(M[:,1:]-M[:,:-1],0),axis=0); flux=flux/np.median(flux+1e-9); t_flux=tt[1:]
def band(lo,hi): m=(f>=lo)&(f<hi); return 20*np.log10(np.sqrt(np.mean(M[m,:]**2,axis=0))+1e-9)
speech=band(300,3400); low=band(20,300); high=band(3400,12000)
# onsets: picos de flujo > 4x mediana, separados >= 0.3 s
pk,_=find_peaks(flux, height=4.0, distance=int(0.3/(tt[1]-tt[0])))
onsets=[(float(t_flux[i]), float(flux[i])) for i in pk]
# pausas: tramos >= 0.8 s con rms_db < (percentil 20 + 3 dB)  (aprox. sin voz)
thr=np.percentile(rms_db,20)+3
pauses=[]; start=None
for i,v in enumerate(rms_db):
    if v<thr and start is None: start=i
    if (v>=thr or i==n-1) and start is not None:
        if (i-start)*0.25>=0.8: pauses.append((start*0.25,i*0.25,float(np.mean(rms_db[start:i]))))
        start=None
mm=lambda s: f"{int(s//60)}:{s%60:05.2f}"
res={"duracion_s":round(dur,2),"rms_db_percentiles":{p:round(float(np.percentile(rms_db,p)),1) for p in (5,20,50,80,95)},
     "umbral_pausa_db":round(float(thr),1),
     "pausas_>=0.8s":[{"desde":mm(a),"hasta":mm(b),"nivel_db":round(c,1)} for a,b,c in pauses],
     "onsets_flujo_espectral_>=4x":[{"t":mm(t),"fuerza":round(v,1)} for t,v in onsets]}
# ventanas de interés (API vs humano)
checks={"0:08-0:10 cubo/tetraedro":(8,10.5),"0:12-0:16 rocas":(12,16),"0:22 destello":(21.5,23),"0:27-0:30 agua NASA":(27,30.5),"0:46-0:49":(46,49.5),"0:51 piedra rodando":(50,53),"1:03 pepino":(62.5,64.5),"1:27 patinador":(86.5,88.5),"2:06 guamazos":(125,128),"2:17 cierre":(136.5,140)}
chk={}
for k,(a,b) in checks.items():
    m=(t_flux>=a)&(t_flux<=b); r=(t_rms>=a)&(t_rms<=b)
    chk[k]={"flujo_max":round(float(flux[m].max()),1),"rms_max_db":round(float(rms_db[r].max()),1),"rms_med_db":round(float(np.median(rms_db[r])),1),
            "graves_20-300_max_db":round(float(low[(tt>=a)&(tt<=b)].max()),1),"agudos_3.4k-12k_max_db":round(float(high[(tt>=a)&(tt<=b)].max()),1)}
res["ventanas_de_interes"]=chk
json.dump(res, open(out+"/medidas.json","w"), ensure_ascii=False, indent=1)
# gráfico
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig,ax=plt.subplots(3,1,figsize=(16,9),sharex=True)
ax[0].plot(t_rms,rms_db,lw=0.8); ax[0].axhline(thr,color='r',ls='--',lw=0.7,label=f'umbral pausa {thr:.0f} dB'); ax[0].set_ylabel('RMS dBFS (0.25 s)'); ax[0].legend(loc='lower left')
for a,b,c in pauses: ax[0].axvspan(a,b,color='orange',alpha=0.3)
ax[1].plot(t_flux,flux,lw=0.6); ax[1].set_ylabel('flujo espectral / mediana'); ax[1].axhline(4,color='r',ls='--',lw=0.7)
for t,v in onsets: ax[1].annotate(mm(t),(t,v),fontsize=6,rotation=90)
ax[2].plot(tt,speech,lw=0.6,label='300-3400 Hz (voz)'); ax[2].plot(tt,low,lw=0.6,label='20-300 Hz'); ax[2].plot(tt,high,lw=0.6,label='3.4-12 kHz'); ax[2].set_ylabel('dB por banda'); ax[2].legend(loc='lower left'); ax[2].set_xlabel('s')
api=[8.5,13,22,28.5,47.5,63,87,126,137]; hum=[14,51,126,137]
for a in ax: 
    for t in api: a.axvline(t,color='gray',ls=':',lw=0.6)
    for t in hum: a.axvline(t,color='green',ls='-',lw=0.8,alpha=0.6)
ax[0].set_title('cO7FrGZed5w — gris punteado: SFX según API Gemini; verde: SFX confirmados por escucha humana; naranja: tramos de bajo nivel')
plt.tight_layout(); plt.savefig(out+"/timeline_audio.png",dpi=90)
print(json.dumps(res,ensure_ascii=False,indent=1))
