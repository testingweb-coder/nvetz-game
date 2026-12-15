"""Build the GAME OVER card pieces: final/over-<piece>-sharp.png + final/over-<piece>-anim.png (light loop).

over/kit.png is the ms-flare sheet (prompt in over/prompt.txt, ref clear/kit-m.png: the LEVEL CLEAR card's kit, so
both cards are one set), drawn on magenta. Keyed and cut like the clear card (build_clear.main).

    python build_over.py
"""
from build_clear import main

if __name__ == "__main__":
    main("over/kit.png", ("sign", "plank", "go", "restart"), "over")
