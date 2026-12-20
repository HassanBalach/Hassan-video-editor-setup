# split chunks >4.5s at short pauses, transcribe pieces (ur transcribe + translate)
import sys, os, json, re, subprocess, wave, numpy as np, sherpa_onnx
ROOT="/tmp/ed"; work=sys.argv[1]
ch=json.load(open(f"{work}/chunks.json")); wav=f"{work}/audio16.wav"
w=wave.open(wav); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
log=subprocess.run(["ffmpeg","-hide_banner","-i",wav,"-af","silencedetect=n=-30dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
v=[float(x) for x in re.findall(r"silence_(?:start|end): ([0-9.]+)",log)]; sil=list(zip(v[0::2],v[1::2]))
M=ROOT+"/models/sherpa-onnx-whisper-medium/"
def rec(task,lang): return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+"medium-encoder.int8.onnx",decoder=M+"medium-decoder.int8.onnx",tokens=M+"medium-tokens.txt",language=lang,task=task,num_threads=4)
R={"en":rec("translate","hi"),"ur":rec("transcribe","ur")}
def tx(s,e):
    o={}
    for k,r in R.items():
        st=r.create_stream(); st.accept_waveform(sr,a[int(s*sr):int(e*sr)]); r.decode_stream(st); o[k]=st.result.text.strip()
    return o
out=[]
for c in ch:
    s,e=c["start"],c["end"]; pieces=[[s,e]]
    if e-s>4.5:
        cuts=[(x+y)/2 for x,y in sil if x>s+1.2 and y<e-1.2]
        pieces=[]; cur=s
        for k in cuts:
            if k-cur>=1.5: pieces.append([cur,k]); cur=k
        if e-cur<1.2 and pieces: pieces[-1][1]=e
        else: pieces.append([cur,e])
    for j,(ps,pe) in enumerate(pieces):
        t=tx(ps,pe); out.append({"id":f"{c['i']}.{j}","start":round(ps,2),"end":round(pe,2),**t})
        print(f"{c['i']}.{j} [{ps:6.2f}-{pe:6.2f}] EN: {t['en']} | UR: {t['ur']}",flush=True)
json.dump(out,open(f"{work}/pieces.json","w"),ensure_ascii=False,indent=1)
