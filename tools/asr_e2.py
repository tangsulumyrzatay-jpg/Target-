import sys, json, whisper
P={"hook":"Бұл бізде 720 Гц көрсететін мониторымыз. Ал бұл біздің ELITE зонамыз.",
"body_voice":"Бұл — төрт орындық Elite Zone, біздің буткемп. Ең қуатты комптарымыз осы залда. Ryzen 9 9800X3D процессоры, RTX 5070 немесе 5070 Ti видеокартасы және 32 ГБ жедел жад. Мына үш монитор — ZOWIE, 600 Гц. Ал мына бір орынға ASUS ROG 720 Гц қойылған. Залда сымсыз HyperX наушниктері мен Noblechairs креслолары бар.",
"sta":"Командаңыз түгел дайын болып жатса, бронь жасау үшін WhatsApp-қа жазыңыз."}
m = whisper.load_model("large-v3")
out={}
for name in sys.argv[2:]:
    for mode in ("free","prompt"):
        kw=dict(language="kk",word_timestamps=True,fp16=False,temperature=0,condition_on_previous_text=False)
        if mode=="prompt": kw["initial_prompt"]=P[name]
        r = m.transcribe(f"{sys.argv[1]}/{name}.wav", **kw)
        words=[{"w":w["word"].strip(),"s":round(w["start"],2),"e":round(w["end"],2)} for s in r["segments"] for w in s["words"]]
        out[name+"_"+mode]=words
        print("==",name,mode); print(' '.join(f"{w['w']}[{w['s']:.2f}-{w['e']:.2f}]" for w in words), flush=True)
json.dump(out, open(f"{sys.argv[1]}/asr.json","w"), ensure_ascii=False, indent=1)
