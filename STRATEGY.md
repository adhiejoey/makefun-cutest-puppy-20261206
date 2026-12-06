# STRATEGY.md — Draw the Cutest Puppy

## WOW (wajib, diverifikasi di gambar)
**"Aww" dalam 1 detik:** anak anjing golden-cream dengan mata BESAR berkilau (mata
menempati ~1/3 lebar wajah, highlight putih ganda + sparkle), telinga floppy cokelat
gelap yang menjuntai simetris, dan **hidung berbentuk hati** merah-muda gelap di tengah
moncong putih — tiga sinyal "cute" yang dibaca judge AI seketika, sebelum detail lain.

## Diferensiator vs 1.100+ entry lain
- Bukan puppy generik menghadap depan polos: **ekspresi "please adopt me"** — kepala
  sedikit miring, mata menatap langsung ke viewer, lidah kecil menjulur, pita pink
  di telinga, pipi merona, hati-hati kecil melayang di sekeliling.
- Palet hangat konsisten: krem emas + cokelat susu + pink blush di latar peach lembut —
  kontras tinggi, wajah terang di tengah frame, mudah dibaca dalam thumbnail kecil
  (judge membandingkan pasangan gambar, kemungkinan kecil).
- Craft: bayangan lembut di bawah dagu/telinga, outline cokelat tua tipis di semua bentuk
  utama, toe-beans di cakar depan, tapak kaki kecil di sudut sebagai bingkai.

## Komposisi (900×900)
- Latar: gradien vertikal krem → peach + backdrop lingkaran kuning pucat + hati/tapak samar.
- Pusat: kepala besar (cx 450, cy ~400), telinga floppy kiri-kanan menjuntai ke bawah.
- Moncong putih ganda, hidung hati, mulut senyum + lidah pink.
- Bawah: badan + dua cakar depan dengan toe-beans, bayangan tanah elips.
- Sudut: hati kecil + tapak kaki sebagai aksen, tidak menutupi wajah.

## Risiko & mitigasi
- Aliasing tepi bentuk → bentuk besar + outline lembut; hindari garis 1px.
- Ukuran PNG >1 MiB → 900×900 RGB, zlib level 6; target <600 KB.
- Non-determinisme → tanpa random/time; semua posisi hardcode; dua run byte-identical.
- Import pihak ketiga → hanya `math, os, struct, sys, zlib` (stdlib).
