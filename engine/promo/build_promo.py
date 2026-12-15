"""Vidéo de présentation Flamio (~1 min, 9:16) aux couleurs et typos du site flamioapp.fr.
Usage : cd engine && python3 promo/build_promo.py promo/spec_presentation_site.json ../videos/sortie.mp4
Voix : Piper par défaut ; VOICE=chatterbox pour la voix du narrateur (si setup_voice.sh a réussi).
Reprend tel quel la voix, les synthés, les bruitages et les musiques de build.py (blocs lus dans build.py)."""
import json,sys,subprocess,re,os,numpy as np,soundfile as sf
import sherpa_onnx
from scipy.signal import butter,sosfilt
from playwright.sync_api import sync_playwright
ENGINE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ENGINE)
HERE=ENGINE; TTS=os.path.join(ENGINE,"models")+"/"
SR=44100; FPS=30; PAD=0.28
spec=json.load(open(sys.argv[1])); out=os.path.abspath(sys.argv[2])
os.makedirs("work",exist_ok=True); rs=np.random.RandomState(7)
SRC=open(os.path.join(ENGINE,"build.py")).read()
def block(a,b): return SRC[SRC.index(a):SRC.index(b)]

# ---------- voix (bloc de build.py : dictionnaire de prononciation, Piper / Chatterbox) ----------
exec(block("# ---------- prononciation","# ---------- page: word counts"))
if os.environ.get("VOICE")=="chatterbox" and voices is not None:
    # la voix Chatterbox est déjà nettoyée dans cb_voices
    pass
else:
    voices=[finish_voice(w,SR) for w in voices]; voices=[w/max(1e-6,np.abs(w).max())*0.9 for w in voices]

# ---------- timeline ----------
scenes=[];caps=[];vstarts=[];t=0.0;N=len(spec["scenes"])
for i,(s,w) in enumerate(zip(spec["scenes"],voices)):
    d=len(w)/SR; tail=0.30 if i<N-1 else 1.6; pd=0.10 if i==0 else PAD
    start=t; vs=start+pd; end=vs+d+tail
    scenes.append({"type":s["type"],"p":s,"start":start,"end":end,"vs":vs,"d":d})
    words=s["cap"].split(); chunks=[];cur=[]
    for wd in words:
        cur.append(wd)
        if len(cur)>=3 or re.search(r"[.?!,:]$",wd): chunks.append(cur);cur=[]
    if cur: chunks.append(cur)
    tot=sum(len(" ".join(c)) for c in chunks); cs=vs
    for c in chunks:
        dd=d*len(" ".join(c))/tot
        h=" ".join(f"<b>{x}</b>" if x.strip(".,?!:").lower() in s.get("hl",[]) or x.lower() in s.get("hl",[]) else x for x in c)
        caps.append({"s":cs,"e":cs+dd,"h":h}); cs+=dd
    vstarts.append(vs); t=end
total=t; print("durée",round(total,2),"s :",[round(x["end"]-x["start"],1) for x in scenes])

# ---------- synthés + bruitages (blocs de build.py) ----------
exec(block("# ---------- synth helpers","# ---------- SFX"))
exec(block("def loadw","sfx=np.zeros"))
sfx=np.zeros(n)
def S(t0,sig,g=1.0): put(sfx,t0,sig,g)
for i,sc in enumerate(scenes):
    st=sc["start"]; ty=sc["type"]; d=sc["d"]; P=sc["vs"]-st
    if i<N-1: S(sc["end"]-.494,SWOOSH,.7); S(sc["end"],thud(),.3)
    if i==0: S(st,impact(.9),.6)
    nw=len(re.findall(r"\S+",sc["p"].get("title",sc["p"].get("line",""))))
    for k in range(nw): S(st+.08+k*.055+.12,soft(420+25*k,.08),.22)
    if ty in ("problem","features","steps","price"):
        its=sc["p"].get("items",sc["p"].get("checks",[])); t0=P+max(.6,d*.18); gap=max(.45,d*.62/len(its))
        for k in range(len(its)): S(st+t0+k*gap,soft(420*1.08**k,.12),.5); S(st+t0+k*gap+.02,thud(),.22)
    if ty=="brand": S(st+.12,impact(1.1),.5); S(st+.2,sparkle(.6),.08)
    if ty=="loyalty":
        f0=P+d*.45
        S(st+f0-.3,click(),.5)
        for k in range(10): S(st+f0+k*.1,soft(380*1.05**k,.06),.26)
        S(st+f0+1.05,soft(520,.16),.7); S(st+f0+1.05,thud(),.45); S(st+f0+1.08,sparkle(.5),.08)
    if ty=="tiktok":
        S(st+P+d*.18-.079,NOTIF,.6); S(st+P+d*.5,soft(520,.16),.6); S(st+P+d*.5+.03,sparkle(.5),.08)
    if ty=="price":
        for k in range(12): S(st+P+.5+k*.075,soft(380*1.05**k,.05),.22)
        S(st+P+1.4,thud(),.4)
    if i<N-1 and spec["scenes"][i+1]["type"]=="cta": S(sc["end"]-1.25,lp(riser(1.25),3500),.3)
    if ty=="cta":
        S(st+.1,impact(1.3),.55); S(st+.2,sparkle(),.1); S(st+.15,lp(crash(1.5),6000),.12)
        S(st+.6,soft(460,.14),.5); S(st+.9-.079,(lambda x:x*np.linspace(1,0,len(x)))(NOTIF[:int(1.6*SR)]),.4)

# ---------- musique (styles de build.py) ----------
exec(block("MUSICS=[","M=MUSICS"))
M=MUSICS[int(spec.get("music",0))%len(MUSICS)]
beat=60/M["bpm"]; step=beat/4
mus=np.zeros(n); drums=np.zeros(n); chords=M["chords"]; roots=M["roots"]
s2=scenes[1]["start"]; s3=scenes[3]["start"]; sl=scenes[-1]["start"]
kk=kick(); cl=clap()
for i in range(int(total/step)+2):
    t0=i*step
    if t0>total: break
    bar=(i//16)%4; sp=i%16; mid=t0>=s2; arp=t0>=s3; full=t0>=sl
    if sp in M["kick"] and t0>=.0: put(drums,t0,kk,.5 if mid else .35)
    if sp in M["clap"] and mid: put(drums,t0,cl,.26)
    if sp in M["hat"] and t0>.3: put(drums,t0,hat(.05 if sp%4 else .07),(.12 if sp%4==2 else .06))
    if full and sp%2==1: put(drums,t0,hat(.03),.08)
    if mid and sp in M["bass"]: put(mus,t0,bassn(roots[bar]*(2 if sp in (3,11) else 1)),.36)
    if arp and sp%2==0: put(mus,t0,pluck(chords[bar][(sp//2)%3]*2,.2),.06)
    if sp==0: put(mus,t0,pad(chords[bar],step*16),.16 if not full else .22)
for x in (s2,s3,sl): put(drums,x,lp(crash(1.4),7000),.1)
tt=np.arange(n)/SR; pump=1-.5*np.exp(-(tt%beat)*9)
music=lp(drums+mus*pump,8000)*np.clip((total-tt)/1.2,0,1)*np.clip(tt/.08,0,1)

# ---------- voix + mixage (même chaîne que build.py) ----------
vt=np.zeros(n)
for vs,w in zip(vstarts,voices): put(vt,vs,w,1.0)
sf.write("work/voice_raw.wav",vt[:int(total*SR)].astype(np.float32),SR)
chain=("highpass=f=90,asetrate=%d,aresample=%d,atempo=%.5f,"%(int(SR*.955),SR,1/.955)+
 "equalizer=f=220:t=q:w=1.0:g=3.5,equalizer=f=1000:t=q:w=1.1:g=-5,equalizer=f=1700:t=q:w=1.4:g=-2.5,"
 "equalizer=f=3800:t=q:w=1.5:g=1.5,equalizer=f=6500:t=q:w=2:g=2,"
 "acompressor=threshold=0.1:ratio=3:attack=5:release=90:makeup=2.5,aecho=0.7:0.55:28:0.12")
if os.environ.get("VOICE")=="chatterbox": chain="highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=5:release=90:makeup=2"
subprocess.run(["ffmpeg","-y","-v","error","-i","work/voice_raw.wav","-af",chain,"work/voice_fx.wav"],check=True)
vfx,_=sf.read("work/voice_fx.wav"); vfx=vfx.mean(1) if vfx.ndim>1 else vfx
vt=np.zeros(n); vt[:len(vfx)]=vfx[:n]
env=np.convolve(np.abs(vt),np.ones(int(.12*SR))/int(.12*SR),mode="same"); duck=1-.6*np.clip(env*9,0,1)
mix=vt*1.3+music*.30*duck+sfx*.55
mix=(mix/max(1.0,np.abs(mix).max()/.95))[:int(total*SR)]
sf.write("work/promo_mix.wav",mix.astype(np.float32),SR)

# ---------- rendu image par image ----------
tl={"total":total,"scenes":scenes,"caps":caps}
pw=sync_playwright().start(); CH="/opt/pw-browsers/chromium"  # navigateur préinstallé du conteneur cloud, sinon celui de Playwright
br=pw.chromium.launch(executable_path=CH) if os.path.exists(CH) and not os.path.isdir(CH) else pw.chromium.launch(); pg=br.new_page(viewport={"width":1080,"height":1920})
pg.goto("file://"+os.path.join(ENGINE,"promo","template_site.html")); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
pg.evaluate("tl=>setTL(tl)",tl); pg.wait_for_timeout(300)
only=os.environ.get("FRAMES")  # ex. FRAMES=1.5,8,20 : n'exporte que ces instants en PNG (contrôle)
if only:
    for x in only.split(","):
        pg.evaluate(f"seek({float(x)})"); pg.screenshot(path=f"work/frame_{x}.png")
    br.close(); pw.stop(); sys.exit(0)
nf=int(total*FPS)
ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-","-i","work/promo_mix.wav",
 "-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-r",str(FPS),
 "-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
for i in range(nf):
    pg.evaluate(f"seek({i/FPS})"); ff.stdin.write(pg.screenshot(type="jpeg",quality=92))
    if i%300==0: print("image",i,"/",nf,flush=True)
br.close(); pw.stop(); ff.stdin.close(); ff.wait(); print("ok",out,round(total,2),"s")
