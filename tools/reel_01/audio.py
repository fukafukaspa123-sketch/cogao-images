# 曲（自作・FluidR3のピアノ音源/MIT）と効果音を作り、声があれば混ぜる。python3 audio.py [voice.wav]
import json,sys,subprocess,random,numpy as np,mido,scipy.io.wavfile as wf
D=json.load(open('dur.json')); T=sum(D); SR=44100; random.seed(4)
S=np.cumsum([0]+D)  # 場面の始まり
# --- 曲：ニ長調、1小節4拍。最後の和音が T-2.7秒 に来る速さにする
NB=round((T-2.7)/3); BAR=(T-2.7)/NB; TPB=480; tempo=int(BAR/4*1e6)
CH=[('D2',['A3','D4','E4','F#4']),('B1',['F#3','B3','D4','A4']),('G1',['G3','B3','D4','F#4']),('A1',['E3','A3','D4','E4']),
    ('F#1',['A3','D4','F#4','A4']),('G1',['B3','D4','F#4','A4']),('B1',['A3','D4','F#4','B4']),('A1',['A3','C#4','E4','B4'])]
MEL={2:[(0,'F#5',2),(2,'E5',1),(3,'D5',1)],3:[(0,'E5',3)],4:[(0,'A5',1.5),(1.5,'F#5',1.5),(3,'E5',1)],5:[(0,'D5',2),(2,'F#5',2)],6:[(0,'B5',1.5),(1.5,'A5',1.5),(3,'F#5',1)],7:[(0,'E5',2),(2,'C#5',2)]}
N={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
nn=lambda s:N[s[:-1]]+12*(int(s[-1])+1)
ev=[]
def note(ch,b,p,d,v): t=b+random.uniform(-.012,.012)*(ch==0); t=max(0,t); ev.append((t,1,ch,nn(p),max(1,int(v+random.uniform(-4,4))))); ev.append((t+d,0,ch,nn(p),0))
for i in range(NB):
    c=CH[i%8]; b=i*4; full=i>=2; v=46 if full else 40
    note(0,b,c[0],3.9,v+4); note(0,b+.02,c[0][:-1]+str(int(c[0][-1])+1),3.9,v-4)
    pat=[0,1,2,3,2,1,2,3] if full else [0,None,2,None,3,None,2,None]
    for k,q in enumerate(pat):
        if q is not None and not(k==0 and full is False and i==0): note(0,b+k*.5,c[1][q],2.2,v-6+(3 if k%4==0 else 0))
    if full:
        for q in (0,2,3): note(1,b,c[1][q],3.95,27 if i<5 else 31)
    for (o,p,d) in MEL.get(i%8,[]) if i<NB-0 else []: note(0,b+o,p,d+.4,54)
b=NB*4
for k,p in enumerate(['D2','D3','A3','D4','F#4','A4','D5']): note(0,b+k*.07,p,6,46)
for p in ('D4','F#4','A4'): note(1,b,p,3.2,34)
ev.sort(key=lambda e:(e[0],e[1])); m=mido.MidiFile(ticks_per_beat=TPB); tr=mido.MidiTrack(); m.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=tempo)); tr.append(mido.Message('program_change',channel=0,program=0)); tr.append(mido.Message('program_change',channel=1,program=49))
tr.append(mido.Message('control_change',channel=0,control=91,value=70)); tr.append(mido.Message('control_change',channel=1,control=91,value=80))
last=0
for t,on,ch,p,v in ev: k=round(t*TPB); tr.append(mido.Message('note_on' if on else 'note_off',channel=ch,note=p,velocity=v,time=k-last)); last=k
m.save('bgm.mid')
subprocess.run(['fluidsynth','-ni','-q','-g','0.8','-r',str(SR),'-o','synth.reverb.room-size=0.7','-o','synth.reverb.level=0.5','-F','bgm_raw.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2','bgm.mid'],check=True,stdout=subprocess.DEVNULL)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','bgm_raw.wav','-af',f'highpass=f=45,lowpass=f=7500,atrim=0:{T},afade=t=in:d=0.15,afade=t=out:st={T-1.0}:d=1.0,loudnorm=I=-20:TP=-3:LRA=9','-ar',str(SR),'bgm.wav'],check=True)
# --- 効果音（前の広告と同じ ポン・チーン）＋冒頭のピンポン
n=int(T*SR); fx=np.zeros(n+SR,np.float32); rng=np.random.default_rng(1)
def put(t,x): i=int(t*SR); fx[i:i+len(x)]+=x[:len(fx)-i]
def pop(): # スマホの小さいスピーカーでも聞こえる高さと長さ
    t=np.arange(int(.16*SR))/SR; f=700+900*np.exp(-t*55); return ((np.sin(2*np.pi*np.cumsum(f)/SR)+.35*np.sin(4*np.pi*np.cumsum(f)/SR))*np.exp(-t*26)*np.minimum(1,t/.002)*.42).astype(np.float32)
def ding(): t=np.arange(int(1.2*SR))/SR; return ((np.sin(2*np.pi*1318.5*t)+.6*np.sin(2*np.pi*1975.5*t))*np.exp(-t*4.5)*np.minimum(1,t/.003)*.27).astype(np.float32)
def idea(): # 前の広告の冒頭と同じ、高い2音の「ピンポン」
    o=np.zeros(int(.85*SR),np.float32)
    for st,fq in ((0,1046.5),(.09,1568.)):
        t=np.arange(int(.7*SR))/SR; y=(np.sin(2*np.pi*fq*t)+.35*np.sin(4*np.pi*fq*t)+.15*np.sin(6*np.pi*fq*t))*np.exp(-t*6)*np.minimum(1,t/.004); i=int(st*SR); o[i:i+len(t)]+=(y*.32).astype(np.float32)
    return o
put(0,idea())
for i in (3,4): put(S[i]+.02,pop())  # 見る人に動いてもらう所と答えの所だけ（全部に付けると声の出だしに重なる）
put(S[7]+.03,ding())
wf.write('fx.wav',SR,np.stack([fx[:n]]*2,1))
V=sys.argv[1] if len(sys.argv)>1 else None
if V: # 声の下に曲を約15dB小さく敷き、声の間はさらに下げる
    fc="[1:a]volume=-3dB,aformat=channel_layouts=stereo[b];[0:a]aformat=sample_rates=44100:channel_layouts=stereo,apad,asplit[v1][v2];[b][v2]sidechaincompress=threshold=0.03:ratio=2.5:attack=20:release=300[bd];[v1][bd][2:a]amix=inputs=3:duration=longest:normalize=0,alimiter=limit=0.8:level=false[a]"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',V,'-i','bgm.wav','-i','fx.wav','-filter_complex',fc,'-map','[a]','-t',str(T),'mix.wav'],check=True)
else:
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','bgm.wav','-i','fx.wav','-filter_complex','[0:a]volume=-5dB[b];[b][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.8:level=false[a]','-map','[a]','-t',str(T),'mix.wav'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','pic.mp4','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(T),'-movflags','+faststart','out.mp4'],check=True)
print('長さ',T,'小節',NB,'1小節',round(BAR,2),'秒 テンポ',round(240/BAR))
