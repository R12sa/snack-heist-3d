import json, subprocess, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voice")); k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
KID = 0.75 * k.get_voice_style("am_liam") + 0.25 * k.get_voice_style("am_michael")
DAD = 0.7 * k.get_voice_style("am_onyx") + 0.3 * k.get_voice_style("am_fenrir")
TEACHER = k.get_voice_style("af_bella")
L = [("In this town, everyone hated me. For no reason.", .95, .4, -1, KID, "t_hook"),
     ("I just moved here. So I decided to be nice to everyone.", 1.04, .3, 0, KID, "t_arrive"),
     ("I helped a lady carry her groceries...", 1.0, .2, 0, KID, "t_bag"),
     ("and she called the police.", 1.0, .35, 1, KID, "t_cops"),
     ("I gave a kid a hundred dollars.", 1.02, .3, 0, KID, "t_money"),
     ("His mom said I kidnapped him.", 1.04, .35, 1, KID, "t_kidnap"),
     ("I saved a dog. The owner said I stole it.", 1.05, .4, 1, KID, "t_dog"),
     ("Okay. I'm done being nice.", .95, .45, -1, KID, "t_done"),
     ("So I went to school. And sat down.", 1.0, .25, 0, KID, "t_school"),
     ("You're suspended.", .95, .3, 0, TEACHER, "t_suspend"),
     ("For what?", .95, .2, 0, KID, "t_forwhat"),
     ("Being suspicious.", .9, .4, 0, TEACHER, "t_suspicious"),
     ("So I went home. And my own mom locked me out.", 1.0, .4, -1, KID, "t_locked"),
     ("Turns out the whole town had a group chat about me.", 1.05, .4, 1, KID, "t_chat"),
     ("So I found the mayor. And asked why everyone hates me.", 1.06, .3, 0, KID, "t_mayor"),
     ("You're the reason we have taxes.", .92, .35, 0, DAD, "t_taxes"),
     ("Bro. I literally just moved here.", .98, .4, 0, KID, "t_moved"),
     ("Then he shows me a picture. And it's me.", 1.0, .3, -1, KID, "t_photo"),
     ("In a suit. Next to a sign. New mayor. Taxes up five hundred percent.", 1.06, .35, 1, KID, "t_sign"),
     ("Turns out I have a twin. And he was the old mayor.", 1.02, .4, -1, KID, "t_twin"),
     ("And the whole town thought I was him.", 1.0, .4, 0, KID, "t_thought"),
     ("So I ran for mayor.", 1.0, .3, 1, KID, "t_run"),
     ("And I won.", .95, .35, 2, KID, "t_won"),
     ("First thing I did? Lowered everyone's taxes.", 1.04, .3, 1, KID, "t_lower"),
     ("Except my brother's.", .95, .6, 0, KID, "t_except"),
     ("Be honest. Would you have done it too?", 1.04, 1.2, 1, KID, "t_end")]
sr = 24000; out = []; meta = []; t = 0
for i, (txt, sp, gap, pc, voice, shot) in enumerate(L):
    sp *= 1.05; gap *= 0.9
    a, sr = k.create(txt, voice=voice, speed=sp, lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 240):nz[-1] + 600]
    sf.write("_l.wav", a, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "_l.wav", "-af", f"rubberband=pitch={1 + pc/100:.3f}:formant=preserved", "_p.wav"], check=True)
    a, _ = sf.read("_p.wav", dtype="float32")
    d = len(a) / sr; meta.append(dict(i=i, text=txt.replace("...", ""), start=round(t, 3), dur=round(d, 3), gap=gap, shot=shot, dad=voice is DAD)); out.append(a)
    out.append(np.zeros(int(gap * sr), dtype=np.float32)); t += d + gap
sf.write("story_raw.wav", np.concatenate(out), sr); json.dump(meta, open("story.json", "w"), indent=1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "story_raw.wav", "-af",
    "highpass=f=80,equalizer=f=220:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,equalizer=f=7500:t=q:w=1:g=-2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,aecho=0.85:0.5:28:0.10,aresample=48000",
    "story.wav"], check=True)
a, sr = k.create("Mrreeow!", voice=k.get_voice_style("af_sky"), speed=0.8, lang="en-us")
nz=np.where(np.abs(a)>0.01)[0]; a=a[nz[0]:nz[-1]+400]; sf.write("_m.wav", a, sr)
subprocess.run(["ffmpeg","-v","error","-y","-i","_m.wav","-af","rubberband=pitch=1.6:formant=shifted,highpass=f=300,aecho=0.8:0.6:40:0.2,volume=1.6,aresample=48000","meow.wav"],check=True)
print(round(t, 1))
