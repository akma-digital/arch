<div align="center">

# Arch

**Pilih, bangun, dan jaga arsitektur yang cocok untuk aplikasi Anda, langsung di Claude Code.**

[![Versi](https://img.shields.io/badge/versi-0.1.0-blue)](.claude-plugin/plugin.json)
[![Lisensi: MIT](https://img.shields.io/badge/lisensi-MIT-green)](LICENSE)
[![Plugin Claude Code](https://img.shields.io/badge/Claude_Code-plugin-d97757)](https://code.claude.com/docs/en/plugins)

[English](README.md) · **Bahasa Indonesia**

[Instalasi](#instalasi) · [Mulai cepat](#mulai-cepat) · [Skill](#skill) · [Pemeriksa batas](#pemeriksa-batas) · [Kontribusi](#kontribusi)

</div>

---

Asisten AI menulis kode dengan cepat, tetapi jarang berhenti untuk bertanya bagaimana kode itu sebaiknya disusun. Arch menambahkan langkah tersebut. Arch menanyakan aplikasi yang ingin Anda buat, mengusulkan arsitektur paling sederhana yang memenuhi kebutuhan, dan menunggu persetujuan Anda sebelum menulis apa pun.

- **Sesuai aplikasi Anda.** Clean Architecture adalah salah satu pilihan, bukan jawaban bawaan.
- **Diingat.** Keputusan tersimpan di repositori, sehingga sesi berikutnya mengikutinya.
- **Berdasarkan bukti.** Setiap temuan audit menyebutkan file, baris, dan dampaknya.

## Instalasi

Anda memerlukan [Claude Code](https://code.claude.com/docs). Pemeriksa batas juga memerlukan Python 3.10 atau lebih baru.

Jalankan di Claude Code, dengan mengganti `OWNER` dengan akun GitHub tempat repositori ini berada:

```text
/plugin marketplace add OWNER/arch
/plugin install arch@arch
```

<details>
<summary>Mencoba dari salinan lokal</summary>

```bash
git clone https://github.com/OWNER/arch.git
claude --plugin-dir ./arch
```

</details>

## Mulai cepat

Jelaskan aplikasi Anda:

```text
/arch:plan aplikasi booking barbershop, satu developer, rilis dua bulan lagi
```

Tinjau usulannya. Setelah Anda setujui, bangun bagian pertama yang bisa berjalan, lalu lanjutkan:

```text
/arch:scaffold
/arch:feature pelanggan bisa membatalkan booking
```

Sudah punya kode? Mulai dengan `/arch:audit`.

```mermaid
flowchart LR
    New([Aplikasi baru]) --> plan["/arch:plan"]
    plan --> scaffold["/arch:scaffold"]
    scaffold --> feature["/arch:feature"]
    feature -->|fitur berikutnya| feature
    Existing([Aplikasi lama]) --> audit["/arch:audit"]
    audit --> fix[Perbaiki temuan]
    fix --> feature
    decide["/arch:decide"] -.->|kapan saja| feature
```

## Skill

| Skill | Gunakan untuk | Mengubah file? |
|---|---|---|
| [`/arch:plan`](#archplan) | Memilih dan mendokumentasikan arsitektur | Hanya dokumen, setelah disetujui |
| [`/arch:scaffold`](#archscaffold) | Membuat kerangka yang bisa dijalankan | Ya, setelah disetujui |
| [`/arch:feature`](#archfeature) | Menambah fitur di tempat yang tepat | Ya, setelah disetujui |
| [`/arch:audit`](#archaudit) | Mencari masalah arsitektur | Tidak pernah mengubah kode |
| [`/arch:decide`](#archdecide) | Mengambil dan mencatat keputusan teknis | Satu catatan, setelah disepakati |

### `/arch:plan`

```text
/arch:plan [aplikasi yang ingin dibuat]
```

Mengajukan maksimal empat pertanyaan yang dapat mengubah rancangan, lalu membandingkan dua atau tiga pilihan, termasuk yang paling sederhana. Usulannya memuat alasan, kekurangan, dan tanda kapan arsitektur yang lebih kompleks mulai diperlukan.

### `/arch:scaffold`

```text
/arch:scaffold [fitur pertama]
```

Membangun satu fitur nyata yang paling kecil melalui semua lapisan beserta tesnya, bukan folder kosong. Tidak menimpa file tanpa bertanya. Hanya berjalan jika Anda mengetiknya.

### `/arch:feature`

```text
/arch:feature <fitur yang ditambahkan>
```

Menunjukkan letak setiap perubahan dan alasannya, lalu menulis kode mulai dari aturan bisnis dan menjalankan tes. Jika fitur tidak cocok dengan arsitektur, Arch mengatakannya dan memberi pilihan.

### `/arch:audit`

```text
/arch:audit [folder atau topik]
```

Meninjau ketergantungan kode, kepemilikan data, hak akses, penanganan kegagalan, kerumitan berlebih, dan lainnya. Temuan diurutkan menurut tingkat keparahan, masing-masing dengan perbaikan terkecilnya.

### `/arch:decide`

```text
/arch:decide PostgreSQL atau MongoDB?
```

Membandingkan pilihan, termasuk tidak mengubah apa pun, lalu menyimpan hasilnya sebagai [catatan keputusan arsitektur](https://adr.github.io/) (ADR).

## Yang ditambahkan ke proyek Anda

```text
docs/architecture/
├── ARCHITECTURE.md     Gambaran sistem, diagram, susunan kode, dan aturan
├── boundaries.json     Aturan untuk pemeriksa batas (Python, JS, TS)
├── adr/                Keputusan beserta alasannya
└── audits/             Laporan audit, jika ingin disimpan
```

## Pemeriksa batas

Skrip kecil yang menemukan impor melingkar dan pelanggaran aturan lapisan. Skrip ini hanya memakai pustaka standar Python dan tidak pernah menjalankan kode Anda.

Misalnya, aturan berikut memisahkan logika bisnis dari database:

```json
{
  "layers": [
    { "name": "domain", "paths": ["src/domain/**"], "may_import": [] },
    { "name": "infra", "paths": ["src/infra/**"], "may_import": ["domain"] }
  ]
}
```

Impor dengan arah yang salah akan dilaporkan:

```console
$ python3 scripts/check_boundaries.py --root path/ke/proyek
src/domain/booking.ts:1: layer 'domain' may not import 'infra' (src/infra/database.ts)
2 files checked, 1 problem(s), 0 already known.
```

| Kode keluar | Arti |
|---|---|
| `0` | Tidak ada masalah terdeteksi |
| `1` | Ada masalah |
| `2` | Tidak bisa diperiksa |

Lihat [referensi aturan](references/boundaries.md) untuk semua opsi.

## Batasan

- Pemeriksa membaca Python, JavaScript, dan TypeScript. Skill dapat dipakai untuk bahasa apa pun.
- Alias path dan paket monorepo harus ditulis di `aliases`. **Impor yang tidak dikenali saat ini dilewati tanpa peringatan**, sehingga hasil bersih mungkin melewatkan pelanggaran.
- Arch memberi rekomendasi, bukan jaminan. Tinjau dahulu sebelum dijadikan pegangan.

## Kontribusi

Issue dan pull request sangat diterima. Anda bisa mulai dengan:

- Melaporkan hasil pemeriksa yang salah, sebaiknya dengan tes yang gagal.
- Menambah jenis aplikasi di [panduan arsitektur](references/choosing.md).
- Menyempurnakan salah satu [skill](skills).

Sebelum membuat pull request, jalankan:

```bash
python3 -m unittest discover tests
claude plugin validate .
```

<details>
<summary>Susunan repositori</summary>

```text
.claude-plugin/   Manifes plugin dan marketplace
skills/           Satu folder untuk tiap skill
references/       Panduan yang dibaca skill saat diperlukan
scripts/          Pemeriksa batas
tests/            Tes pemeriksa
```

</details>

## Lisensi

Dirilis dengan [Lisensi MIT](LICENSE).
