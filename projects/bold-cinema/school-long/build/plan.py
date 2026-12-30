import json
ch={c["i"]:c for c in json.load(open("/home/user/hassan-video-editor-setup/work/school-long/chunks.json"))}
def segs(ids):
    o=[]
    for i in ids:
        s,e=ch[i]["start"]-.12,ch[i]["end"]+.15
        if o and s<=o[-1][1]+.05: o[-1][1]=e
        else: o.append([round(s,3),round(e,3)])
    return o
A=segs([4,5,6,7,8]); B=segs([10,12,13,14,15,16,17,18,21,22,23,24])
