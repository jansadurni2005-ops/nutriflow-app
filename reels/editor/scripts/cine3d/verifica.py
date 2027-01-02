# uso: verifica.py <fin22|fin24|fin83> <mp4>: comprueba formato, Dolby Vision, color fuera del 3D, margenes, sonido y fotogramas congelados o sueltos
import sys,subprocess,json,importlib,numpy as np,re; mod,f=sys.argv[1:3]; sys.argv=['x']; M=importlib.import_module(mod); W,H=1080,1920
j=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout); v=[s for s in j['streams'] if s['codec_type']=='video'][0]; a=[s for s in j['streams'] if s['codec_type']=='audio'][0]; n=int(v['nb_frames'])
print(v['codec_name'],v['codec_tag_string'],v['width'],v['height'],v['pix_fmt'],v['color_transfer'],v['color_primaries'],v['r_frame_rate'],n,'fotogramas',[ (d.get('dv_profile'),d.get('dv_bl_signal_compatibility_id')) for d in v.get('side_data_list',[]) if 'dv_profile' in d]); print('audio',a['codec_name'],a['sample_rate'],a['channels'],a['duration'],'vídeo',v['duration'],'MB',round(int(j['format']['size'])/1e6,1)); assert n==M.NF
d=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_frames','-show_entries','frame=side_data_list','-of','json',f],capture_output=True,text=True).stdout; print('fotogramas con Dolby Vision',sum('Dolby Vision' in json.dumps(x) for x in json.loads(d)['frames']),'de',n)
l=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-vn','-f','null','-'],capture_output=True,text=True).stderr; print('LUFS',re.findall(r'I:\s+(-?[\d.]+) LUFS',l)[-1],'pico',re.findall(r'Peak:\s+(-?[\d.]+)',l)[-1])
c=[]
for k in range(0,n,6):
    from acabado import pon_texto
    _,cj=pon_texto(np.zeros((H,W,3),np.float32),M.textos(k),300)
    c+=[b for b in cj or []]
c=np.array(c); print('texto: x',int(c[:,0].min()),int(c[:,2].max()),'y',int(c[:,1].min()),int(c[:,3].max()),'ancho máx',int((c[:,2]-c[:,0]).max()))
p=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=270:480','-pix_fmt','gray10le','-f','rawvideo','-'],capture_output=True).stdout; y=np.frombuffer(p,np.uint16).reshape(n,480,270).astype(np.float32); df=np.abs(np.diff(y,axis=0)).mean((1,2)); ac=np.abs(np.diff(df)); print('cambio medio entre fotogramas: mín',df.min().round(2),'máx',df.max().round(1),'en',int(df.argmax())+1,'| casi quietos',[int(i)+1 for i in np.where(df<.15)[0]][:20],'| saltos',[(int(i)+1,round(float(df[i]),1)) for i in np.where(df>4*np.median(df)+3)[0]][:20])
