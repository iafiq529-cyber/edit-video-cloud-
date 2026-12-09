# edit-video-cloud-

## Grinder dalam kotak kaca — edit HyperFrames

- **Video akhir:** `output/grinder-edit-final.mp4` (1080×1920, 30 fps, 15 s, −15.5 LUFS)
- **Transkrip & log edit:** `output/TRANSKRIP.md`
- **Projek HyperFrames (boleh diedit):** `grinder-edit/` — `index.html` (footage, kamera, SFX) +
  `compositions/` (hook, complete, features, parts, cta). Semua teks ialah pemboleh ubah komposisi.
  - Render semula: `cd grinder-edit && npx hyperframes@0.10.28 render -f 30 -q delivery -o ../output/grinder-edit-final.mp4`
- **Buang watermark:** `tools/watermark/` — watermark "sparkle" separa lutsinar di bawah kanan
  dibuang dengan *reverse alpha blending* (model bentuk bintang, A≈0.31) + isi jalur tepi sepanjang ira kayu.
  `grinder-edit/assets/video/grinder-clean.mp4` ialah hasilnya.
