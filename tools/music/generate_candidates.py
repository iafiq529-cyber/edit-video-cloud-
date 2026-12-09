import torch, numpy as np, soundfile as sf, time
from transformers import MusicgenForConditionalGeneration, AutoProcessor
torch.manual_seed(7); torch.set_num_threads(4)
prompts = {
 "A_trap": "energetic modern trap pop instrumental, punchy 808 bass, crisp hi-hats, bright synth hook, confident product showcase, 110 bpm, no vocals",
 "B_funk": "upbeat funky electronic groove, slap bass, claps, catchy synth plucks, satisfying tech unboxing commercial, 115 bpm, no vocals",
 "C_hiphop": "hard hitting cinematic hip hop beat, deep bass, snappy drums, metallic industrial percussion, powerful tool commercial, 100 bpm, no vocals",
}
proc = AutoProcessor.from_pretrained("facebook/musicgen-small")
model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")
sr = model.config.audio_encoder.sampling_rate
inp = proc(text=list(prompts.values()), padding=True, return_tensors="pt")
t=time.time()
with torch.no_grad():
    audio = model.generate(**inp, do_sample=True, guidance_scale=3.0, max_new_tokens=int(17*50))
print("gen secs", time.time()-t, audio.shape, sr)
for name, a in zip(prompts, audio):
    sf.write(f"bgm/{name}.wav", a[0].numpy(), sr)
