# 声を9文に切り、1.15倍速・場面の頭に正確に置き、dur.json を作る。python3 voice.py v.wav → voice.wav
import subprocess,json,sys,numpy as np,scipy.io.wavfile as wf
R=1.15; SR=44100
SEG=[(0,1.98),(2.73,4.80),(5.51,9.87),(10.53,14.05),(14.66,20.50),(21.17,22.99),(23.71,26.68),(27.24,29.64),(30.25,32.77)]
LEAD=[.30,.12,.15,.15,.15,.12,.12,.12,.12]; TAIL=[.12,.2,.2,.25,.5,.25,.75,.95,1.0]
JOIN={6:[(23.70,24.365),(25.47,26.70)]}; GAP=.17  # 7文目：「服を着たまま、」を抜いてつなぐ
D=[];P=[]
def cut(a,b):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-af',f'atrim={a}:{b},asetpts=PTS-STARTPTS,aresample={SR},atempo={R},highpass=f=70','-f','f32le','-ac','1','-'],check=True,capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).copy(); k=int(.01*SR); x[:k]*=np.linspace(0,1,k); x[-4*k:]*=np.linspace(1,0,4*k); return x
for q,((a,b),l,t) in enumerate(zip(SEG,LEAD,TAIL)):
    x=cut(a,b)
    if q in JOIN: u,w=[cut(*c) for c in JOIN[q]]; x=np.concatenate([u,np.zeros(int(GAP*SR),np.float32),w])
    n=round((l+len(x)/SR+t)*30); y=np.zeros(n*SR//30,np.float32); i=int(l*SR); x=x[:len(y)-i]; y[i:i+len(x)]=x; P.append(y); D.append(round(n/30,4))
y=np.concatenate(P); wf.write('voice0.wav',SR,y)
e=subprocess.run(['ffmpeg','-hide_banner','-i','voice0.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float(e.split('Integrated loudness:')[1].split('I:')[1].split()[0])
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voice0.wav','-af',f'volume={-15.5-I}dB,alimiter=limit=0.8:level=false','-c:a','pcm_s16le','voice.wav'],check=True)
json.dump(D,open('dur.json','w')); print(D,round(sum(D),3),'元の大きさ',I)
