# edit-video-cloud-

## Grinder dalam kotak kaca — edit HyperFrames

- **Video akhir:** `output/grinder-edit-final.mp4` (1080×1920, 30 fps, 15 s, muzik + SFX, −16.4 LUFS)
- **Transkrip & log edit:** `output/TRANSKRIP.md`
- **Projek HyperFrames (boleh diedit):** `grinder-edit/` — `index.html` (footage, kamera, SFX) +
  `compositions/` (hook, complete, features, parts, cta). Semua teks ialah pemboleh ubah komposisi.
  - Render semula: `cd grinder-edit && npx hyperframes@0.10.28 render -f 30 -q delivery -o ../output/grinder-edit-final.mp4`
- **Muzik latar:** `grinder-edit/assets/bgm/bgm-funk-groove.wav` — dijana secara tempatan dengan MusicGen
  (`facebook/musicgen-small`, prompt: funky electronic groove, slap bass, claps, synth plucks, ~115 bpm).
  Dipilih daripada 3 calon (`tools/music/`), EQ untuk speaker telefon, mengecil sekejap di bawah riser
  dan kembali penuh pada CTA. Campuran akhir −16.4 LUFS, true peak −1.1 dBTP.
- **Buang watermark:** `tools/watermark/` — watermark "sparkle" separa lutsinar di bawah kanan
  dibuang dengan *reverse alpha blending* (model bentuk bintang, A≈0.31) + isi jalur tepi sepanjang ira kayu.
  `grinder-edit/assets/video/grinder-clean.mp4` ialah hasilnya.
