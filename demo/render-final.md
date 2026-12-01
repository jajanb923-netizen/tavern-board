# 🍺 Tavern Board

Quests and bounties posted by travellers, paid in GNOT held in escrow by this realm. Post a quest, claim one, do the work, get paid — no middleman, no server.

**2 quests · 0 open · 0 claimed · 1 done**

### #1 — Fix the tavern sign

**Reward:** 1000000 ugnot · **Status:** done · **Poster:** `g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er`

**Claimed by:** `g1rsvckeql2tep0uarjfwfty5dfv2xsq0032epsq`

_Posted 01 Dec 2026, 05:24_



Repaint the wooden sign by the door.



---

### #2 — Sweep the common room

**Reward:** 500000 ugnot · **Status:** cancelled · **Poster:** `g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er`

_Posted 01 Dec 2026, 05:26_



Sweep before dusk.



---

## How to use

All commands run with `gnokey` against the Onyx testnet. Replace `tavern` with your own key name.

### Post a quest (reward is escrowed)

```sh
gnokey maketx call \
  -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" \
  -func "PostQuest" -send 1000000ugnot \
  -args "Fix the tavern sign" -args "Repaint the wooden sign by the door." -args 1000000 \
  -gas-fee 5000ugnot -gas-wanted 5000000 \
  -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 \
  tavern
```

### Claim, complete, cancel

```sh
# Claim quest #1 (anyone except the poster)
gnokey maketx call -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" -func "ClaimQuest" -args 1 -gas-fee 5000ugnot -gas-wanted 5000000 -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 tavern

# Complete quest #1 (poster only — pays the reward to the claimer)
gnokey maketx call -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" -func "CompleteQuest" -args 1 -gas-fee 5000ugnot -gas-wanted 5000000 -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 tavern

# Cancel quest #1 (poster only, while still open — refunds the reward)
gnokey maketx call -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" -func "CancelQuest" -args 1 -gas-fee 5000ugnot -gas-wanted 5000000 -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 tavern

# Give a claimed quest back (claimer only)
gnokey maketx call -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" -func "ReleaseQuest" -args 1 -gas-fee 5000ugnot -gas-wanted 5000000 -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 tavern
```

Rules: the reward is locked in the realm when a quest is posted. It can only leave through `CompleteQuest` (to the claimer) or `CancelQuest` (back to the poster). There is no other way to withdraw funds — not even for the board keeper.

