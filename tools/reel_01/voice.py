# 声を9文に切り、1.15倍速・場面の頭に正確に置き、dur.json を作る。python3 voice.py v.wav → voice.wav
import subprocess,json,sys,numpy as np,scipy.io.wavfile as wf
R=1.15; SR=44100
SEG=[(0,2.42),(3.13,5.0),(6.46,9.64),(10.93,14.75),(15.72,17.52),(18.88,23.91),(25.28,29.37),(30.53,32.73),(33.48,35.68)]
LEAD=[.30,.12,.12,.15,.15,.12,.12,.12,.12]; TAIL=[.12,.16,.18,.55,.22,.2,.2,.65,1.0]
D=[];P=[]
for (a,b),l,t in zip(SEG,LEAD,TAIL):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-af',f'atrim={a}:{b},asetpts=PTS-STARTPTS,aresample={SR},atempo={R},highpass=f=70','-f','f32le','-ac','1','-'],check=True,capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).copy(); k=int(.01*SR); x[:k]*=np.linspace(0,1,k); x[-3*k:]*=np.linspace(1,0,3*k)
    n=round((l+(b-a)/R+t)*30); y=np.zeros(n*SR//30,np.float32); i=int(l*SR); x=x[:len(y)-i]; y[i:i+len(x)]=x; P.append(y); D.append(round(n/30,4))
y=np.concatenate(P); wf.write('voice0.wav',SR,y)
e=subprocess.run(['ffmpeg','-hide_banner','-i','voice0.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float(e.split('Integrated loudness:')[1].split('I:')[1].split()[0])
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voice0.wav','-af',f'volume={-15.5-I}dB,alimiter=limit=0.8:level=false','-c:a','pcm_s16le','voice.wav'],check=True)
json.dump(D,open('dur.json','w')); print(D,round(sum(D),3),'元の大きさ',I)
