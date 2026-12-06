# Arch

[English](README.md)

Plugin Claude Code untuk memilih, membangun, dan menjaga arsitektur yang cocok dengan aplikasi Anda.

Arch mulai dari aplikasi yang ingin dibuat, lalu menyarankan struktur paling sederhana yang memadai. Kadang itu Clean Architecture. Sering kali cukup yang lebih ringan.

| Perintah | Fungsi |
|---|---|
| `/arch:plan <ide aplikasi>` | Menanyakan hal penting, membandingkan pilihan, menulis dokumen arsitektur |
| `/arch:scaffold` | Membuat kerangka kecil yang bisa dijalankan dari rencana yang disetujui |
| `/arch:feature <fitur>` | Menambah fitur di tempat yang tepat |
| `/arch:audit` | Mencari masalah arsitektur beserta bukti file dan baris, tanpa mengubah kode |
| `/arch:decide <pilihan>` | Membandingkan pilihan teknis dan mencatat keputusannya |

## Instalasi

Di Claude Code, ganti `OWNER` dengan akun GitHub tempat repo ini berada:

    /plugin marketplace add OWNER/arch
    /plugin install arch@arch

Mencoba salinan lokal: `claude --plugin-dir ./arch`

## Contoh

    /arch:plan aplikasi booking barbershop, satu developer, rilis dua bulan lagi

## Kontribusi

Issue dan pull request sangat diterima. Jalankan sebelum mengirim:

    python3 -m unittest discover tests
    claude plugin validate .

## Lisensi

[MIT](LICENSE)
