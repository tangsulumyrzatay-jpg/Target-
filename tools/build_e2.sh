set -e
S=$1; cd $S && python3 -I tools/render_e2.py $S $S/e2/video_noaudio.mp4 > e2/render.log 2>&1 &
RP=$!
cd $S/e2/aud && python3 -I - <<'PY'
import re, json
src=open('/tmp/claude-0/-home-user-Target-/42ebf564-e322-5bb8-985a-3c012966e962/scratchpad/tools/render_e2.py').read()
AUD=eval(re.search(r"AUD = (\[.*?\])\nTAIL", src, re.S).group(1)); TAIL=0.6
segs=[];m=0
for n,a,b in AUD: segs.append((n,a,b,m)); m+=b-a
TOTAL=m+TAIL
def M(n,t):
    for s,a,b,m0 in segs:
        if s==n and t<b: return m0+max(0,t-a)
idx={"hook":0,"body_voice":1,"sta":2}
fc=[f"[{idx[n]}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012:.3f}:d=0.012[s{k}]" for k,(n,a,b) in enumerate(AUD)]
fc.append("".join(f"[s{k}]" for k in range(len(AUD)))+f"concat=n={len(AUD)}:v=0:a=1,apad=pad_dur={TAIL}[v]")
open("voice_fc.txt","w").write(";".join(fc))
d=0.1; B=lambda t:M("body_voice",t); h=lambda t:M("hook",t)
ev=[[h(5.98)+d,"tick"],[h(6.36)+d,"tick"],[h(9.08)+d,"tick"]]
for t in [4.94,5.72,8.64,16.68,17.22,21.68,22.10,24.84,26.68,28.26,28.60,31.75]: ev.append([B(t)+d,"tick"])
for t0,t1 in [(12.36,13.06),(22.60,22.60)]: ev+= [[B(t0),"swish"],[B(t1)+d,"tick"]]
json.dump([[round(a,3),b] for a,b in sorted(ev)],open("events.json","w")); open("total.txt","w").write(f"{TOTAL:.3f}")
PY
T=$(cat total.txt)
ffmpeg -v error -y -i hook_48k.wav -i body_voice_48k.wav -i sta_48k.wav -filter_complex_script voice_fc.txt -map "[v]" -t $T -c:a pcm_s24le voice_cut.wav
ffmpeg -v error -y -i voice_cut.wav -af "highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,loudnorm=I=-16:TP=-2:LRA=7" -ar 48000 -c:a pcm_s24le voice_clean.wav
cd $S && python3 -I tools/music_e2.py $S $T "$(cat e2/aud/events.json)" >/dev/null
cd e2/aud && ffmpeg -v error -y -i voice_clean.wav -i music.wav -i sfx.wav -filter_complex "[0:a]aformat=channel_layouts=stereo,asplit=2[v][sc];[1:a]volume=-12dB[m];[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=400[md];[2:a]volume=-15dB,lowpass=f=6000[sx];[v][md][sx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9" -ar 48000 -c:a pcm_s16le mix.wav
wait $RP
cd $S/e2 && tail -1 render.log && ffmpeg -v error -y -i video_noaudio.mp4 -i aud/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart ATOM_elite_reels.mp4 && cp ATOM_elite_reels.mp4 /home/user/Target-/out/
rm -f z*.jpg; for t in 10.6 11.6 22.5 24.0 25.4 27.0 28.4 30.5 31.6 33.6; do ffmpeg -v error -y -ss $t -i ATOM_elite_reels.mp4 -frames:v 1 -vf scale=216:384 z$t.jpg; done
ffmpeg -v error -y -pattern_type glob -i 'z*.jpg' -vf tile=10x1 qc_full.jpg
ffprobe -v error -show_entries format=duration -of csv=p=0 ATOM_elite_reels.mp4
