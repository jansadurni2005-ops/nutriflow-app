# verifica.py REEL… : formato, Dolby Vision en todos los fotogramas, color intacto fuera del 3D, volumen, peso, saltos; hoja con 6 fotogramas
import sys,subprocess,json,glob,os,re; import numpy as np,cv2; from nucleo import *; import guiones20 as G
for r in sys.argv[1:]:
    f=glob.glob(f'fin/{r}-*.mp4')[0]; j=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout); v=next(s for s in j['streams'] if s['codec_type']=='video'); a=next(s for s in j['streams'] if s['codec_type']=='audio'); n=int(v['nb_frames']); mb=os.path.getsize(f)/1e6
    d=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_frames','-show_entries','frame=side_data_list','-of','json',f],capture_output=True,text=True).stdout)['frames']; dv=sum(any('Dolby Vision' in q.get('side_data_type','') for q in x.get('side_data_list',[])) for x in d)
    lu=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; I=re.findall(r'I:\s+(-?[\d.]+) LUFS',lu)[-1]; pk=re.findall(r'Peak:\s+(-?[\d.]+)',lu)[-1]
    R=G.carga(r); raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-i',f,'-vf','scale=216:384:flags=area','-pix_fmt','yuv420p10le','-f','rawvideo','-'],capture_output=True).stdout; Z=np.frombuffer(raw,'<u2').reshape(-1,384*216*3//2).astype(np.float32); Y=Z[:,:384*216].reshape(-1,384,216); df=np.abs(np.diff(Y,axis=0)).mean((1,2)); cong=int((df<.02).sum())
    # color fuera del 3D: mediana de la diferencia con el original en fotogramas repartidos
    ks=[2,n//2,n-3]; I0=[int(R.I[k]) for k in ks]; O={i:(np.array(y,np.float32),np.array(u,np.float32),np.array(w,np.float32)) for i,y,u,w in lee(R.clip,sorted(set(I0)),(216,384))}; dc=[]
    for k,i in zip(ks,I0):
        y,u,w=O[i]; s=1023/1. if y.max()<=1.01 else 1.; uu=Z[k,384*216:384*216+192*108].reshape(192,108); ww=Z[k,384*216+192*108:].reshape(192,108); dc.append((round(float(np.median(Y[k]-y*s)),1),round(float(np.median(uu-u*s)) if u.shape==uu.shape else 0,1),round(float(np.median(ww-w*s)) if w.shape==ww.shape else 0,1)))
    ok=v['codec_tag_string']=='hvc1' and v['width']==1080 and v['height']==1920 and v['color_transfer']=='arib-std-b67' and v['pix_fmt']=='yuv420p10le' and dv==n and mb<30 and -15.6<float(I)<-13 and cong<=1
    print(r,'OK' if ok else 'REVISAR',f'{n} fot {float(j["format"]["duration"]):.2f} s {mb:.1f} MB DV {dv}/{n} {I} LUFS pico {pk} congelados {cong} dif color {dc}',flush=True)
