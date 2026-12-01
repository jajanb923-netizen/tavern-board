# 🍺 Tavern Board — Quests & Bounties on Gno.land

A quest/bounty board realm on Gno.land: post a quest with a reward in GNOT
held in **escrow by the realm**, let someone claim it, and release the reward
when the work is done. No middleman, no server — the board *is* the app.

Built for the **Gnome Tavern Hackathon** (DoraHacks, $40,000 pool) by
**kunyuk95** (solo).

- **Realm (Onyx testnet):** `gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard`
- **Browse it:** https://latest.testnets.gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard
- **Demo video:** [`demo/demo-video.mp4`](demo/demo-video.mp4)
- **Hackathon:** https://dorahacks.io/hackathon/gnome-tavern/detail

## How it works

```
Open --(ClaimQuest)--> Claimed --(CompleteQuest)--> Done (reward paid to claimer)
Open --(CancelQuest)--> Cancelled (reward refunded to poster)
Claimed --(ReleaseQuest, by claimer)--> Open (reward stays escrowed)
```

| Function | Who | What happens |
|---|---|---|
| `PostQuest(title, description, reward)` + `-send <reward>ugnot` | anyone (EOA) | Creates the quest, locks the reward in the realm |
| `ClaimQuest(id)` | anyone except the poster | Open → Claimed |
| `ReleaseQuest(id)` | the claimer | Claimed → Open (gives the quest back) |
| `CompleteQuest(id)` | the poster | Claimed → Done, reward paid to the claimer |
| `CancelQuest(id)` | the poster, while Open | Open → Cancelled, reward refunded |
| `GetQuest(id)` / `ListQuests()` / `QuestCount()` | anyone | Read-only views |
| `Render(path)` | gnoweb | The whole board as Markdown |

The reward can only ever leave the realm through `CompleteQuest` (to the
claimer) or `CancelQuest` (back to the poster). There is **no withdraw
function** — not even for the board keeper. The keeper can only change the
board's name and description (`SetBoardInfo`).

## Security

- Payments follow Gno's official escrow pattern (see
  `examples/gno.land/r/demo/defi/atomicswap` in the Gno repo):
  `PostQuest` requires a direct user call (`cur.Previous().IsUserCall()`)
  and checks `unsafe.OriginSend()` equals exactly the declared reward, so
  no intermediate realm or `maketx run` script can fake a payment.
- All state changes emit events (`QuestPosted`, `QuestClaimed`,
  `QuestCompleted`, `QuestCancelled`, `QuestReleased`).
- User-supplied text is sanitized before rendering
  (`gno.land/p/nt/markdown/sanitize/v0`).
- Quests live in an `avl.Tree` (O(log n) updates), not a map (O(n) writes).
- Input validation: title 1–120 chars, description ≤ 2000 chars,
  reward must be positive and match the attached coins exactly.

## Try it (Onyx testnet)

Get test GNOT from the faucet at https://faucet.gno.land (pick the Onyx
testnet), then:

```sh
# Post a quest with a 1 GNOT reward (escrowed)
gnokey maketx call \
  -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" \
  -func "PostQuest" -send 1000000ugnot \
  -args "Fix the tavern sign" -args "Repaint the wooden sign by the door." -args 1000000 \
  -gas-fee 10000ugnot -gas-wanted 10000000 \
  -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 \
  <your-key>

# Claim quest #1 (anyone except the poster)
gnokey maketx call \
  -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" \
  -func "ClaimQuest" -args 1 \
  -gas-fee 10000ugnot -gas-wanted 10000000 \
  -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 \
  <your-key>

# Complete quest #1 (poster only — pays the reward to the claimer)
gnokey maketx call \
  -pkgpath "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard" \
  -func "CompleteQuest" -args 1 \
  -gas-fee 10000ugnot -gas-wanted 10000000 \
  -chainid onyx-1 -remote https://rpc.latest.testnets.gno.land:443 \
  <your-key>
```

Note: `PostQuest` needs ~6,000,000 gas (AVL + sanitize + events), so use
`-gas-wanted 10000000`, not the 5,000,000 from the basic docs examples.

## Develop

Requires Go 1.24+ and the Gno toolchain (`gno`, `gnokey`, `gnodev` —
see https://docs.gno.land/builders/getting-started):

```sh
gno fmt ./...    # format
gno lint ./...   # lint
gno test . -v    # 8 tests: full lifecycle + every failure path
gnodev .         # local devnet + gnoweb at http://localhost:8888
```

`gno test` resolves the `gno.land/p/nt/...` imports from the chain by
default; if your network blocks the Go RPC client (egress proxy), run the
tests from inside a checkout of `github.com/gnolang/gno` under
`examples/gno.land/r/demo/tavernboard`, where the same packages resolve
locally.

## Files

```
tavernboard/
  gnomod.toml           module = gno.land/r/g1syc5.../tavernboard
  types.gno             Quest type, status, rendering
  quests.gno            business logic + escrow
  render.gno            Render() — the board as Markdown
  tavernboard_test.gno  8 tests
demo/
  demo-video.mp4        end-to-end run (post → claim → complete → payout)
  *.txt / render-final.md   raw tx receipts + final board state
CONCEPT.md              why this concept, judging-criteria mapping
BUILD-LOG.md            build log (Bahasa Indonesia)
```

## Hackathon notes

- Submission closes **18 Dec 2026, 01:00 UTC**; judging 18–21 Dec.
- Upfront prizes: 1st $2,000, 2nd $1,000, 14× $500 Builder Awards.
  Up to $30,000 further **Builder Retention Prizes** are paid to winners
  who keep the project live on mainnet at the month-3 and month-6
  checkpoints — that is a follow-up commitment after this build, not part
  of the submission.
- Prizes are paid in GNOT (or USDC equivalent if legally required).
- The project name deliberately avoids the "Gno" prefix, per the rules.

## License

MIT
