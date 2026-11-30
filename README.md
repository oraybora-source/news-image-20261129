# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/oraybora-source/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/oraybora-source/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

## Entry

- **Bounty:** news-image-20261129 — "Sum up 29 November's world news in one image"
- **Tanggal kontes:** Sunday 29 November 2026
- **Isi:** 40 verified stories across 9 regions (Europe 17, Middle East 8,
  East Asia 3, South Asia 2, Southeast Asia 1, West Africa 4,
  Southern Africa 1, North America 3, Oceania 1) and 5 fields
  (Politics 13, Conflict 10, Sport 13, Science 1, Economy 3).
- **Leads:** Spain general election (PP wins, Sánchez concedes) ·
  two tankers hit mines in the Strait of Hormuz (IRGC claim) ·
  Taiwan local elections final count (KMT 11, DPP 10).
- **Peta:** numbered world map, 40 pins, one per story, with leader lines
  from each pin to its true place; UTC timeline strip with 11 timed
  stories (01:15–22:20); numbered 3-column index of all 40 stories;
  DATE CHECK box listing what was NOT counted (Duterte trial 30 Nov,
  Copa final 28 Nov, Albanese in Mexico 28 Nov, Croatia ruling 27 Nov,
  Poland zone 28 Nov).
- **Status:** every story labelled OFFICIAL, CONFIRMED, REPORTED, or CLAIM
  (6 CLAIM stories, all attributed).
- **Ukuran gambar:** 1024×1024 px, PNG, 213.154 byte (di bawah batas 1 MiB).
- **Deterministik:** dua run menghasilkan byte yang identik
  (sha256 `f9a74aebfabb22766e2f6530bebc59ab2fcc9899bee39f7e006db6fd5d2ceb37`).

## Cara menjalankan

```sh
python3 main.py /output/entry.png manifest-verifikasi-V1.json
```

Program Python 3.13 (stdlib + Pillow) ini menggambar `entry.png` dari
`data/stories.json` (40 cerita terverifikasi + koordinat pin) dan
`data/daratan.json` (poligon daratan untuk peta dan uji pin-di-darat),
dengan font Noto Sans di `fonts/`. Tidak ada jaringan, jam, atau acak
saat runtime — output deterministik.

`main.py` juga menulis manifest verifikasi (`manifest-verifikasi-V1.json`)
yang dipakai skrip `verifikasi-visual.py` pack untuk memeriksa tumpang
tindih, jarak pin, pin-di-darat, dan tinta piksel.

## Sumber

Semua 40 cerita diverifikasi dari sumber primer bertanggal 29 November
2026 (Reuters, Al Jazeera, AP, Kyiv Independent, Xinhua, AFP, QNA,
ESPNcricinfo, ATP Tour, Sky Sports, CEC Taiwan, dan lain-lain); daftar
lengkap + kandidat yang dibuang ada di catatan build
(`news-image-20261129-notes/` di luar repo ini).
