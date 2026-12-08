"""Put the original 2D sprites from the first Godot version (old/textures) back into the game.
Crops each to its pixels, turns it nose-up (the game's convention) and scales it to the size the game uses."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "old" / "textures"
ART = ROOT / "godot-krankluftrum" / "art"

# old file, new sprite, degrees counter-clockwise to face up, longest side in px
JOBS = [
    ("playertexture_ph.png", "sprites/player.png", 0, 178),
    ("0000.png", "sprites/enemy_fighter.png", -90, 148),
    ("Heli0000.png", "sprites/enemy_heli.png", 180, 158),
    ("missile_Truck.png", "sprites/missile_truck.png", 90, 118),
]

for src, dst, turn, size in JOBS:
    im = Image.open(OLD / src).convert("RGBA")
    im = im.crop(im.getbbox()).rotate(turn, expand=True)
    k = size / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(ART / dst)
    print(dst, im.size)

# Malte's icon: centred on a square canvas
ic = Image.open(OLD / "saabforicon.png").convert("RGBA")
ic = ic.crop(ic.getbbox())
side = max(ic.size)
sq = Image.new("RGBA", (side, side))
sq.paste(ic, ((side - ic.width) // 2, (side - ic.height) // 2))
sq.resize((256, 256), Image.LANCZOS).save(ART.parent / "icon.png")
print("icon.png 256x256")
