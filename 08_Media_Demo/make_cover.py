# -*- coding: utf-8 -*-
"""Render the 1920x1080 cover for the Gemma 305 CodeFest submission."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
OUT = BASE / "cover_16x9.png"

W, H = 1920, 1080
BG = (5, 9, 18)
CYAN = (0, 229, 255)
GOLD = (251, 191, 36)
GREEN = (16, 185, 129)
WHITE = (255, 255, 255)
SLATE = (148, 163, 184)
LINE = (18, 32, 56)

brand = ImageFont.truetype("arialbd.ttf", 92)
title = ImageFont.truetype("arialbd.ttf", 58)
sub = ImageFont.truetype("arial.ttf", 34)
chip = ImageFont.truetype("arialbd.ttf", 24)
mono = ImageFont.truetype("consola.ttf", 24)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=LINE, width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=LINE, width=1)
    d.rectangle([0, 0, W, 6], fill=CYAN)
    d.rectangle([0, H - 6, W, H], fill=CYAN)

    d.text((90, 130), "PHANToM", font=title, fill=WHITE)
    d.text((90, 200), "Governance Agent", font=brand, fill=CYAN)
    d.text((90, 330), "Deterministic guardrails around Gemma 4", font=sub, fill=WHITE)
    d.text((90, 375), "VRAM fuse  |  damping  |  loop limit  |  PII block  |  ZDR wipe", font=sub, fill=SLATE)

    chips = [("CodeFest 305 - Session B", GOLD), ("Gemma 4", GREEN), ("6/6 tests PASS", CYAN), ("ZDR 0.00 MB", CYAN)]
    y = 470
    for label, color in chips:
        bbox = chip.getbbox(label)
        tw = bbox[2] - bbox[0]
        d.rounded_rectangle([90, y, 90 + tw + 44, y + 46], radius=10, outline=color, width=2)
        d.text((112, y + 10), label, font=chip, fill=color)
        y += 64

    d.text((90, 780), "Kaggle Writeup + Public Notebook + Public Repo", font=mono, fill=SLATE)

    # Right: governance loop motif
    cx, cy = 1420, 520
    d.ellipse([cx - 190, cy - 190, cx + 190, cy + 190], outline=CYAN, width=3)
    d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], outline=(30, 60, 90), width=2)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GREEN)
    import math
    for k in range(6):
        a = math.radians(k * 60)
        x, yy = cx + 190 * math.cos(a), cy + 190 * math.sin(a)
        d.ellipse([x - 12, yy - 12, x + 12, yy + 12], fill=BG, outline=GOLD, width=3)
        d.line([(cx, cy), (x, yy)], fill=LINE, width=2)
    d.text((cx - 150, cy + 240), "GOVERNED LOOP", font=chip, fill=CYAN)

    img.save(OUT)
    print(f"[OK] cover saved: {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
