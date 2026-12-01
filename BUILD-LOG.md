# BUILD-LOG.md — Tavern Board (Gnome Tavern Hackathon)

Log build dalam Bahasa Indonesia. Entry berbahasa Inggris (README, kode,
CONCEPT.md) karena itu bahasa hackathon-nya.

## 1 Des 2026 — Sesi build pertama (koordinator)

### Yang sudah selesai
- [x] Toolchain: Go 1.24.0 terpasang (`~/go`), `gno` + `gnokey` + `gnodev`
      di-build dari clone `github.com/gnolang/gno` di `~/workspace/gnoland-src`.
- [x] Konsep dipilih: **Tavern Board** — papan quest/bounty dengan escrow
      `ugnot`. Lihat `CONCEPT.md` (pemetaan kriteria juri).
- [x] Realm ditulis: `tavernboard/` — `types.gno`, `quests.gno`,
      `render.gno`, `tavernboard_test.gno`.
- [x] Test: **8/8 PASS** (`gno test . -v`) — lifecycle lengkap
      (post → claim → complete → payout, cancel → refund, release,
      urutan list) + semua jalur gagal (pembayaran salah, akses ditolak,
      double-claim, quest tidak ada). `gno lint` PASS, `gno fmt -diff` bersih.
- [x] E2E lokal (gnodev devnet, chainid `dev`): SEMUA BERHASIL
      - PostQuest #1 (1.000.000 ugnot escrow) — height 3, gas 5.851.046
      - ClaimQuest #1 oleh key kedua — height 7
      - CompleteQuest #1 — height 9, claimer menerima 1.000.000 ugnot
        (saldo akhir 100.968.600 = 100.000.000 awal − gas claim + hadiah)
      - PostQuest #2 + CancelQuest #2 — height 13, refund jalan
      - Render akhir tersimpan di `demo/render-final.md`
- [x] Key testnet-only dibuat: `tavern`
      `g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er`
      (mnemonic + password di `.secrets/`, mode 600, TIDAK masuk git).
      Key kedua `tavernbob` (`g1rsvckeql2tep0uarjfwfty5dfv2xsq0032epsq`)
      hanya untuk demo lokal.
- [x] README.md, CONCEPT.md, BUILD-LOG.md (file ini) selesai.
- [x] Video demo dibuat dari run lokal (lihat `demo/demo-video.mp4`) —
      HARUS direkam ulang di testnet setelah faucet berhasil.

### Pelajaran teknis (dicatat supaya tidak terulang)
1. **Proxy egress VM vs Go RPC client (PENTING).** `gnokey`/`gno` GAGAL
   total ke RPC publik (`tls: first record does not look like a TLS
   handshake`) karena `tm2/pkg/bft/rpc/lib/client/http/client.go`
   memakai custom `DialContext` yang men-dial alamat RPC langsung,
   mengabaikan `HTTPS_PROXY`. Solusi: patch lokal di clone
   `~/workspace/gnoland-src` — kalau ada proxy env, pakai transport
   standar dengan `Proxy: http.ProxyFromEnvironment`; kalau tidak ada,
   perilaku lama dipertahankan. Setelah patch + rebuild, `gnokey query`
   ke testnet jalan (~1 detik). Patch ini HANYA di clone lokal, bukan
   upstream.
2. **`gno test` di luar repo gagal ambil package.** `gno test` mau
   download `gno.land/p/nt/...` dari chain via RPC (gagal karena poin 1).
   Solusi: jalankan test dari dalam clone repo
   (`examples/gno.land/r/demo/tavernboard`), di situ import resolve
   lokal dan test jalan offline.
3. **Gas PostQuest ~5,85 juta** — contoh di docs (5.000.000) TIDAK CUKUP,
   tx gagal `out of gas` di simulasi. Pakai `-gas-wanted 10000000`
   + `-gas-fee 10000ugnot` untuk semua call. Sudah ditulis di README.
4. **uassert.Equal tidak dukung named type.** `QuestStatus` (named int)
   → "unsupported type". Bandingkan status dengan `uassert.True(t,
   q.Status() == StatusOpen)`.
5. **gnodev hanya prefund key yang ada saat start.** Key yang dibuat
   setelah gnodev jalan saldonya 0 → claim gagal. Solusi: kirim dana
   dari key lama (`gnokey maketx send -to ...`), atau restart gnodev.
6. **Faucet butuh captcha, tidak bisa via curl.** Lihat blokir di bawah.

### ⛔ BLOKIR — butuh parent agent / browser (belum selesai)
1. **FAUCET (penghalang deploy testnet).** Alamat testnet
   `g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er` saldonya **0**.
   Faucet Onyx (`https://faucet.onyx.testnets.gno.land`, via
   https://faucet.gno.land) WAJIB captcha:
   - `drip` tanpa captcha → request menggantung (timeout 20 dtk & 55 dtk)
   - `drip` + captcha dummy → `{"error":{"message":"invalid captcha"}}`
   - `claim`/`checkClaim` tanpa captcha → `invalid captcha request`
   Langkah persis yang dibutuhkan: buka https://faucet.gno.land di
   browser → pilih "Onyx Faucet" → tempel alamat di atas → jumlah
   100 GNOT → selesaikan captcha → submit. Lalu verifikasi:
   `gnokey query bank/balances/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er
   -remote https://rpc.latest.testnets.gno.land:443`
   (harus menunjukkan 100000000ugnot). Deploy butuh ~1-2 GNOT
   (storage deposit ±0,4 GNOT + gas + hadiah demo).
2. **Repo GitHub publik** (`jajanb923-netizen/tavern-board`):
   `gh` CLI tidak login; connector GitHub tidak bisa create repo.
   Perlu dibuat via cloud browser (pola yang sudah terbukti), lalu
   push — siapkan lokal: `git init` + commit sudah disiapkan di
   `~/workspace/gnome-tavern-2026/` (`.secrets/` di-exclude via
   `.gitignore`). Menunggu persetujuan/pembuatan repo.
3. **Deploy testnet + submit DoraHacks** — hanya bisa setelah (1) dan
   (2) selesai. Perintah deploy (setelah dana masuk):
   ```
   gnokey maketx addpkg -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" \
     -pkgdir ~/workspace/gnome-tavern-2026/tavernboard \
     -gas-fee 10000ugnot -gas-wanted 10000000 -max-deposit 1000000ugnot \
     -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 tavern
   ```
   Lalu verifikasi di
   https://latest.testnets.gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard
   dan submit di https://dorahacks.io/hackathon/gnome-tavern/detail
   sebelum **18 Des 2026 01:00 UTC (08:00 WIB)**.
4. **Video demo testnet** — rekam ulang alur yang sama di testnet
   setelah deploy (ganti file `demo/demo-video.mp4`).

### Follow-up (bukan bagian build ini)
- Retention prize $30.000: kalau menang, proyek harus tetap live di
  mainnet sampai checkpoint bulan ke-3 dan ke-6. Itu komitmen 3–6 bulan
  pasca-menang — dicatat, bukan dikerjakan sekarang.
- Deadline submit: **18 Des 2026 01:00 UTC**. Judging 18–21 Des,
  pemenang + KYC 21 Des, payout 23–24 Des.
