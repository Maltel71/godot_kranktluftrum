"""Post-process raw Blender renders into art/sprites, draw pickups + night variants, ground tiles, icon, contact sheet.
Run after render_sprites.py:  python post_sprites.py   (needs pillow + numpy)"""
import json, os, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageChops, ImageFont

T = os.path.dirname(os.path.abspath(__file__)); RAW = T + "/raw/"
G = os.path.abspath(T + "/../godot-krankluftrum"); SPR = G + "/art/sprites/"; GND = G + "/art/ground/"
os.makedirs(SPR, exist_ok=True); os.makedirs(GND, exist_ok=True)
PAD = 4
# name -> longest side in px (spec); LINK: name -> master (same px-per-unit as master, physically consistent)
SIZE = {"player": 170, "nuke_plane": 180, "enemy_fighter": 140, "enemy_heli": 150, "boss_heli": 420, "missile_truck": 110,
        "tank": 130, "blimp": 640, "blimp_propeller": 110, "boss_bomber": 760, "bomb": 36, "nuke": 70, "missile": 70,
        "house1": 150, "house2": 150, "taller_house": 170, "church": 220, "silo": 110, "tree": 110, "tree2": 100, "tree3": 120,
        "phone_tower": 90, "street_light": 40, "barrel": 30, "box": 40, "garage_tent": 150, "hangar": 360, "berg_hangar": 380,
        "nuclear_building": 420, "nuclear_tower": 300, "boat": 160}
LINK = {"missile_truck_launcher": "missile_truck", "tank_turret": "tank",
        "blimp_turret": "blimp", "bomber_gun": "boss_bomber"}
MIRROR = {"player", "nuke_plane"}  # the model's left tail boom is kinked; copy the right half over it
meta_out = {}; ppu_final = {}


def trim(im, center):
    a = np.array(im)[..., 3]; ys, xs = np.where(a > 6)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    if center:
        h = max(abs(x0 - 512), abs(x1 - 512), abs(y0 - 512), abs(y1 - 512)); x0, x1, y0, y1 = 512 - h, 512 + h, 512 - h, 512 + h
    return x0, y0, x1, y1


def process(name):
    im = Image.open(RAW + name + ".png").convert("RGBA"); m = json.load(open(RAW + name + ".json")); upp = m["units_per_px"]
    if name in MIRROR:
        c = int(round(512 + m["pins"]["axis"][0] / upp)); a = np.array(im)
        w = min(c, 1024 - c); a[:, c - w:c] = a[:, c:c + w][:, ::-1]; im = Image.fromarray(a)
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.22)).enhance(1.1)
    im = Image.merge("RGBA", (*rgb.split(), im.split()[3]))
    x0, y0, x1, y1 = trim(im, m["center"])
    if name in LINK: s = ppu_final[LINK[name]] * upp
    else:
        s = SIZE[name] / max(x1 - x0, y1 - y0); ppu_final[name] = s / upp
    ppu_final.setdefault(name, s / upp)
    s = min(s, 1.0) if name not in LINK else s
    crop = im.crop((x0, y0, x1, y1)); W, H = max(1, round((x1 - x0) * s)), max(1, round((y1 - y0) * s))
    crop = crop.resize((W, H), Image.LANCZOS)
    out = Image.new("RGBA", (W + 2 * PAD, H + 2 * PAD), (0, 0, 0, 0)); out.paste(crop, (PAD, PAD))
    out = out.filter(ImageFilter.UnsharpMask(radius=1, percent=40, threshold=2))
    out.save(SPR + name + ".png")
    pins = {k: [round((512 + u / upp - x0) * s + PAD - out.width / 2, 1), round((512 - v / upp - y0) * s + PAD - out.height / 2, 1)]
            for k, (u, v) in m["pins"].items() if k != "axis"}
    meta_out[name] = {"size": [out.width, out.height], "pins_px_from_center": pins, "centered_pivot": m["center"]}
    return out


order = sorted(os.path.basename(f)[:-5] for f in os.listdir(RAW) if f.endswith(".json"))
masters = [n for n in order if n not in LINK]; names_done = {}
for n in masters + [n for n in order if n in LINK]:
    names_done[n] = process(n)


# ---------------------------------------------------------------- rotors: his chopper-blades PNG (alpha kept, recoloured per variant)
def rotor(name, size, dark, boost):
    im = Image.open("C:/Users/birka/Desktop/godot_kranktluftrum/old/textures/chopper-blades-spinning-400x400.png").convert("RGBA")
    a = im.split()[3].point(lambda v: min(255, int(v * boost))); out = Image.new("RGBA", im.size, dark + (0,)); out.putalpha(a)
    out = out.crop(out.getbbox()).resize((size, size), Image.LANCZOS)
    canvas = Image.new("RGBA", (size + 2 * PAD,) * 2, (0, 0, 0, 0)); canvas.paste(out, (PAD, PAD)); canvas.save(SPR + name + ".png")
    names_done[name] = canvas; meta_out[name] = {"size": list(canvas.size), "centered_pivot": True}


rotor("heli_rotor", 190, (52, 54, 56), 2.2); rotor("boss_heli_rotor", 520, (30, 32, 34), 2.6)


# ---------------------------------------------------------------- night variants
def night(name):
    im = names_done[name].copy(); a = im.split()[3]
    rgb = ImageChops.multiply(im.convert("RGB"), Image.new("RGB", im.size, (70, 88, 150)))
    rgb = ImageEnhance.Brightness(rgb).enhance(1.35)
    lit = Image.new("L", im.size, 0); d = ImageDraw.Draw(lit); rnd = random.Random(hash(name) & 0xffff); am = np.array(a)
    n = 0
    while n < 7:
        x, y = rnd.randrange(8, im.width - 12), rnd.randrange(8, im.height - 14)
        if am[y:y + 10, x:x + 7].min() > 200: d.rectangle((x, y, x + 5, y + 8), fill=255); n += 1
    glow = lit.filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, v * 2))
    warm = Image.new("RGB", im.size, (255, 196, 96)); core = Image.composite(warm, rgb, lit)
    out = Image.composite(warm, core, glow.point(lambda v: int(v * .35)))
    out.putalpha(a); out.save(SPR + name + "_night.png")
    meta_out[name + "_night"] = {"size": list(out.size)}; names_done[name + "_night"] = out


for n in ("house1", "house2", "taller_house", "church"): night(n)


# ---------------------------------------------------------------- pickups (supersampled, flat badge icons)
def badge(name, col, glyph):
    S = 256; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, S - 6, S - 6), fill=(28, 32, 38, 255)); d.ellipse((20, 20, S - 20, S - 20), fill=col)
    lighter = tuple(min(255, int(c * 1.25)) for c in col[:3]) + (255,)
    d.arc((34, 34, S - 34, S - 34), 200, 290, fill=lighter, width=10)
    glyph(d, S); im = im.resize((64, 64), Image.LANCZOS); im.save(SPR + name + ".png"); names_done[name] = im
    meta_out[name] = {"size": [64, 64]}


dark = (36, 30, 12, 255)


def g_power(d, S):  # double chevron
    for dy in (0, 52): d.polygon([(70, 140 + dy - 40), (128, 82 + dy - 40), (186, 140 + dy - 40), (186, 172 + dy - 40), (128, 114 + dy - 40), (70, 172 + dy - 40)], fill=dark)


def g_repair(d, S):  # plus
    d.rectangle((108, 64, 148, 192), fill=(255, 255, 255, 255)); d.rectangle((64, 108, 192, 148), fill=(255, 255, 255, 255))


def g_bomb(d, S):
    d.ellipse((72, 98, 184, 210), fill=(34, 34, 36, 255)); d.rectangle((112, 80, 144, 106), fill=(34, 34, 36, 255))
    d.line((128, 80, 150, 54), fill=(34, 34, 36, 255), width=8); d.ellipse((140, 40, 166, 66), fill=(255, 236, 140, 255))
    d.ellipse((90, 116, 112, 138), fill=(120, 120, 124, 255))


badge("pickup_power", (242, 194, 48, 255), g_power); badge("pickup_repair", (70, 168, 86, 255), g_repair); badge("pickup_bomb", (236, 130, 40, 255), g_bomb)


# ---------------------------------------------------------------- ground tiles (periodic noise)
N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)


def pnoise(cells, seed):
    r = np.random.RandomState(seed); g = r.rand(cells, cells).astype(np.float32)
    fx = xx / N * cells; fy = yy / N * cells; x0 = np.floor(fx).astype(int); y0 = np.floor(fy).astype(int)
    tx = fx - x0; ty = fy - y0; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
    a, b = g[y0 % cells, x0 % cells], g[y0 % cells, (x0 + 1) % cells]; c, e = g[(y0 + 1) % cells, x0 % cells], g[(y0 + 1) % cells, (x0 + 1) % cells]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + e * tx) * ty


def fbm(seed, base=4, octs=4):
    t = 0; amp = 1; tot = 0
    for i in range(octs): t = t + amp * pnoise(base * 2 ** i, seed + i); tot += amp; amp *= .5
    return t / tot


def col(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], np.float32)


def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]


def save_tile(name, arr):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(GND + name + ".png")


def wrapd(v, period): d = np.abs(((v + period / 2) % period) - period / 2); return d  # distance to nearest multiple of period


def stripe(v, c, w, soft=1.5): return np.clip((w - wrapd(v - c, N)) / soft, 0, 1)


# village
f = fbm(1, 3); g = fbm(2, 12, 3)
img = mix(col(0x6b8a48), col(0x56743b), f) * (0.94 + .12 * g[..., None])
cell = 128; ci = (yy // cell).astype(int) * 7 + (xx // cell).astype(int); fields = np.random.RandomState(5).rand(64)[ci % 64]
kinds = [col(0x8a9a4e), col(0x9d9a56), col(0x7a6a46), col(0x5d7d3e)]
for i, k in enumerate(kinds):
    msk = ((fields * 4).astype(int) == i).astype(np.float32); img = mix(img, k * (0.92 + .1 * g[..., None]), msk * .75)
rows = (np.sin(xx * 2 * np.pi / 8) * .5 + .5) * ((fields * 4).astype(int) == 2)  # ploughed rows
img = img * (1 - .08 * rows[..., None])
edge = np.minimum(wrapd(xx, cell), wrapd(yy, cell)); img = img * (1 - .12 * np.clip(1 - edge / 3, 0, 1)[..., None])
trk = np.maximum(stripe(xx + 10 * np.sin(yy * 2 * np.pi / 256), 90, 7), stripe(yy + 8 * np.sin(xx * 2 * np.pi / 512 * 2), 340, 6))
img = mix(img, col(0x9b8460) * (0.9 + .15 * g[..., None]), trk * .9)
save_tile("ground_village", img)
# sea
f = fbm(11, 4); g = fbm(12, 16, 3)
wave = np.sin((xx * 3 + yy * 2) * 2 * np.pi / N * 2 + f * 9) * .5 + .5
img = mix(col(0x2b5b7c), col(0x37708f), f) * (0.96 + .08 * wave[..., None])
crest = np.clip((wave - .86) * 7, 0, 1) * (g > .45); img = mix(img, col(0x8fc0d6), crest * .2)
save_tile("ground_sea", img)
# beach (tiles vertically only)
f = fbm(21, 4); g = fbm(22, 16, 3)
shore = 250 + 26 * np.sin(yy * 2 * np.pi / N * 2) + 14 * np.sin(yy * 2 * np.pi / N * 5 + 1) + 20 * (f - .5)
d = xx - shore
sand = mix(col(0xdcc890), col(0xcdb87d), g) * (0.97 + .06 * f[..., None])
wet = np.clip(1 - np.abs(d + 14) / 24, 0, 1); sand = mix(sand, col(0xa89870), wet * .6)
sh = mix(col(0x5fb2b0), col(0x2f6f8c), np.clip(d / 220, 0, 1)) * (0.97 + .06 * g[..., None])
foam = np.clip(1 - np.abs(d - 4) / 5, 0, 1) * (.5 + .5 * g)
img = np.where((d < 0)[..., None], sand, sh); img = mix(img, col(0xf2f6f2), foam * .8)
save_tile("ground_beach", img)
# airbase
f = fbm(31, 3); g = fbm(32, 24, 2)
img = mix(col(0x6a8447), col(0x58733c), f) * (0.95 + .1 * g[..., None])
conc = np.maximum(stripe(xx, 256, 38, 2), stripe(yy, 130, 34, 2)); pat = np.maximum(conc, ((wrapd(xx - 60, N) < 50) & (wrapd(yy - 400, N) < 40)).astype(np.float32))
slab = mix(col(0x8d8e89), col(0x7f807c), g) * (0.97 + .06 * f[..., None])
img = mix(img, slab, pat)
dash = ((((yy // 24) % 2) == 0) & (wrapd(xx, 256) < 1.5) & (wrapd(xx, 256) <= 1.5)).astype(np.float32) * (wrapd(xx - 256, N) < 1.5)
dash2 = ((((xx // 24) % 2) == 0)).astype(np.float32) * (wrapd(yy - 130, N) < 1.5)
mk = np.clip(dash + dash2, 0, 1) * pat; img = mix(img, col(0xd8c870), mk * .55)
save_tile("ground_airbase", img)
# concrete
f = fbm(41, 4); g = fbm(42, 32, 2)
slabid = ((yy // 128).astype(int) * 5 + (xx // 128).astype(int)); tone = np.random.RandomState(7).rand(32)[slabid % 32]
img = mix(col(0x8a8b87), col(0x9a9b96), tone) * (0.95 + .08 * f[..., None]) * (0.97 + .05 * g[..., None])
jt = np.maximum(stripe(xx, 0, 1.4, 1), stripe(yy, 0, 1.4, 1)) * 1.0; jt = np.maximum(jt, np.maximum(stripe(xx, 128, 1.4, 1), np.maximum(stripe(yy, 128, 1.4, 1), np.maximum(stripe(xx, 256, 1.4, 1), np.maximum(stripe(yy, 256, 1.4, 1), np.maximum(stripe(xx, 384, 1.4, 1), stripe(yy, 384, 1.4, 1)))))))
img = img * (1 - .38 * jt[..., None]); stain = np.clip((fbm(43, 5) - .62) * 5, 0, 1); img = mix(img, col(0x5d5e5a), stain * .35)
save_tile("ground_concrete", img)
# industrial
f = fbm(51, 6); g = fbm(52, 64, 2); r = np.random.RandomState(53).rand(N, N).astype(np.float32)
img = mix(col(0x4a4c4d), col(0x5c5e5d), f) * (0.9 + .2 * r[..., None]) * (0.96 + .08 * g[..., None])
gravel = np.clip((fbm(54, 4) - .52) * 6, 0, 1); img = mix(img, col(0x7a766c) * (0.88 + .2 * r[..., None]), gravel * .6)


def pipe(c, w, horizontal, colr):
    global img
    d = (yy if horizontal else xx) - c; t = np.clip(1 - np.abs(d) / w, 0, 1); shade = .55 + .6 * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)) * np.clip(1 - (d / w + .35) ** 2 * .6, 0, 1)
    img = mix(img, colr[None, None, :] * shade[..., None], (t > 0).astype(np.float32))
    along = xx if horizontal else yy; sup = (wrapd(along - 64, 128) < 4).astype(np.float32) * (t > 0)
    img = img * (1 - .25 * sup[..., None])


pipe(80, 11, True, col(0x7c8a92)); pipe(412, 8, False, col(0x8a6a50))
save_tile("ground_industrial", img)
# city night
r = np.random.RandomState(61); img = np.zeros((N, N, 3), np.float32) + col(0x0f1424)
street = np.maximum(wrapd(xx, 256) < 22, wrapd(yy, 256) < 22).astype(np.float32); img = mix(img, col(0x1b2133), street)
for bx in range(2):
    for by in range(2):
        x0, y0 = bx * 256 + 28, by * 256 + 28; sx = x0; subs = r.randint(2, 4)
        cuts = np.sort(r.randint(40, 170, subs - 1)) + x0 if subs > 1 else []
        edges = [x0] + list(cuts) + [x0 + 200]
        for a, b in zip(edges[:-1], edges[1:]):
            tone = col(r.choice([0x151b2c, 0x1a2133, 0x20283b, 0x131829])); m = ((xx >= a + 2) & (xx < b - 2) & (yy >= y0) & (yy < y0 + 200)).astype(np.float32)
            img = mix(img, tone * (0.9 + .2 * fbm(70 + bx * 2 + by, 8, 2)[..., None]), m)
            for _ in range(int((b - a) * 200 / 900)):
                wx, wy = r.randint(a + 6, max(a + 7, b - 8)), r.randint(y0 + 4, y0 + 195)
                if r.rand() < .55: img[wy:wy + 3, wx:wx + 4] = col(0xe8b860) * r.uniform(.55, 1)
glowm = np.zeros((N, N), np.float32)
for k in range(0, N, 64):
    for c in (0, 256):
        for off in (-17, 17):
            for (px, py) in ((k + 8, (c + off) % N), ((c + off) % N, k + 8)): glowm[py - 1:py + 2, px - 1:px + 2] = 1
gb = np.array(Image.fromarray((glowm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255
# blur must wrap: tile 3x3 then crop
big = np.tile((glowm * 255).astype(np.uint8), (3, 3)); gb = np.array(Image.fromarray(big).filter(ImageFilter.GaussianBlur(7)))[N:2 * N, N:2 * N].astype(np.float32) / 255
img = img + gb[..., None] * col(0xffc850) * 1.6; img = np.where(glowm[..., None] > 0, col(0xfff0a0), img)
dsh = ((wrapd(yy, 256) < 1.2) & ((xx // 20) % 2 == 0)).astype(np.float32) + ((wrapd(xx, 256) < 1.2) & ((yy // 20) % 2 == 0)).astype(np.float32)
img = mix(img, col(0x8a7a3a), np.clip(dsh, 0, 1) * street * .5)
save_tile("ground_city_night", img)

# ---------------------------------------------------------------- icon
pl = names_done["player"].rotate(-38, Image.BICUBIC, expand=True); pl.thumbnail((200, 200), Image.LANCZOS)
bg = Image.new("RGB", (256, 256)); a = np.zeros((256, 256, 3), np.float32); d = np.sqrt((xx[:256, :256] - 128) ** 2 + (yy[:256, :256] - 128) ** 2) / 181
a[:] = col(0x2a3644)[None, None, :] * (1 - d[..., None] * .6) + col(0x121820)[None, None, :] * d[..., None] * .6
bg = Image.fromarray(a.astype(np.uint8)).convert("RGBA"); sh = Image.new("RGBA", bg.size, (0, 0, 0, 0))
sh.paste((0, 0, 0, 140), (128 - pl.width // 2 + 8, 128 - pl.height // 2 + 12), pl.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(5))
bg = Image.alpha_composite(bg, sh); bg.alpha_composite(pl, (128 - pl.width // 2, 128 - pl.height // 2)); bg.convert("RGB").save(G + "/icon.png")

# ---------------------------------------------------------------- meta + contact sheet
json.dump(meta_out, open(T + "/sprite_meta.json", "w"), indent=1)
CELL = 250; items = sorted(names_done); gnd = sorted(f for f in os.listdir(GND) if f.endswith(".png"))
cols_n = 7; rows_n = (len(items) + len(gnd) + cols_n - 1) // cols_n
sheet = Image.new("RGB", (cols_n * CELL, rows_n * (CELL + 16)), (118, 118, 118)); dr = ImageDraw.Draw(sheet); i = 0
for n in items + gnd:
    im = names_done[n] if n in names_done else Image.open(GND + n).convert("RGBA")
    label = (n if n in names_done else n[:-4]) + " %dx%d" % im.size
    t = im.copy(); t.thumbnail((CELL - 8, CELL - 8), Image.LANCZOS); x, y = (i % cols_n) * CELL, (i // cols_n) * (CELL + 16)
    sheet.paste(t, (x + 4, y + 16), t); dr.text((x + 3, y + 2), label, fill=(255, 255, 0)); i += 1
sheet.save(T + "/contact_sheet.png")
# seamless check: 2x2 of every ground tile
chk = Image.new("RGB", (4 * 256 * 2 // 1, 2 * 2 * 256 // 1 * 2 // 2))
tiles = [f for f in gnd]; chk = Image.new("RGB", (4 * 512, 2 * 512))
for k, f in enumerate(tiles):
    t = Image.open(GND + f).convert("RGB").resize((256, 256)); ox, oy = (k % 4) * 512, (k // 4) * 512
    for a_ in range(2):
        for b_ in range(2): chk.paste(t, (ox + a_ * 256, oy + b_ * 256))
chk.save(T + "/ground_tiling_check.png"); print("POST DONE", len(items), "sprites", len(gnd), "tiles")
