import sys, json, whisper
P={"hook":"Бір каткаға кіріп шығамын дегендер, мына залды көріңіздер! Бұл — ATOM Cyber Arena-ның ең үлкен залы, Standard Zone. Мұнда 28 ойын компьютері бар.",
"body_voice":"Комптар Ryzen 5 процессорларымен және RTX 5060 немесе 5060 Ti видеокарталарымен жабдықталған. Мониторлар — 320 Гц. Мынау — A9 Air мышкасы, Dark Project клавиатурасы және HyperX наушнигі. Отырып, CS2, Dota 2 немесе PUBG-ді қосасыз да, ойынды бастайсыз.",
"sta":"Достарыңызбен бірге келіңіздер! Бронь жасау үшін — WhatsApp төменде."}
m = whisper.load_model("large-v3")
out={}
for name in sys.argv[2:]:
    r = m.transcribe(f"{sys.argv[1]}/{name}.wav", language="kk", initial_prompt=P[name], word_timestamps=True, beam_size=5, fp16=False, condition_on_previous_text=False)
    words=[{"w":w["word"].strip(),"s":round(w["start"],3),"e":round(w["end"],3),"p":round(w["probability"],2)} for s in r["segments"] for w in s["words"]]
    out[name]={"text":r["text"].strip(),"words":words}
    print("==",name); print(' '.join(f"{w['w']}[{w['s']:.2f}-{w['e']:.2f}]" for w in words), flush=True)
json.dump(out, open(f"{sys.argv[1]}/asr_p.json","w"), ensure_ascii=False, indent=1)
