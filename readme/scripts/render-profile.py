#!/usr/bin/env python3
"""Render the offline particle hero. No network calls or credentials required."""
from pathlib import Path
import argparse
import gzip
import json
import math
import random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
BG = (7, 16, 21)
MINT = (169, 246, 217)
FG = (231, 244, 241)
MUTED = (118, 151, 154)
W, H, SCALE = 1400, 700, 1.6
SIZE = (1120, 560)
MOBILE = False
LIGHT = False
LINE = (44, 68, 72)
TRACK = (42, 61, 66)
LABELS = {'g1': 'HUMANOID ROBOT', 'piper': 'ROBOTIC ARM', 'sharpa': 'DEXTEROUS HAND', 'go2': 'QUADRUPED ROBOT'}


def font(size, mono=False, medium=False):
    candidates = ([Path('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')] if mono else [
        Path('/usr/share/fonts/opentype/inter') / ('InterDisplay-Medium.otf' if medium else 'InterDisplay-Regular.otf'),
        Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
    ])
    for path in candidates:
        if path.is_file():
            return ImageFont.truetype(str(path), round(size * SCALE))
    raise RuntimeError('Install fonts-inter and fonts-dejavu-core before rendering.')


def text(draw, x, y, value, size, color=None, mono=False, medium=False):
    draw.text((round(x * SCALE), round(y * SCALE)), value,
              font=font(size, mono, medium), fill=FG if color is None else color)


def gradient_text(im, x, y, value, size):
    mask = Image.new('L', im.size)
    ImageDraw.Draw(mask).text((round(x*SCALE), round(y*SCALE)), value,
                             font=font(size, medium=True), fill=255)
    ramp = Image.new('RGB', im.size)
    d = ImageDraw.Draw(ramp)
    left, right = round(x*SCALE), round((x+size*4.4)*SCALE)
    stops = ([(15, 102, 98), (28, 113, 146), (94, 82, 165)] if LIGHT
             else [(223, 255, 239), (137, 229, 217), (156, 174, 246)])
    for col in range(im.width):
        t = min(1, max(0, (col-left)/max(1,right-left))) * 2
        index = min(1, int(t)); frac = t-index
        color = tuple(round(stops[index][c]*(1-frac)+stops[index+1][c]*frac) for c in range(3))
        d.line((col, 0, col, im.height), fill=color)
    im.paste(ramp, (0, 0), mask)


def background():
    im = Image.new('RGB', (round(W*SCALE), round(H*SCALE)), BG)
    d = ImageDraw.Draw(im)
    d.ellipse(tuple(round(v*SCALE) for v in (775, 130, 1275, 630)), fill=(219, 234, 233) if LIGHT else (10, 33, 37))
    im = im.filter(ImageFilter.GaussianBlur(90*SCALE))
    d = ImageDraw.Draw(im)
    if MOBILE:
        text(d, 44, 42, 'PHYSICAL AI / PERSONAL FIELD NOTES', 14, MINT, mono=True)
        gradient_text(im, 35, 84, 'J1angJJ', 112)
        d = ImageDraw.Draw(im)
        text(d, 44, 241, 'Intelligence, in contact.', 35, medium=True)
        text(d, 44, 304, 'Learning to interact with the physical world.', 21, MUTED)
        d.line(tuple(round(v*SCALE) for v in (44, 385, 656, 385)), fill=LINE, width=2)
        for i in range(4):
            d.line(tuple(round(v*SCALE) for v in (130+i*120, 978, 203+i*120, 978)), fill=TRACK, width=3)
        return im
    text(d, 64, 56, 'PHYSICAL AI / PERSONAL FIELD NOTES', 15, MINT, mono=True)
    gradient_text(im, 53, 119, 'J1angJJ', 133)
    d = ImageDraw.Draw(im)
    text(d, 65, 322, 'Intelligence, in contact.', 44, medium=True)
    text(d, 65, 419, 'Learning to interact with', 26, MUTED)
    text(d, 65, 456, 'the physical world.', 26, MUTED)
    d.line(tuple(round(v*SCALE) for v in (65, 564, 627, 564)), fill=LINE, width=2)
    text(d, 65, 590, 'PERCEIVE  /  UNDERSTAND  /  INTERACT', 14, MINT, mono=True)
    for i in range(4):
        d.line(tuple(round(v*SCALE) for v in (810+i*100, 645, 872+i*100, 645)), fill=TRACK, width=3)
    return im


@lru_cache(maxsize=4)
def particle_motion(stage, count):
    """Stable individual timing and curved paths, identical in both layouts."""
    rng = random.Random(20261201 + stage)
    return tuple((rng.uniform(0, .22), rng.uniform(.62, .78),
                  rng.uniform(-58, 58), rng.uniform(-48, 48),
                  rng.uniform(-16, 16), rng.uniform(-16, 16))
                 for _ in range(count))


def render(base, source, target, phase, stage, label, scan=None, motion_stage=None):
    im = base.copy()
    d = ImageDraw.Draw(im)
    # Individual delays and wandering curves break up coherent moving bands.
    # The sine envelope returns every particle exactly to its endpoint.
    motion = particle_motion(stage if motion_stage is None else motion_stage, len(source))
    for a, b, (delay, duration, drift_x, drift_y, curl_x, curl_y) in zip(source, target, motion):
        local = min(1, max(0, (phase-delay)/duration))
        t = local * local * (3 - 2 * local)
        arc = math.sin(math.pi*t)
        wave = math.sin(2*math.pi*t) * arc
        base_x = a[0] + (b[0]-a[0])*t
        base_y = a[1] + (b[1]-a[1])*t
        room_x = min(1, max(0, base_x-12)/75, max(0, 618-base_x)/75)
        room_y = min(1, max(0, base_y-16)/65, max(0, 650-base_y)/65)
        x = base_x + (drift_x*arc + curl_x*wave)*room_x
        y = base_y + (drift_y*arc + curl_y*wave)*room_y
        radius = a[2] + (b[2]-a[2])*t
        color = [a[i]+(b[i]-a[i])*t for i in (3, 4, 5)]
        if scan is not None:
            highlight = max(0, 1-abs(y-scan)/48)*.4
            color = [v+(255-v)*highlight for v in color]
        if LIGHT:
            # Preserve photographic shading with dark teal marks on pale paper.
            intensity = min(1, max(0, color[1] / 246))
            ink = (20, 83, 94) if color[2] <= color[1]*1.15 else (59, 70, 135)
            strength = .24 + .72*intensity
            color = [BG[c]*(1-strength)+ink[c]*strength for c in range(3)]
        if MOBILE:
            x, y, radius = (100+x*.79)*SCALE, (402+y*.79)*SCALE, radius*.79*SCALE
        else:
            x, y, radius = (780+x*.88)*SCALE, (30+y*.88)*SCALE, radius*.88*SCALE
        d.ellipse((x-radius, y-radius, x+radius, y+radius), fill=tuple(round(v) for v in color))
    if MOBILE:
        d.line(tuple(round(v*SCALE) for v in (130+stage*120, 978, 203+stage*120, 978)), fill=MINT, width=4)
        text(d, 130, 944, label, 16, MUTED, mono=True)
    else:
        d.line(tuple(round(v*SCALE) for v in (810+stage*100, 645, 872+stage*100, 645)), fill=MINT, width=4)
        text(d, 815, 606, label, 15, MUTED, mono=True)
    return im.resize(SIZE, Image.Resampling.LANCZOS)


def main():
    global MOBILE, LIGHT, W, H, SIZE, BG, MINT, FG, MUTED, LINE, TRACK
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--theme', choices=['dark', 'light'], default='dark', help='Render a coordinated light or dark palette.')
    parser.add_argument('--mobile', action='store_true', help='Render a vertical layout for narrow screens.')
    parser.add_argument('--output', type=Path, default=ROOT/'readme/resources/physical-ai-hero.gif')
    parser.add_argument('--stills', type=Path, help='Optional directory for four stationary previews and four transition previews.')
    args = parser.parse_args()
    if args.mobile:
        MOBILE, W, H, SIZE = True, 700, 1010, (560, 808)
        if args.output == ROOT/'readme/resources/physical-ai-hero.gif':
            args.output = ROOT/'readme/resources/physical-ai-hero-mobile.gif'
    if args.theme == 'light':
        LIGHT = True
        BG, MINT, FG, MUTED = (245, 248, 247), (19, 107, 103), (26, 48, 54), (79, 105, 110)
        LINE, TRACK = (185, 206, 205), (204, 219, 218)
        if args.output in (ROOT/'readme/resources/physical-ai-hero.gif', ROOT/'readme/resources/physical-ai-hero-mobile.gif'):
            suffix = '-mobile-light.gif' if MOBILE else '-light.gif'
            args.output = ROOT/('readme/resources/physical-ai-hero'+suffix)
    with gzip.open(ROOT/'readme/art/particle-shapes.json.gz', 'rt') as f:
        data = json.load(f)
    names, shapes = data['order'], data['shapes']
    base = background()
    palette_sheet = Image.new('RGB', (SIZE[0], SIZE[1]*4))
    for index, name in enumerate(names):
        still = render(base, shapes[name], shapes[name], 0, index, LABELS[name], 330)
        palette_sheet.paste(still, (0, SIZE[1]*index))
        if args.stills:
            args.stills.mkdir(parents=True, exist_ok=True)
            still.save(args.stills/f'hero-{name}.png')
    palette = palette_sheet.quantize(colors=256)
    frames, durations = [], []
    for index, name in enumerate(names):
        source = shapes[name]
        next_name = names[(index+1) % len(names)]
        next_shape = shapes[next_name]
        target = [next_shape[i] for i in data['matches'][name]]
        # Hold each complete body for 2.4 s, with a restrained scanning highlight.
        for step in range(10):
            image = render(base, source, source, 0, index, LABELS[name], 40+step/9*610)
            frames.append(image.quantize(palette=palette, dither=Image.Dither.NONE))
            durations.append(240)
        # All particles move to their destination over 1.92 s; this is not a dissolve.
        for step in range(1, 33):
            label = LABELS[name if step < 16 else next_name]
            image = render(base, source, target, step/32, index if step < 16 else (index+1) % 4, label, motion_stage=index)
            if args.stills and step == 16:
                image.save(args.stills/f'transition-{name}-{next_name}.png')
            frames.append(image.quantize(palette=palette, dither=Image.Dither.NONE))
            durations.append(60)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(args.output, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, optimize=True, disposal=1)
    print(f'{args.output}: {len(frames)} frames, {sum(durations)/1000:.2f}s, '
          f'{len(shapes[names[0]])} matched particles, {args.output.stat().st_size/1024/1024:.2f} MiB')


if __name__ == '__main__':
    main()
