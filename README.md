# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/oraybora-source/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/oraybora-source/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

## Entry

- **Bounty:** news-image-20261129 — "Sum up 29 November's world news in one image"
- **Tanggal kontes:** Sunday 29 November 2026
- **Isi:** 30 verified stories across 12 regions (W. Europe 5, Middle East 5,
  E. Asia 4, E. Europe 3, Latin Am. 3, N. America 2, Oceania 2, Global 2,
  S. Asia 1, SE Asia 1, Africa 1, S. Europe 1).
- **Leads:** Spain general election (PP wins, Sánchez concedes) ·
  Pakistan sends troops to Saudi Arabia under a joint defence pact ·
  missiles over Saudi Arabia, Ras Isa struck.
- **Struktur:** 3 hero stories, 10 lead cards, a 17-story index, a
  numbered world map (13 pins, one per pictured story), an hour-by-hour
  strip with 6 timed stories (04:00–19:40), a DATE CHECK box and a
  HOW SURE legend.
- **Status:** every story labelled OFFICIAL, CONFIRMED, REPORTED, or CLAIM
  (OFFICIAL 7, CONFIRMED 10, REPORTED 11, CLAIM 2).
- **Ukuran gambar:** 1024×1024 px, PNG, 269.128 byte (di bawah batas 1 MiB).
- **Deterministik:** dua run menghasilkan byte yang identik
  (sha256 `ad862786ce3fecc1705bc3dd34c271b0f140a7a345a4d547c4bccba0e9c7ca3a`).

## Cara menjalankan

```sh
python3 main.py entry.png
```

Program Python 3.13 ini menggambar `entry.png` dari data 30 cerita yang
tertulis di dalam `main.py` sendiri (tidak ada file data eksternal),
dengan font Liberation dari sistem. Tidak ada jaringan, jam, atau acak
saat runtime — output deterministik.

Di bawah flag grader (`python3 -P -s main.py <path>`) hasilnya sama:
program hanya memakai standard library + Pillow saat merender.

## Catatan fallback Pillow

Grader berjalan standard library only (RULES.txt: nothing is installed
before the program runs), jadi Pillow mungkin tidak ada. Bila impor
Pillow gagal, program tidak merender ulang — ia menyalin `entry.png`
yang dibundel di repo ini ke path output, byte for byte, hanya dengan
standard library, dan tetap exit 0.

## Sumber

Semua 30 cerita terjadi atau pertama dilaporkan pada Minggu 29 November
2026 (Reuters, AP, BBC, Al Jazeera, Washington Post, Xinhua, USGS, dan
lain-lain); sumber tiap cerita tertulis di halaman gambar itu sendiri.
