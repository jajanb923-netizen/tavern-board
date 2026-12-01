# CONCEPT.md — Tavern Board (Gnome Tavern Hackathon, Gno.land)

## Ringkasan
**Tavern Board** adalah papan quest/bounty on-chain di Gno.land testnet:
siapa pun bisa memposting quest dengan hadiah `ugnot` yang di-escrow di realm,
orang lain mengklaim quest itu, dan poster melepas hadiah setelah pekerjaan
selesai. Semua state, pembayaran, dan tampilan hidup di dalam satu realm Gno
— tanpa server, tanpa backend off-chain.

- Nama proyek: **Tavern Board** (tanpa prefix "Gno", sesuai aturan hackathon)
- Realm path (testnet): `gno.land/r/<deployer-g1-address>/tavernboard`
- Repo: `github.com/jajanb923-netizen/tavern-board`
- Hackathon: Gnome Tavern Hackathon (DoraHacks), total pool $40.000
  ($10.000 upfront + hingga $30.000 retention). Submit tutup 18 Des 2026 01:00 UTC.
- Entrant: kunyuk95 (Hendrik, jajanb923@gmail.com), solo.

## Kenapa konsep ini
- **Bukan mockup**: satu realm nyata + escrow `ugnot` sungguhan + Render()
  yang bisa dipakai orang lain langsung dari gnoweb.
- **Menunjukkan kemampuan inti Gno**: persistent state, crossing functions,
  `banker` escrow, events, Render markdown, dan unit test Gno.
- **Berguna**: papan bounty adalah primitif yang dipakai semua ekosistem
  (hackathon, DAO, komunitas). Versi ini kecil tapi lengkap dan aman.
- **Achievable sebelum 18 Des**: satu realm, satu state machine, test penuh,
  deploy testnet, video demo. Tidak ada dependensi eksternal.

## Cara kerja (state machine)
```
Open --(ClaimQuest)--> Claimed --(CompleteQuest)--> Done (hadiah dibayar)
Open --(CancelQuest)--> Cancelled (hadiah dikembalikan ke poster)
Claimed --(ReleaseQuest oleh claimer)--> Open (claimer mundur, hadiah tetap escrow)
```

| Fungsi (crossing) | Siapa | Efek |
|---|---|---|
| `PostQuest(title, description, reward)` + `-send <reward>ugnot` | siapa pun (EOA) | Buat quest, escrow hadiah di realm |
| `ClaimQuest(id)` | siapa pun kecuali poster | Quest Open → Claimed |
| `ReleaseQuest(id)` | claimer | Claimed → Open (lepas klaim) |
| `CompleteQuest(id)` | poster | Claimed → Done, hadiah dikirim ke claimer |
| `CancelQuest(id)` | poster, hanya saat Open | Open → Cancelled, hadiah kembali ke poster |
| `GetQuest(id)`, `ListQuests()`, `QuestCount()` | siapa pun (read-only) | Baca state |
| `Render(path)` | gnoweb | Tampilkan papan sebagai Markdown |

## Keamanan (mengikuti docs Gno)
- Pembayaran memakai pola resmi dari `examples/.../atomicswap`:
  `cur.Previous().IsUserCall()` + `unsafe.OriginSend()` — hanya EOA langsung
  yang bisa meng-escrow, jadi tidak ada realm perantara yang bisa memalsukan
  pembayaran.
- Hadiah hanya bisa keluar lewat dua jalur: `CompleteQuest` (ke claimer) atau
  `CancelQuest` (kembali ke poster). Tidak ada fungsi withdraw umum.
- Validasi input: judul/deskripsi tidak kosong, panjang dibatasi, reward > 0,
  dan harus persis sama dengan koin yang dikirim (`-send`).
- Semua perubahan status memicu `chain.Emit` (QuestPosted, QuestClaimed,
  QuestCompleted, QuestCancelled, QuestReleased).
- Render memakai `sanitize.InlineText` untuk teks dari pengguna.
- Storage: `avl.Tree` untuk quests (tumbuh tanpa batas, update O(log n)),
  bukan map (update O(n)) — sesuai `effective-gno.md`.
- Dana realm tidak pernah bisa ditarik admin: admin hanya bisa mengubah
  deskripsi papan, bukan menyentuh escrow.

## Pemetaan kriteria penilaian
| Kriteria (bobot) | Bukti |
|---|---|
| Technical quality 40% | Escrow `ugnot` nyata, state machine ketat, `gno test` penuh (happy path + semua jalur gagal), pola keamanan resmi Gno, `avl.Tree` |
| User appeal 20% | Alur bounty yang langsung dipahami siapa pun; Render() menampilkan papan lengkap + instruksi `gnokey` siap salin |
| Creativity 20% | Tema tavern (quest board di kedai) — sesuai nama hackathon; hadiah escrow membuat board ini "hidup", bukan sekadar daftar |
| Docs & demo 20% | README lengkap, CONCEPT.md, BUILD-LOG.md, video demo end-to-end di testnet (post → claim → complete → bayar) |

## Arsitektur file
```
~/workspace/gnome-tavern-2026/
  CONCEPT.md            # dokumen ini
  BUILD-LOG.md          # log build (Bahasa Indonesia)
  README.md             # README untuk repo publik (English)
  tavernboard/
    gnomod.toml         # module = gno.land/r/<addr>/tavernboard
    types.gno           # Quest struct + status
    quests.gno          # logika bisnis + escrow
    render.gno          # Render() markdown
    tavernboard_test.gno# gno test: lifecycle + jalur gagal
  demo/
    demo-video.mp4      # screen recording alur testnet
    screenshots/        # bukti gnoweb + tx
```

## Bukan bagian dari build ini
- Retention prize $30.000 butuh proyek tetap live di mainnet 3–6 bulan
  setelah menang — dicatat sebagai komitmen follow-up, bukan bagian build.
- Tidak ada mainnet, tidak ada dana nyata: semua di testnet Onyx
  (`chainid` onyx-1) dengan faucet `ugnot`.
