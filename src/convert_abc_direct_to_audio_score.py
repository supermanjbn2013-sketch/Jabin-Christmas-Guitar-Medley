#!/usr/bin/env python3
"""Parse selected Nottingham ABC carols directly into sampled-audio events.

No MIDI files, MIDI libraries, or external ABC-to-MIDI tools are used.
The source ABC collection is GPL-3.0; derived arrangements remain GPL-3.0.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

# X number: (display title, semitone shift to C major/A minor)
SELECTED = {
    1: ("The Boar's Head Carol", 0),
    3: ("Good King Wenceslas", -7),
    4: ("God Rest Ye Merry, Gentlemen", 5),
    5: ("Good Christian Men, Rejoice", -5),
    13: ("We Three Kings", 5),
    6: ("The Holly and the Ivy", -5),
    8: ("Nos Galan", -5),
    9: ("On Christmas Night", -7),
}
CHORDS = {
    "C": [48,55,60,64], "G": [43,50,55,59], "Am": [45,52,57,60],
    "F": [41,48,53,57], "Dm": [50,57,62,65], "Em": [40,47,52,55],
    "G7": [43,50,53,59], "E7": [40,47,50,56], "A7": [45,52,55,61],
    "D7": [50,54,57,60], "B7": [47,54,57,61], "Bb": [46,53,58,62],
    "Eb": [39,46,51,55], "F7": [41,48,51,57], "Gm": [43,50,55,58],
    "Cm": [36,43,48,51],
}
DEFAULT = ["C","G7","Am","F","C","Dm","G7","C"]
NATURAL = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
KEY_SIGS = {
    "C": {}, "G": {"F":1}, "D":{"F":1,"C":1}, "F":{"B":-1},
    "Bb":{"B":-1,"E":-1}, "Em":{"F":1}, "Am":{},
}

def split_tunes(src):
    chunks = re.split(r"(?m)(?=^X:\s*\d+\s*$)", src)
    out = {}
    for chunk in chunks:
        m = re.search(r"(?m)^X:\s*(\d+)\s*$", chunk)
        if m: out[int(m.group(1))] = chunk
    return out

def parse_tune(chunk, transpose):
    fields = {}
    music = []
    for raw in chunk.splitlines():
        line = raw.strip()
        if not line or line.startswith("%"): continue
        if re.match(r"^[A-Za-z]:", line):
            k,v=line.split(":",1); fields[k]=v.strip(); continue
        if line.startswith("%%"): continue
        music.append(line)
    meter=fields.get("M","4/4")
    unit=fields.get("L")
    if unit:
        a,b=map(int,unit.split("/")); unit_quarters=4*a/b
    else:
        unit_quarters=0.5 if meter in ("3/4","6/8","9/8","12/8") else 0.25
    key=fields.get("K","C").split()[0]
    sig=KEY_SIGS.get(key,{})
    text=" ".join(music)
    # Strip chord symbols and ABC decorations; keep inline fields as separators.
    text=re.sub(r'"[^"]*"',' ',text)
    text=re.sub(r"\[[A-Za-z]:[^]]*\]", " ", text)
    text=re.sub(r"!.*?!|\+.*?\+", " ", text)
    # ABC line-continuation markers join the next physical line.
    text=text.replace("\\", " ")
    # Expand the common whole-section repeat notation used in this collection.
    if "|:" in text and ":|" in text:
        left, rest=text.split("|:",1)
        body, right=rest.split(":|",1)
        text=left+body+body+right
    tokens=re.findall(r"\(3|\{[^}]*\}|(?:\^\^|__|\^|_|=)?[A-Ga-g][,']*[0-9]*(?:/[0-9]*)?|[zZxX][0-9]*(?:/[0-9]*)?|\||\[\d|:\||\|:|\|\]|[-<>]",text)
    events=[]; cursor=0.0; accidental={}; pending_tie=False
    for tok in tokens:
        if tok in ("|","|: ",":|","||","[1","[2","|]"):
            accidental={}
            continue
        if tok in ("(3",): continue
        if tok in ("-",): pending_tie=True; continue
        if tok in (">","<"): continue
        m=re.fullmatch(r"(\^\^|__|\^|_|=)?([A-Ga-g])([,']*)([0-9]*(?:/[0-9]*)?)",tok)
        if not m:
            if tok[:1].lower() in ("z","x"):
                dur=unit_quarters*length_factor(tok[1:])
                cursor+=dur
            continue
        accidental_token,letter,octaves,length=m.groups()
        dur=unit_quarters*length_factor(length)
        base_oct=5 if letter.islower() else 4
        octave=base_oct+octaves.count("'")-octaves.count(",")
        explicit_map={"^^":2,"^":1,"_":-1,"__":-2,"=":0}
        if accidental_token:
            accidental[letter.upper()]=explicit_map[accidental_token]
        pitch=12*(octave+1)+NATURAL[letter.upper()]+accidental.get(letter.upper(),sig.get(letter.upper(),0))+transpose
        if not 40 <= pitch <= 83:
            raise ValueError(f"Transposed pitch {pitch} outside guitar lead range in {fields.get('T','tune')}")
        if not pending_tie:
            events.append({"note":pitch,"duration_beats":dur})
        else:
            events[-1]["duration_beats"]+=dur
        pending_tie=False
        cursor+=dur
    if not events: raise ValueError(f"No notes parsed for {fields.get('T','selected tune')}")
    return events, fields, cursor

def length_factor(s):
    if not s: return 1.0
    if "/" not in s: return float(s)
    a,b=s.split("/",1)
    return (float(a) if a else 1.0)/(float(b) if b else 2.0)

def make_song(title, transpose, chunk):
    notes, fields, total_beats=parse_tune(chunk,transpose)
    bpm=104 if fields.get("M")=="6/8" else 100
    spb=60.0/bpm
    events=[]; t=0.0
    for n in notes:
        dur=n["duration_beats"]*spb
        events.append({"start":round(t,5),"duration":round(dur*0.91,5),
                       "note":n["note"],"velocity":48,"role":"melody"})
        t+=dur
    bars=max(1,round(total_beats/4))
    progression=DEFAULT
    for bar in range(bars):
        chord=CHORDS[progression[bar%len(progression)]]
        start=bar*4*spb
        for off in (0,2):
            events.append({"start":round(start+off*spb,5),"duration":round(1.4*spb,5),
                           "note":chord[0],"velocity":28,"role":"bass"})
        for i,idx in enumerate((2,1,3,2)):
            events.append({"start":round(start+(0.5+i)*spb,5),"duration":round(.7*spb,5),
                           "note":chord[idx],"velocity":26,"role":"arpeggio"})
    events.sort(key=lambda e:(e["start"],e["role"]=="melody"))
    return {"title":title,"tempo":bpm,"gap_after":2.5,"events":events,
            "source":"Nottingham Music Database Christmas ABC collection",
            "source_tune_number":int(re.search(r"(?m)^X:\s*(\d+)",chunk).group(1)),
            "source_license":"GPL-3.0-or-later"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,default=Path("data/sources/nottingham-xmas.abc"))
    p.add_argument("--score",type=Path,default=Path("dist/seed-audio-score.json"))
    p.add_argument("--output",type=Path,default=Path("dist/full-audio-score.json"))
    a=p.parse_args()
    score=json.loads(a.score.read_text(encoding="utf-8"))
    tunes=split_tunes(a.input.read_text(encoding="utf-8"))
    for ref,(title,shift) in SELECTED.items():
        if ref not in tunes: raise SystemExit(f"Missing ABC tune X:{ref}")
        score["songs"].append(make_song(title,shift,tunes[ref]))
    score["title"]="Traditional Christmas carols — sampled nylon guitar"
    score["source_note"]="Includes verified seed excerpts plus full selected Nottingham ABC tunes."
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(score,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Added {len(SELECTED)} direct-ABC arrangements; total songs: {len(score['songs'])}")

if __name__=="__main__": main()
