"""Render the custom cards of cards.py into custom/out/.

    python custom/render_cards.py               # every card
    python custom/render_cards.py anakin vader  # some of them
"""
import sys
from pathlib import Path

import card_render as C
from cards import CARDS

HERE = Path(__file__).parent
ASSETS = HERE / "assets"
OUT = HERE / "out"


def main(ids: list[str]) -> None:
    OUT.mkdir(exist_ok=True)
    masks = {}
    for cid in ids or list(CARDS):
        c = dict(CARDS[cid], id=cid)
        missing = [p for p in (c["art"], c["symbol"][0]) if not (ASSETS / p).exists()]
        if missing:
            print(f"{cid}: skipped, missing in custom/assets/: {', '.join(missing)}")
            continue
        c["art"] = ASSETS / c["art"]
        if c["symbol"] not in masks:
            masks[c["symbol"]] = C.death_star_mask(ASSETS / c["symbol"][0], tan=c["symbol"][1])
        C.render(c, OUT / f"{cid}.png", OUT / "work" / cid, masks[c["symbol"]])
        print("saved", OUT / f"{cid}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
