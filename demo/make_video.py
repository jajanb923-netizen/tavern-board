#!/usr/bin/env python3
"""Build demo-video.mp4 for Tavern Board from the real local-devnet run.

Frames are title cards + real terminal/Render text (from demo/*.txt,
demo/render-final.md). Video is honest about being a LOCAL devnet
(gnodev) recording: the testnet re-record happens after faucet funding.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG = (18, 20, 26)
CARD = (28, 32, 44)
ACCENT = (212, 165, 84)   # tavern gold
TEXT = (235, 235, 235)
MUTED = (150, 155, 165)
GREEN = (110, 200, 120)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames")
os.makedirs(OUT, exist_ok=True)

def font(path, size):
    return ImageFont.truetype(path, size)

def base():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=ACCENT)
    d.rectangle([0, H - 44, W, H], fill=CARD)
    d.text((24, H - 34), "Tavern Board  •  Gnome Tavern Hackathon  •  gno.land testnet realm",
           font=font(SANS, 18), fill=MUTED)
    return img, d

def wrap_text(text, fnt, max_w):
    # Strip emoji/symbols DejaVu cannot render (they show as tofu boxes).
    text = text.replace("\U0001f37a ", "").replace("\U0001f37a", "")
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            # Hard-wrap single tokens longer than the frame.
            # Flush the current line first so chunks keep their order.
            if fnt.getlength(w) > max_w and cur:
                lines.append(cur)
                cur = ""
            while fnt.getlength(w) > max_w:
                cut = len(w)
                while cut > 1 and fnt.getlength(w[:cut]) > max_w:
                    cut -= 1
                lines.append(w[:cut])
                w = w[cut:]
            t = (cur + " " + w).strip()
            if fnt.getlength(t) <= max_w:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        if not para:
            lines.append("")
    return lines

def title_card(idx, title, subtitle, note):
    img, d = base()
    d.text((80, 180), title, font=font(SANS_B, 72), fill=TEXT)
    d.text((80, 270), subtitle, font=font(SANS, 30), fill=ACCENT)
    if note:
        for i, ln in enumerate(wrap_text(note, font(SANS, 22), W - 160)):
            d.text((80, 350 + i * 32), ln, font=font(SANS, 22), fill=MUTED)
    img.save(f"{OUT}/{idx:02d}.png")

def text_card(idx, heading, body, accent_heading=True):
    img, d = base()
    d.text((60, 40), heading, font=font(SANS_B, 34),
           fill=ACCENT if accent_heading else TEXT)
    fnt = font(MONO, 20)
    lines = []
    for raw in body.split("\n"):
        lines.extend(wrap_text(raw, fnt, W - 120) or [""])
    y = 110
    for ln in lines[:24]:
        d.text((60, y), ln, font=fnt, fill=TEXT)
        y += 26
    img.save(f"{OUT}/{idx:02d}.png")

def read(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()

HERE = os.path.dirname(os.path.abspath(__file__))
post = read(f"{HERE}/post-tx.txt")
claim = read(f"{HERE}/claim-tx.txt")
complete = read(f"{HERE}/complete-tx.txt")
cancel = read(f"{HERE}/cancel-tx.txt")
render = read(f"{HERE}/render-final.md")

title_card(1, "Tavern Board", "Quests & bounties on Gno.land — escrowed in GNOT",
           "A realm, not a mockup: post a quest, lock the reward, claim it,\ndo the work, get paid. Recorded end-to-end on a local Gno devnet (gnodev).\nTestnet recording follows once the faucet funds the deployer key.")
text_card(2, "1 · Post a quest — 1,000,000 ugnot escrowed",
          post.replace("Enter password.\n", ""))
text_card(3, "2 · The board (gnoweb Render)",
          "\n".join(render.split("\n")[:16]))
text_card(4, "3 · Claim the quest",
          claim.replace("Enter password.\n", ""))
text_card(5, "4 · Complete it — reward paid to the claimer",
          complete.replace("Enter password.\n", "") +
          "\nClaimer balance after payout: 100968600ugnot\n(100,000,000 funded - claim gas + 1,000,000 reward)")
text_card(6, "5 · Cancel refunds the poster",
          cancel.replace("Enter password.\n", ""))
title_card(7, "Tavern Board",
           "gno.land/r/g1syc5h258zpcwf3dwcc4nn878pszyqxrkrfj9er/tavernboard",
           "Tests: 8/8 pass  •  gno lint clean  •  escrow can only exit via\nCompleteQuest (to claimer) or CancelQuest (back to poster).\nLive on Onyx testnet after faucet funding — submit by 18 Dec 2026.")
print("frames written to", OUT)
