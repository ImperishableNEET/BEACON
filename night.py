"""Build a rotating beacon and gentle swells for the Night Watch panorama."""
from math import cos, sin, tau, sqrt
from pathlib import Path
from random import Random
from struct import pack

from PIL import Image, ImageDraw

WIDTH = 256
HEIGHT = 32
LANTERN_X = 46
LANTERN_Y = 10
MOON_X = 197
HORIZON = 24

# Keep the interface palettes and dedicate four palettes to the panorama.
colors = [
    '070f23 1d3659 4aaab5 e4f2fc', '070f23 183a50 49d2bb 76ffda',
    '070f23 205080 45c6aa ffc478', '070f23 205080 45c6aa 9cdfff',
    '070f23 223553 435479 c3cfe7', '070f23 102841 284e68 ffe3af',
    '070f23 102841 284e68 6497a5', '070f23 35364b b38064 ffd28a',
]

attrs = bytearray(Path('attr.bin').read_bytes())
for y in range(0, HEIGHT, 8):
    for x in range(0, WIDTH, 8):
        if y == 16 and x >= 224:
            palette = 6 if x == 240 else 5
        elif x == 136 and y >= 16:
            # Share the moonlight palette for the cabin and its two glints.
            palette = 5
        elif y == HORIZON:
            palette = 5 if 184 <= x < 216 else 6
        elif 32 <= x < 56 or (y == 8 and 24 <= x < 64):
            palette = 7
        else:
            palette = 5 if 184 <= x < 216 else 4
        attrs[64 + y // 8 * 32 + x // 8] = 1 + 4 * palette + (32 if 32 <= x < 56 else 0)
Path('sea.attr').write_bytes(attrs)
Path('sea.pal').write_bytes(b''.join(
    pack('<H', sum((int(color[i:i+2], 16) >> 3) << (5 * (i // 2))
                   for i in range(0, 6, 2)))
    for row in colors for color in row.split()
))

# Fixed points and ripple phases keep the coast still between DMA frames.
rng = Random(44)
stars = [(rng.randrange(WIDTH), rng.randrange(2, 19)) for _ in range(39)]
ripples = [(rng.randrange(WIDTH), rng.randrange(2, 7), rng.random() * tau)
           for _ in range(44)]

# Group tiles by cadence so one DMA per layer covers disjoint screen areas.
beam_tiles = [y * 32 + x for y in range(2) for x in range(12)]
sea_tiles = [y * 32 + x for y in (1, 2, 3) for x in range(16, 20)]
sea_tiles += [y * 32 + x for y in (2, 3) for x in range(22, 28)]
sea_tiles += [96 + x for x in range(8, 16)]
cloud_tiles = list(range(54, 62))
meteor_tiles = list(range(12, 20))
village_tiles = list(range(92, 96)) + list(range(124, 128))
fixed_tiles = cloud_tiles + meteor_tiles + village_tiles + sorted(
    set(range(128)) - set(beam_tiles + sea_tiles + cloud_tiles + meteor_tiles + village_tiles))
order = beam_tiles + sea_tiles + fixed_tiles
assert len(set(order)) == len(order) == 128
Path('coast.inc').write_bytes(('static const u8 coastTiles[128] = {\n' +
    ''.join(' '+', '.join(str(order.index(i)) for i in range(j, j+16))+',\n'
            for j in range(0,128,16)) + '};\n').encode())

beam = bytearray()
water = bytearray()
for frame in range(64):
    angle = frame * tau / 64
    t = (frame // 4) * tau / 16
    im = Image.new('P', (WIDTH, HEIGHT))
    d = ImageDraw.Draw(im)

    for i, (x, y) in enumerate(stars):
        intensity = 2 if i % 7 == 0 else 1
        if x < 96 and y < 16 and i % 3:
            intensity = 1 + int(cos(angle * (1 + i % 2) + i * 2.4) > .91)
        d.point((x, y), intensity)

    # Project a horizontal cone from slightly above the lantern. Depth moves
    # the tip along an ellipse and changes the apparent aperture and brightness.
    side, depth = cos(angle), sin(angle)
    pixels = im.load()
    foreground = set()
    for step in range(175, 0, -1):
        distance = step / 4
        scale = 1 / (1 - .004 * distance * depth)
        x = LANTERN_X + side * distance * scale
        y = LANTERN_Y + depth * distance * .077 * scale
        radius = (.55 + distance * .058) * scale
        for px in range(max(0, round(x-radius)), min(96, round(x+radius)+1)):
            for py in range(max(0, round(y-radius)), min(16, round(y+radius)+1)):
                edge = sqrt((px-x)**2 + (py-y)**2) / radius
                if edge > 1:
                    continue
                light = (1-edge*.65) * (1-distance/54) * (1+.24*depth)
                # Keep the cone continuous at native resolution. The warm
                # gallery palette extends into the haze. Fade the
                # outer pixels toward the cool haze before that boundary.
                threshold = .18 + .035 * cos(px * .62 + py * .25)
                if light > threshold:
                    if depth > 0 and light > .42 and 32 <= px < 56:
                        foreground.add((px,py))
                    # Taper the amber center before the palette boundary.
                    core = light > .53 and edge < .56 - distance * .025 and distance < 12 and 8 <= py < 16
                    # A slim cool center carries the light into the haze.
                    if px < 24 or px >= 64:
                        core = light > .40 and edge < .21 and 20 < distance < 32
                    pixels[px,py] = max(pixels[px,py], 2 if core else 1)

    # A low-contrast blue rim sits behind the brighter lunar limb.
    d.ellipse((MOON_X - 7, 0, MOON_X + 8, 15), fill=1)
    d.ellipse((MOON_X - 5, 2, MOON_X + 6, 13), fill=2)
    d.ellipse((MOON_X - 4, 3, MOON_X + 5, 12), fill=3)
    d.line((MOON_X - 4, 9, MOON_X - 1, 9), fill=2)
    d.line((MOON_X + 2, 5, MOON_X + 4, 5), fill=2)
    d.line((MOON_X - 17, 14, MOON_X - 4, 14), fill=1)
    d.line((MOON_X + 3, 15, MOON_X + 18, 15), fill=1)

    d.polygon([(76, 24), (102, 22), (128, 23), (148, 19), (170, 21),
               (208, 23), (224, 19), (237, 18), (255, 21), (255, 24)], fill=1)
    d.polygon([(208, 24), (226, 22), (239, 20), (255, 22), (255, 24)], fill=0)
    # The mast tip alone uses the pulsing color in palette six.
    d.line((242, 17, 242, 20), fill=1)
    d.point((242, 16), 3)

    d.rectangle((0, HORIZON, WIDTH - 1, HEIGHT - 1), fill=1)
    # A common sideways camera drift scales with proximity to the viewer.
    # Keep the skyline and lantern fixed, with two pixels at the near rocks.
    drift = sin(t)
    for i, (x, length, phase) in enumerate(ripples):
        y = HORIZON + i % 8
        travel = (y - HORIZON) / 7
        x = (x + round(travel * drift + .65 * sin(t + phase))) % WIDTH
        d.line((x, y, x + length, y), fill=0 if i % 3 == 0 else 2)
    # Anchor the far glint beneath the moon. Nearer wavelets share the
    # foreground drift and catch the light twice per boat cycle.
    for i in range(8):
        y = HORIZON + i
        proximity = i / 7
        shimmer = 2 * t - i * 1.23
        x = MOON_X + round(proximity * (1.6 * drift + 1.3 * sin(shimmer)))
        width = 1 + round(proximity * 1.5 + .55 * cos(shimmer))
        d.line((x - width, y, x + width, y), fill=2)
        if i in (0, 2, 4, 5, 7):
            glint = x + round(proximity * sin(shimmer + .8))
            d.line((glint - 1, y, glint + int(cos(shimmer) > 0), y), fill=3)
        if i >= 3:
            d.point((x + (width + 2) * (-1 if i % 2 else 1), y), fill=2)

    # Slanted rock strata and a broken line of surf give the point depth.
    d.polygon([(0, 20), (14, 19), (24, 22), (35, 20), (51, 20),
               (61, 23), (69, 24), (79, 27), (64, 28), (36, 30), (0, 29)],
              fill=0)
    d.line([(0, 23), (13, 22), (25, 25), (37, 24), (48, 24), (58, 25),
            (68, 25), (76, 27)], fill=1)
    d.line([(1, 26), (15, 25), (25, 27), (38, 26), (53, 27), (66, 26)], fill=1)
    d.line((9, 30, 25, 30), fill=2)
    d.line((57, 29, 68, 29), fill=2)
    d.line((73, 28, 80 + round(sin(t)), 28), fill=2)
    for x, y in ((9, 15), (15, 13), (20, 17), (58, 17), (64, 20)):
        d.line((x, y, x, y + 8), fill=0)
        d.polygon([(x, y + 1), (x - 2, y + 6), (x + 2, y + 6)], fill=0)

    d.rectangle((30, 19, 39, 23), fill=1)
    d.polygon([(28, 19), (34, 16), (41, 19)], fill=2)
    d.point((34, 21), 3)
    d.polygon([(40, 23), (42, 12), (49, 12), (51, 23)], fill=2)
    d.line((43, 13, 41, 22), fill=3)
    d.line((48, 13, 50, 22), fill=1)
    d.line((42, 17, 49, 17), fill=1)
    d.rectangle((45, 21, 46, 23), fill=0)
    d.rectangle((40, 8, 51, 11), fill=0)
    # The opaque back of the revolving lantern hides the opening.
    # Project its width onto the eight-pixel gallery, clipping at each rim.
    d.rectangle((42, 9, 49, 11), fill=1)
    if depth > 1e-6:
        center = 45.5 + 3.5 * side
        width = max(1, round(4 * depth))
        left = min(50 - width, max(42, round(center - (width - 1) / 2)))
        right = left + width - 1
        d.rectangle((max(42, left-1), 9, min(49, right+1), 11), fill=2)
        d.rectangle((left, 9, right, 11), fill=3)
    d.line((39, 12, 52, 12), fill=2)
    d.polygon([(39, 8), (46, 4), (52, 8)], fill=2)
    d.line((46, 2, 46, 4), fill=2)

    # Catch a narrow reflection on the rail and under the eave.
    if depth > .20:
        middle = round(45.5 + 3 * side)
        span = round(2 * depth)
        d.line((middle-span, 12, middle+span, 12), fill=3)
        if depth > .65:
            d.point((middle, 8), fill=3)
        if depth > .91:
            d.point((middle-1, 8), fill=3)

    # The near half of the sweep crosses in front of the gallery.
    for px, py in foreground:
        if 9 <= py <= 15 and pixels[px, py] < 2:
            pixels[px, py] += 1

    # Low foreground skerries mask the moving water. Keep their silhouettes
    # inside the animated tile spans, clear of the boat and moon reflection.
    near = round(2 * drift)
    for origin, profile in (
        (86, [(0,31), (5,30), (8,28), (13,29), (16,31), (23,31)]),
        (206, [(0,31), (3,30), (6,29), (10,30), (14,31)]),
    ):
        edge = [(origin + near + dx, y) for dx, y in profile]
        d.polygon(edge, fill=0)
        d.line(edge[1:4], fill=2)

    # The boat pitches in place while its wake curls astern.
    x = 144 + round(sin(t))
    y = 23 + round(.7 * sin(t))
    d.line((x - 14, y + 2, x - 6, y + 2), fill=2)
    d.point((x - 14, y + 2), 2)
    d.polygon([(x - 8, y - 2), (x + 8, y - 2), (x + 4, y + 1),
               (x - 5, y + 1)], fill=0)
    d.line((x - 8, y - 2, x + 8, y - 2), fill=2)
    d.rectangle((x - 4, y - 5, x + 1, y - 3), fill=2)
    window = x - 2
    d.point((window, y - 4), 3)
    d.point((window, 27), 3)
    d.point((min(143, window + round(sin(2*t + .8))), 29), 3 if sin(2*t) > .4 else 2)
    d.line((x + 2, y - 9, x + 2, y - 3), fill=2)
    d.point((x + 2, y - 9), 3)

    out = bytearray()
    for by in range(0, HEIGHT, 8):
        for bx in range(0, WIDTH, 8):
            for y in range(by, by + 8):
                for plane in (0, 1):
                    out.append(sum(((im.getpixel((bx + i, y)) >> plane) & 1) << (7 - i)
                                   for i in range(8)))

    def tiles(indices):
        return b''.join(out[i*16:i*16+16] for i in indices)

    beam.extend(tiles(beam_tiles))
    if frame % 4 == 0:
        water.extend(tiles(sea_tiles))
    if frame == 0:
        fixed = tiles(fixed_tiles)
        sky = im.copy()

assert len(beam) == 24576 and len(water) == 8192 and len(fixed) == 1152
Path('sea.bin').write_bytes(beam + water)
Path('coast.bin').write_bytes(fixed)

# Transparent tile zero plus two full-width strips for Mode 0 BG2/BG3.
clouds = bytearray(16)
for wisps in (
    [(10, 11, 28), (88, 8, 39), (175, 10, 34), (233, 13, 18)],
    [(15, 5, 23), (66, 12, 31), (134, 4, 20), (213, 7, 32)],
):
    layer = Image.new('P', (256,16))
    draw = ImageDraw.Draw(layer)
    for x, y, length in wisps:
        # Uneven lobes with a thin trailing edge and a break in the base.
        crest = .32 + (x % 5) * .07
        for dx in range(length):
            u = dx / length
            height = max(0, 1 - abs(u-crest) * 4) * 2.2
            height += max(0, 1 - abs(u-.74) * 7) * 1.25
            baseline = y + int(u > .78) - int(.08 < u < .23)
            if dx == length-3:
                continue
            draw.line((x+dx, baseline-round(height), x+dx, baseline), fill=1)
    for top in (0,8):
        for left in range(0,256,8):
            for y in range(top,top+8):
                clouds.extend((sum(layer.getpixel((left+i,y)) << (7-i) for i in range(8)),0))
Path('clouds.bin').write_bytes(clouds)
# A short fading trail and a final clean frame to restore the stars.
meteor = bytearray()
for phase in range(12):
    im = sky.copy()
    if phase < 11:
        for tail in range(10):
            x = 99 + 5 * phase - tail
            if x >= 96:
                shade = 3 if tail == 0 and 1 <= phase <= 8 else 2 if tail < 4 and phase < 10 else 1
                im.putpixel((x, 1 + (x - 96) // 10), shade)
    for x in range(96, 160, 8):
        for y in range(8):
            for bit in (0, 1):
                meteor.append(sum(((im.getpixel((x+i, y)) >> bit) & 1) << (7-i) for i in range(8)))
Path('meteor.bin').write_bytes(meteor)

# One house changes at each step. The harbor lamp stays lit all night.
village = bytearray()
for state in range(8):
    im = sky.copy()
    for bit, x in enumerate((229, 233, 237, 249)):
        if bit == 3 or state & (1 << bit):
            im.putpixel((x, 22), 3)
            im.putpixel((x, 25), 2)
            im.putpixel((x + (bit % 2), 27), 2)
        else:
            im.putpixel((x, 25), 1)
            im.putpixel((x + (bit % 2), 27), 1)
    for tile in village_tiles:
        left, top = (tile % 32) * 8, (tile // 32) * 8
        for y in range(top, top + 8):
            for plane in (0, 1):
                village.append(sum(((im.getpixel((left+i, y)) >> plane) & 1) << (7-i)
                                   for i in range(8)))
Path('village.bin').write_bytes(village)

# BG4 shines through the transparent sky on a successful dispatch.
# Tile zero is blank because the map starts with an empty screen row.
rescue = bytearray(2048)
for column in range(6, 19):
    tile = 128 + column - 6
    offset = 2 * (3 * 32 + column)
    rescue[offset:offset+2] = tile.to_bytes(2, 'little')
    for row in range(8):
        shades = []
        for x in range(column * 8, column * 8 + 8):
            distance = x - LANTERN_X
            edge = abs(row - 2 - .047 * distance)
            radius = .4 + .031 * distance
            shades.append(0 if x < 51 or x > 147 or edge > radius else
                          2 if edge < radius * .4 else 1)
        for plane in (0, 1):
            rescue.append(sum(((shade >> plane) & 1) << (7-i) for i, shade in enumerate(shades)))
Path('rescue.bin').write_bytes(rescue)
