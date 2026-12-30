"""
The animated drawings: one per industry (assets/scenes/*.svg) and the strip on top of the footer (footer_scene()).

An industry drawing is a file of its own, so image search can index it, browsers cache it, and its ids never clash with a page. It moves
only through CSS inside the file. Opened as name.svg#still it stands still: pages load that first, and main.js swaps in the moving
version when the drawing is on screen and the visitor has not asked for less motion.

SCENES[key] = (file name, what the drawing shows, drawing function, four pins as (x, y)). The texts beside the pins are in
industry_extra.py. Canvas 960 x 600, ground line at 432. Buildings are drawn front on, with the roof tilted towards the viewer so that
the modules on it can be seen. Drawings are labelled as drawings on the page: never pass one off as a photo of our work.
"""
import os
import re

W, H, GROUND = 960, 600, 432
WALL, ROOF, STEEL, GREEN, GOLD, DARK = "#f8fbf9", "#c4d4cc", "#9fb3ab", "#0f7a57", "#fbbf24", "#33483f"
GLASS = "#bfe3ee"

STYLE = """
.sp,.f1,.sw,.pf,.bb{transform-box:fill-box;transform-origin:center}
.sp{animation:sp 60s linear infinite}.f1{animation:sp 3s linear infinite}
.sw{transform-origin:50% 100%;animation:sw 4s ease-in-out infinite alternate}
.cl{animation:cl 38s ease-in-out infinite alternate}
.sh{animation:sh 7s ease-in-out infinite}
.fl{stroke-dasharray:.1 11;animation:fl .9s linear infinite}
.pf{animation:pf 5s ease-out infinite}
.dr{animation:dr 20s linear infinite}
.dl{animation:dr 26s linear infinite reverse}
.bl{animation:bl 2.2s ease-in-out infinite}
.bb{animation:bb 3.4s ease-in-out infinite alternate}
.up{animation:up 2.6s cubic-bezier(.5,0,.9,.5) infinite}
.mv{animation:mv 4s linear infinite}
.wt{animation:wt 5s ease-in-out infinite alternate}
@keyframes sp{to{transform:rotate(360deg)}}
@keyframes sw{from{transform:rotate(-1.6deg)}to{transform:rotate(1.6deg)}}
@keyframes cl{to{transform:translateX(56px)}}
@keyframes sh{0%{transform:translateX(-420px)}38%,100%{transform:translateX(1300px)}}
@keyframes fl{to{stroke-dashoffset:-22}}
@keyframes pf{0%{opacity:0;transform:translateY(12px) scale(.6)}30%{opacity:.85}100%{opacity:0;transform:translateY(-34px) scale(1.5)}}
@keyframes dr{0%{transform:none}49.9%{transform:translateX(1050px)}50%{transform:translateX(-1050px)}100%{transform:none}}
@keyframes bl{50%{opacity:.25}}
@keyframes bb{to{transform:translateY(-7px)}}
@keyframes up{0%,100%{transform:none}70%{transform:translateY(-30px)}}
@keyframes mv{to{transform:translateX(64px)}}
@keyframes wt{to{transform:translateX(18px)}}
#still:target *{animation:none!important}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
""".strip().replace("\n", "")


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def path(points):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in points) + "z"


def shade(c, k):
    """A darker (k < 1) or lighter (k > 1) version of #rrggbb."""
    return "#" + "".join(f"{min(255, max(0, round(int(c[i:i + 2], 16) * k))):02x}" for i in (1, 3, 5))


def rect(x, y, w, h, c, r=0, more=""):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{c}"' + (f' rx="{r}"' if r else "") + (" " + more if more else "") + "/>"


def poly(points, c, more=""):
    return f'<path d="{path(points)}" fill="{c}"{" " + more if more else ""}/>'


def circ(x, y, r, c, more=""):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{c}"{" " + more if more else ""}/>'


def oval(x, y, a, b, c, more=""):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(a)}" ry="{f(b)}" fill="{c}"{" " + more if more else ""}/>'


def line(d, c, w=3, more=""):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"{" " + more if more else ""}/>'


def put(x, y, s, *parts, cls="", flip=False):
    """Parts drawn around 0,0, placed at x,y with scale s; cls animates them without disturbing the placing."""
    inner = "".join(parts)
    if cls:
        inner = f'<g class="{cls}">{inner}</g>'
    return f'<g transform="translate({f(x)} {f(y)}) scale({"-" if flip else ""}{f(s)} {f(s)})">{inner}</g>'


def text(x, y, t, c="#fff", size=16, more=""):
    return f'<text x="{f(x)}" y="{f(y)}" fill="{c}" font-family="Arial,Helvetica,sans-serif" font-weight="700" font-size="{size}" text-anchor="middle"{" " + more if more else ""}>{t}</text>'


class Scene:
    def __init__(self):
        self.out, self.faces = [], []

    def add(self, *parts):
        self.out += parts
        return self

    # ------------------------------------------------------------ setting ----
    def sky(self, far="hills", ground="grass", sun=(826, 92)):
        self.add(rect(0, 0, W, H, "url(#sky)"))
        x, y = sun
        rays = "".join(f'<path d="M0-{54}V-{66}" transform="rotate({a})"/>' for a in range(0, 360, 30))
        self.add(circ(x, y, 74, GOLD, 'opacity=".16"'), put(x, y, 1, f'<g class="sp" stroke="#f59e0b" stroke-width="5" stroke-linecap="round">{circ(0, 0, 66, "none", "stroke=\"none\"")}{rays}</g>'),
                 circ(x, y, 38, "url(#sun)"))
        self.add(self.cloud(150, 92, 1), self.cloud(520, 62, .72))
        {"hills": self._hills, "city": self._city, "mount": self._mount, "tea": self._tea_hills, "plain": self._plain, "sea": self._sea}[far]()
        base, top = {"grass": ("#a5d9b9", "#8bcaa4"), "yard": ("#dbe5df", "#c7d5cd"), "soil": ("#e2cfa8", "#d3bb8c"), "road": ("#cfdad4", "#bccac2")}[ground]
        self.add(rect(0, GROUND - 6, W, H - GROUND + 6, base), rect(0, GROUND - 6, W, 5, top))
        return self

    def cloud(self, x, y, s):
        return put(x, y, s, '<path d="M-46 16a18 18 0 0 1 2-35 30 30 0 0 1 56-9 24 24 0 0 1 34 14 16 16 0 0 1 2 30z" fill="#fff" opacity=".92"/>', cls="cl")

    def _hills(self):
        self.add(f'<path d="M0 352c120-58 246-62 380-22s300 34 580-34v140H0z" fill="#cfeadd"/>', f'<path d="M0 392c160-40 330-30 480-8s320 12 480-22v76H0z" fill="#b4ddc7"/>')

    def _plain(self):
        self.add('<path d="M0 388c200-14 420-20 960-8v56H0z" fill="#cfe9d3"/>')
        for i in range(14):
            self.add(oval(36 + i * 70, 392 + (i % 3) * 3, 30, 15, "#b2d8bb"))

    def _city(self):
        hs = [70, 110, 84, 140, 96, 60, 124, 88, 150, 104, 76, 132, 92, 116, 66, 98]
        for i, h in enumerate(hs):
            self.add(rect(i * 61 - 4, GROUND - h - 20, 54, h + 20, "#d3e7e2" if i % 2 else "#c6ded7"))
        self.add(rect(0, 408, W, 26, "#bcdccc"))

    def _mount(self):
        self.add(poly([(-20, 432), (150, 210), (300, 380), (420, 250), (600, 420), (760, 230), (980, 432)], "#c5dcdc"), poly([(150, 210), (118, 252), (146, 246), (166, 262), (184, 249)], "#fff"),
                 poly([(420, 250), (392, 281), (418, 276), (438, 288), (450, 278)], "#fff"), poly([(760, 230), (728, 268), (756, 262), (778, 276), (799, 264)], "#fff"),
                 '<path d="M0 400c200-40 420-30 620-12s240 4 340-16v64H0z" fill="#b4ddc7"/>')

    def _sea(self):
        self.add(rect(0, 372, W, 64, "#a9d8e6"), line("M40 392h70M210 404h90M420 390h60M640 402h100M820 390h80", "#d6eef5", 4, 'class="wt"'))

    def _tea_hills(self):
        self.add('<path d="M0 330c130-70 280-70 420-24s320 24 540-46v176H0z" fill="#bfe5cd"/>', '<path d="M0 386c170-54 330-40 500-12s300 6 460-34v96H0z" fill="#93cfab"/>')
        for k in range(4):
            y = 398 + k * 9
            self.add(line(f"M0 {y}c170-{50 - k * 9} 330-{36 - k * 6} 500-{12 - k * 3}s300 6 460-{32 - k * 5}", "#6db98c", 4, 'opacity=".55" stroke-dasharray="12 7"'))
        for x, y, s in ((60, 372, .5), (190, 356, .55), (330, 352, .5), (560, 372, .5), (706, 372, .55), (850, 356, .5), (930, 344, .5)):
            self.add(self.tree(x, y, s))

    def road(self, y=528, h=52):
        return self.add(rect(0, y, W, h, "#61736c"), rect(0, y - 5, W, 5, "#eef3f0"), rect(0, y + h, W, 5, "#eef3f0"),
                        line(f"M10 {y + h / 2}H{W}", "#e8efeb", 4, 'stroke-dasharray="34 26"'))

    # ------------------------------------------------------------ nature ----
    def tree(self, x, y, s=1, c="#3f9f6f"):
        return put(x, y, s, oval(0, 1, 30, 5, "#1f4a3a", 'opacity=".12"'), rect(-5, -46, 10, 46, "#8a6242", 3),
                   f'<g class="sw">{circ(-20, -62, 24, c)}{circ(20, -64, 25, shade(c, .92))}{circ(0, -86, 28, shade(c, 1.1))}{circ(-9, -92, 11, shade(c, 1.28), "opacity=\".7\"")}</g>')

    def palm(self, x, y, s=1):
        leaves = "".join(f'<path d="M0-104c{dx * .4:.0f}-{up} {dx * .8:.0f}-{up - 4} {dx} {dn}c-{dx * .3:.0f}-{8 if dx > 0 else -8} -{dx * .7:.0f}-{12} -{dx} -{dn}z" fill="{c}"/>'.replace("--", "")
                         for dx, up, dn, c in ((54, 26, 10, "#3f9f6f"), (-54, 26, 10, "#358c60"), (40, 34, -14, "#52b383"), (-40, 34, -14, "#48a677")))
        return put(x, y, s, '<path d="M-5 0c3-40 2-70 1-104h8c0 36 1 66 6 104z" fill="#a47a52"/>', f'<g class="sw">{leaves}{circ(0, -103, 7, "#8a6242")}</g>')

    def tea_rows(self, y=486, rows=4, x0=0, x1=W):
        """Tea bushes in rows, larger towards the viewer."""
        for r in range(rows):
            s = .8 + r * .28
            step, yy = 40 * s, y + r * 30 + r * r * 3
            self.add(rect(x0, yy + 2, x1 - x0, 12 * s, "#4a8f66", 0, 'opacity=".55"'))
            xs = [x0 + (i - (r % 2) * .5) * step for i in range(int((x1 - x0) / step) + 2)]
            self.add('<path d="' + "".join(f"M{f(x - step * .55)} {f(yy + 8 * s)}c0-{f(24 * s)} {f(step * 1.1)}-{f(24 * s)} {f(step * 1.1)} 0z" for x in xs) + f'" fill="{shade("#4fae78", 1.06 - r * .07)}"/>',
                     '<path d="' + "".join(f"M{f(x - step * .28)} {f(yy - 6 * s)}q{f(step * .22)}-{f(7 * s)} {f(step * .5)}-{f(1 * s)}" for x in xs) + f'" fill="none" stroke="#9adbb0" stroke-width="{f(2.4 * s)}" stroke-linecap="round" opacity=".8"/>')
        return self

    def crops(self, y, rows=3, c="#7cc36e", x0=0, x1=W):
        for r in range(rows):
            yy, s = y + r * 22, 1 + r * .25
            self.add('<path d="' + "".join(f"M{f(x)} {f(yy)}q-{f(3 * s)}-{f(10 * s)}-{f(8 * s)}-{f(15 * s)}M{f(x)} {f(yy)}q{f(1 * s)}-{f(12 * s)} 0-{f(20 * s)}M{f(x)} {f(yy)}q{f(4 * s)}-{f(9 * s)} {f(8 * s)}-{f(14 * s)}"
                                           for x in [x0 + 12 + i * 26 * s for i in range(int((x1 - x0) / (26 * s)))]) + f'" fill="none" stroke="{shade(c, 1 - r * .08)}" stroke-width="{f(3.4 * s)}" stroke-linecap="round"/>')
        return self

    # ------------------------------------------------------------ solar ----
    def panel(self, bl, br, tr, tl, cols, rows, frame=2):
        """Modules on any four-cornered plane: corners bottom left, bottom right, top right, top left."""
        mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        d = path([bl, br, tr, tl])
        self.faces.append(d)
        seg = [(mix(bl, br, i / cols), mix(tl, tr, i / cols)) for i in range(1, cols)] + [(mix(bl, tl, j / rows), mix(br, tr, j / rows)) for j in range(1, rows)]
        return (f'<path d="{d}" fill="url(#pv)" stroke="#e6f2f7" stroke-width="{frame}" stroke-linejoin="round"/>'
                + '<path d="' + "".join(f"M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}" for a, b in seg) + '" stroke="#8fc3de" stroke-width="1.1" fill="none" opacity=".75"/>')

    def table(self, x, y, w=170, h=52, lean=34, cols=7, rows=2, leg=26):
        """One ground-mounted table; y is the ground under its front edge."""
        fy = y - leg * .45
        posts = "".join(f"M{f(x + w * t)} {f(fy)}V{f(y)}M{f(x + w * t + lean * .72)} {f(fy - h * .72)}V{f(y - 6)}" for t in (.1, .5, .9))
        return (oval(x + w / 2 + 14, y + 1, w * .56, 6, "#1f4a3a", 'opacity=".13"') + line(posts, "#8b9f96", 4)
                + self.panel((x, fy), (x + w, fy), (x + w + lean, fy - h), (x + lean, fy - h), cols, rows))

    def field(self, x, y, n=2, rows=3, w=170, h=48, gap=16, up=58, shrink=.86, cols=7):
        """Rows of tables, the furthest first."""
        for r in range(rows - 1, -1, -1):
            s = shrink ** r
            yy = y - sum(up * shrink ** k for k in range(r))
            xx = x + (n * (w + gap)) * (1 - s) * .5 + r * 12
            for i in range(n):
                self.add(self.table(xx + i * (w + gap) * s, yy, w * s, h * s, 32 * s, cols, 2, 26 * s))
        return self

    def on(self, pt, a0, a1, b0, b1, cols, rows):
        """Modules laid flat on a sloping sheet roof; pt maps (along, up the slope) to the drawing."""
        return self.add(self.panel(pt(a0, b0), pt(a1, b0), pt(a1, b1), pt(a0, b1), cols, rows))

    def tilted(self, pt, n=5, rows=2, w=54, h=24, lean=12, a0=.05, a1=.95, b0=.12, b1=.62, leg=9, cols=3):
        """Small tilted tables on a flat concrete roof."""
        for r in range(rows - 1, -1, -1):
            b = b0 + (b1 - b0) * (r / max(1, rows - 1))
            for i in range(n):
                x, y = pt(a0 + (a1 - a0) * i / n, b)
                self.add(line(f"M{f(x + 5)} {f(y - 3)}v{leg - 3}M{f(x + w - 5)} {f(y - 3)}v{leg - 3}M{f(x + w + lean - 6)} {f(y - h)}V{f(y + leg - 5)}", "#8b9f96", 2.6),
                         self.panel((x, y - 2), (x + w, y - 2), (x + w + lean, y - 2 - h), (x + lean, y - 2 - h), cols, 2, 1.6))
        return self

    def carport(self, x, y, w=250, n=3, cars=("#e2574c", "#2f7fb5", "#f3b63f"), h=66):
        self.add(oval(x + w / 2, y + 2, w * .54, 7, "#1f4a3a", 'opacity=".12"'))
        for i, c in enumerate(cars[:n]):
            self.add(self.car(x + 8 + i * (w - 4) / n, y, .72, c))
        posts = "".join(f"M{f(x + w * t)} {y}V{f(y - h)}M{f(x + w * t)} {f(y - h + 18)}l-20-16M{f(x + w * t)} {f(y - h + 18)}l22-22" for t in (.02, .5, .98))
        self.add(line(posts, "#7d938a", 6), self.panel((x - 18, y - h), (x + w + 6, y - h), (x + w + 34, y - h - 40), (x + 10, y - h - 40), max(6, round(w / 26)), 2))
        return self

    def wire(self, d, c=GOLD, w=4.6):
        return self.add(line(d, "#0c4a37", w + 4.4, 'opacity=".55"'), line(d, c, w, 'class="fl"'))

    def inverter(self, x, y, s=1):
        return self.add(put(x, y, s, oval(0, 1, 22, 4, "#1f4a3a", 'opacity=".14"'), rect(-16, -58, 32, 50, "#fff", 5, 'stroke="#9db5aa" stroke-width="2.4"'), rect(-10, -51, 20, 13, "#0c3550", 2),
                            line("M-7-44c2-6 4-6 7 0s5 6 7 0", "#6ee7b7", 1.8), circ(0, -29, 3.4, "#10b981", 'class="bl"'), line("M-8-19h16", "#c3d4cb", 3), line("M-10-8V0M10-8V0", "#7d938a", 4)))

    def generator(self, x, y, s=1):
        """The diesel generator that stays as backup."""
        return self.add(put(x, y, s, oval(48, 1, 56, 6, "#1f4a3a", 'opacity=".14"'), rect(0, -52, 96, 46, "#e8b13a", 5), rect(8, -44, 34, 28, "#c98f1f", 3), line("M14-38h22M14-31h22M14-24h22", "#f6d27a", 2.6),
                            rect(54, -42, 30, 18, "#3d5049", 3), circ(63, -33, 4, "#6ee7b7"), circ(75, -33, 4, "#f59e0b"), rect(72, -70, 7, 19, "#6b7f77", 2), rect(4, -8, 88, 8, "#5d7068", 2)))

    def pylon(self, x, y, s=1):
        return self.add(put(x, y, s, line("M-22 0L0-190 22 0M-34-150H34M-26-122H26M-17-46L13-78M17-46L-13-78M-9-106L10-134M9-106L-10-134", "#7b938a", 4)))

    # ------------------------------------------------------------ buildings ----
    def shed(self, x, y, w, h, dx=74, dy=70, wall=WALL, roof=ROOF, band=None, ribs=True):
        """A factory shed. Returns pt(along, up the slope) for its roof."""
        side = shade(wall, .86)
        self.add(poly([(x + 6, y + 6), (x + w, y + 6), (x + w + dx + 12, y - dy + 6), (x + w + dx, y - dy)], "#1f4a3a", 'opacity=".12"'),
                 poly([(x + w, y - h), (x + w + dx, y - h - dy), (x + w + dx, y - dy), (x + w, y)], side), rect(x, y - h, w, h, wall))
        if ribs:
            self.add('<path d="' + "".join(f"M{f(x + i)} {f(y - h + 4)}V{f(y)}" for i in range(14, int(w), 14)) + '" stroke="#1f4a3a" stroke-width="1" opacity=".09" fill="none"/>')
        if band:
            self.add(rect(x, y - 16, w, 16, band), poly([(x + w, y - 16), (x + w + dx, y - dy - 16), (x + w + dx, y - dy), (x + w, y)], shade(band, .82)))
        self.add(poly([(x - 5, y - h + 2), (x + w + 4, y - h + 2), (x + w + dx + 5, y - h - dy), (x + dx - 4, y - h - dy)], roof), line(f"M{f(x - 5)} {f(y - h + 2)}H{f(x + w + 4)}", shade(roof, .8), 4))
        return lambda a, b: (x + a * w + b * dx, y - h - b * dy)

    def block(self, x, y, w, h, dx=44, dy=34, cols=6, rows=4, wall=WALL, glass=GLASS, top="#dfe8e3", win=None, lit=False):
        """A concrete building with a flat roof and windows. Returns pt for the roof."""
        side = shade(wall, .85)
        self.add(poly([(x + 6, y + 5), (x + w, y + 5), (x + w + dx + 10, y - dy + 5), (x + w + dx, y - dy)], "#1f4a3a", 'opacity=".12"'),
                 poly([(x + w, y - h), (x + w + dx, y - h - dy), (x + w + dx, y - dy), (x + w, y)], side), rect(x, y - h, w, h, wall))
        gx, gy = w / cols, (h - 14) / rows
        ww, wh = win or (gx * .58, gy * .56)
        self.add('<path d="' + "".join(f"M{f(x + gx * i + (gx - ww) / 2)} {f(y - h + 12 + gy * j)}h{f(ww)}v{f(wh)}h-{f(ww)}z" for i in range(cols) for j in range(rows)) + f'" fill="{glass}"/>')
        n = max(1, round(dx / 22))
        self.add('<path d="' + "".join("M" + "L".join(f"{f(x + w + dx * (i + a) / n)} {f(y - h + 14 + gy * j - dy * (i + a) / n + b)}" for a, b in ((.25, 0), (.75, 0), (.75, wh), (.25, wh))) + "z"
                                       for i in range(n) for j in range(rows)) + f'" fill="{shade(glass, .86)}"/>')
        self.add(poly([(x - 4, y - h), (x + w + 2, y - h), (x + w + dx + 4, y - h - dy), (x + dx - 2, y - h - dy)], top), line(f"M{f(x - 4)} {f(y - h)}H{f(x + w + 2)}L{f(x + w + dx + 4)} {f(y - h - dy)}", shade(top, .86), 5))
        return lambda a, b: (x + a * w + b * dx, y - h - b * dy)

    def door(self, x, y, w=40, h=56, c="#0f7a57", open_=0):
        slats = "".join(f"M{f(x)} {f(yy)}h{f(w)}" for yy in range(int(y - h + 8), int(y - open_), 8))
        return self.add(rect(x, y - h, w, h, "#2b3f37"), rect(x, y - h, w, h - open_, c), line(slats, "#fff", 1.4, 'opacity=".35"') if slats else "")

    def windows(self, x, y, n, w=30, h=20, gap=14, c=GLASS):
        return self.add(*[rect(x + i * (w + gap), y, w, h, c, 2) for i in range(n)])

    def sign(self, x, y, t, c=GREEN, size=16, w=None):
        w = w or len(t) * size * .72 + 22
        return self.add(rect(x - w / 2, y - size - 6, w, size + 14, c, 5), text(x, y, t, "#fff", size))

    def stack(self, x, y, h=170, w=26, c="#d8c3b0", smoke=0, tint="#fff"):
        self.add(poly([(x - w / 2, y), (x - w * .34, y - h), (x + w * .34, y - h), (x + w / 2, y)], c), rect(x - w * .4, y - h - 5, w * .8, 8, shade(c, .82), 2), rect(x - w * .37, y - h + 22, w * .74, 10, shade(c, .74)))
        return self.puffs(x, y - h - 10, smoke, tint) if smoke else self

    def puffs(self, x, y, n=3, c="#fff", r=12):
        for i in range(n):
            self.add(put(x + i * 9, y - 10 - i * 15, 1, f'<circle class="pf" r="{r + i * 4}" fill="{c}" opacity="{.8 - i * .2:.1f}" style="animation-delay:-{i * 1.6:.1f}s"/>'))
        return self

    def silo(self, x, y, w=54, h=150, c="#dfe8e4", cone=True):
        d = shade(c, .84)
        self.add(oval(x + w / 2, y + 1, w * .58, 6, "#1f4a3a", 'opacity=".14"'), rect(x, y - h, w, h, c), rect(x + w * .66, y - h, w * .34, h, d), oval(x + w / 2, y, w / 2, 5, d))
        self.add("".join(line(f"M{f(x)} {f(yy)}H{f(x + w)}", "#1f4a3a", 1.2, 'opacity=".14"') for yy in range(int(y - h + 24), int(y), 26)))
        self.add(poly([(x - 2, y - h), (x + w / 2, y - h - 24), (x + w + 2, y - h)], shade(c, .93)) if cone else oval(x + w / 2, y - h, w / 2, 8, shade(c, 1.05)))
        return self

    def tank(self, x, y, w=60, h=110, c="#e6eef0"):
        """A rounded stainless tank on legs."""
        self.add(oval(x + w / 2, y + 1, w * .55, 5, "#1f4a3a", 'opacity=".14"'), line(f"M{f(x + 8)} {y}v-20M{f(x + w - 8)} {y}v-20", "#7d938a", 5), rect(x, y - h - 12, w, h, c, 18), rect(x + w * .62, y - h - 6, w * .24, h - 12, shade(c, .88), 8), rect(x + w * .14, y - h, 6, h - 26, "#fff", 3, 'opacity=".8"'))
        return self

    def fan(self, x, y, r=18, c="#6f867c"):
        blades = "".join(f'<path d="M0 0C{r * .3:.0f}-{r * .3:.0f} {r * .3:.0f}-{r * .8:.0f} 0-{r * .86:.0f}C-{r * .22:.0f}-{r * .6:.0f} -{r * .16:.0f}-{r * .3:.0f} 0 0z" transform="rotate({a})" fill="#e8f0ec"/>' for a in (0, 90, 180, 270))
        return self.add(circ(x, y, r + 4, c), circ(x, y, r, "#2f443b"), put(x, y, 1, f'<g class="f1">{circ(0, 0, r * .9, "none")}{blades}</g>'), circ(x, y, 3.4, c))

    # ------------------------------------------------------------ vehicles and people ----
    def wheel(self, x, y, r=9):
        return circ(x, y, r, "#26352f") + circ(x, y, r * .45, "#c8d5ce")

    def car(self, x, y, s=1, c="#e2574c", cls="", flip=False):
        return put(x, y, s, oval(50, 1, 52, 4, "#1f4a3a", 'opacity=".18"'), f'<path d="M3-12c0-10 5-13 14-14l12-2c8-11 14-15 27-15h7c12 0 18 7 23 16l7 2c5 1 7 5 7 12v3H3z" fill="{c}"/>',
                   '<path d="M37-29c5-6 9-8 17-8v8zM58-37h5c8 0 12 3 15 8H58z" fill="#dff1f8"/>', self.wheel(24, -8), self.wheel(78, -8), cls=cls, flip=flip)

    def truck(self, x, y, s=1, c=GREEN, box="#fff", label="", cls="", flip=False):
        return put(x, y, s, oval(84, 1, 88, 5, "#1f4a3a", 'opacity=".18"'), rect(0, -82, 122, 66, box, 4, 'stroke="#c3d2ca" stroke-width="2"'), text(61, -42, label, c, 18) if label else rect(0, -54, 122, 9, c, 0, 'opacity=".85"'),
                   f'<path d="M127-64h22c7 0 10 3 12 9l8 17v24h-42z" fill="{c}"/><path d="M134-56h14c4 0 6 2 7 6l5 13h-26z" fill="#dff1f8"/>', rect(0, -18, 169, 7, "#3d5049", 2), self.wheel(26, -10, 11), self.wheel(52, -10, 11), self.wheel(146, -10, 11), cls=cls, flip=flip)

    def tanker(self, x, y, s=1, c="#2f7fb5", body="#eef4f6", label="", cls="", flip=False):
        return put(x, y, s, oval(84, 1, 88, 5, "#1f4a3a", 'opacity=".18"'), rect(-2, -74, 126, 52, body, 25, 'stroke="#b9cad0" stroke-width="2"'), rect(12, -66, 98, 7, "#fff", 4), text(61, -42, label, c, 17) if label else rect(10, -50, 102, 8, c, 4, 'opacity=".8"'), rect(52, -80, 20, 7, "#9fb3ab", 3),
                   f'<path d="M129-64h20c7 0 10 3 12 9l8 17v24h-40z" fill="{c}"/><path d="M135-56h13c4 0 6 2 7 6l5 13h-25z" fill="#dff1f8"/>', rect(0, -22, 169, 8, "#3d5049", 2), self.wheel(26, -10, 11), self.wheel(52, -10, 11), self.wheel(146, -10, 11), cls=cls, flip=flip)

    def bus(self, x, y, s=1, c="#f5b52e", label="", cls=""):
        wins = "".join(rect(14 + i * 27, -60, 21, 19, "#dff1f8", 3) for i in range(5))
        return put(x, y, s, oval(84, 1, 88, 5, "#1f4a3a", 'opacity=".18"'), f'<path d="M4-14v-46c0-8 4-12 12-12h132c10 0 16 5 18 14l4 24v20z" fill="{c}"/>', wins, '<path d="M151-60c7 0 9 2 11 8l3 12h-14z" fill="#dff1f8"/>', rect(4, -33, 164, 5, shade(c, .72)),
                   text(80, -19, label, "#33483f", 11) if label else "", self.wheel(34, -10, 11), self.wheel(136, -10, 11), cls=cls)

    def tractor(self, x, y, s=1, c="#d9503f", cls=""):
        return put(x, y, s, oval(50, 1, 58, 5, "#1f4a3a", 'opacity=".18"'), rect(44, -46, 50, 22, c, 5), rect(16, -78, 38, 6, "#33483f", 2), line("M20-74v34M50-74v30", "#33483f", 4), rect(12, -44, 40, 22, shade(c, .85), 4), rect(80, -66, 6, 22, "#5d7068", 2),
                   self.wheel(26, -22, 23), self.wheel(86, -12, 13), cls=cls)

    def forklift(self, x, y, s=1, c="#f0a92b", load="#c99a62", cls="", flip=False):
        return put(x, y, s, rect(0, -34, 44, 22, c, 5), line("M6-34v-28h26l8 28", "#33483f", 4), rect(48, -66, 5, 60, "#5d7068"), rect(53, -10, 28, 4, "#5d7068"), rect(54, -40, 27, 29, load, 2), self.wheel(11, -8, 8), self.wheel(36, -8, 8), cls=cls, flip=flip)

    def person(self, x, y, s=1, c="#2f7fb5", hat="#f5b52e", more="", cls=""):
        return put(x, y, s, oval(0, 0, 11, 2.6, "#1f4a3a", 'opacity=".2"'), line("M-4-20L-5-1M4-20L5-1", "#33483f", 5), rect(-9, -42, 18, 25, c, 7), circ(0, -50, 7.6, "#b9805a"), f'<path d="M-9-51a9 9 0 0 1 18 0z" fill="{hat}"/>' if hat else '<path d="M-7.6-52a7.6 7.6 0 0 1 15.2 0z" fill="#33251c"/>', more, cls=cls)

    # ------------------------------------------------------------ the file ----
    def svg(self, title, w=W, h=H, sky=("#bfe5f4 0", "#e3f5ef .5", "#fff4d6 .74"), pv=("#27719c", "#0d3a57"), glint=.55, defs2=""):
        stops = lambda cs: "".join('<stop offset="%s" stop-color="%s"/>' % (c.split()[1], c.split()[0]) for c in cs)
        defs = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{stops(sky)}</linearGradient>'
                '<linearGradient id="sun" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fde047"/><stop offset="1" stop-color="#f59e0b"/></linearGradient>'
                f'<linearGradient id="pv" x1="0" y1="0" x2="1" y2="1">{stops((pv[0] + " 0", pv[1] + " 1"))}</linearGradient>'
                f'<linearGradient id="glint" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity="{glint}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                f'<clipPath id="faces"><path d="{"".join(self.faces)}"/></clipPath>{defs2}')
        # one highlight passes over every module in the drawing; it is drawn last, so nothing may stand in front of a module
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" id="still" role="img"><title>{title}</title><style>{STYLE}</style><defs>{defs}</defs>'
                + "".join(self.out) + f'<g clip-path="url(#faces)"><path class="sh" d="M-60 600L120 0H210L30 600z" transform="translate(-420 0)" fill="url(#glint)"/></g></svg>\n')

    def turbine(self, x, y, s=1, t=9, c="#f1f8f4"):
        blades = "".join(f'<path d="M-2.8-3C-5.6-16-2.8-38 0-56C2.2-38 4.2-16 2.8-3z" transform="rotate({a})"/>' for a in (0, 120, 240))
        return self.add(poly([(x - 3.6 * s, y), (x - 1.7 * s, y - 116 * s), (x + 1.7 * s, y - 116 * s), (x + 3.6 * s, y)], shade(c, .9)),
                        put(x, y - 118 * s, s, f'<g class="sp" style="animation-duration:{t}s" fill="{c}">{circ(0, 0, 56, "none")}{blades}</g>', circ(0, 0, 4.4, c)))


# ==================================================================== the strip above the footer ====
def footer_scene(night=False):
    """1600 x 220, where the page meets the footer: windmills on the hills, solar rows, the sun, a tea factory and a town. The top of its sky
    has the colour of the foot of .cta-strip and its ground that of the top of .footer, so it joins both. The middle third is what a phone
    shows. The sun sits at 50% / 47%, where main.js lays the button that turns day into night (footer-night.svg)."""
    s, (w, h) = Scene(), (1600, 220)
    far, mid, near, ground = ("#0e3b3d", "#0b3a33", "#0a4a36", "#0c5e44") if night else ("#6fb59a", "#3d9474", "#1d7657", "#0c5e44")
    wall, lit, white = ("#29524a", "#ffd76a", "#b9cfc9") if night else ("#fbf6e8", "#8fc9da", "#f6fbf8")
    s.add(rect(0, 0, w, h, "url(#sky)"))
    if night:
        for i, (x, y) in enumerate(((60, 30), (150, 78), (236, 24), (330, 58), (418, 92), (470, 20), (548, 66), (610, 28), (668, 96), (706, 44), (880, 30), (930, 84), (986, 46), (1050, 20), (1112, 72), (1190, 38), (1268, 88), (1330, 26), (1410, 62), (1486, 32), (1560, 80))):
            s.add(circ(x, y, 1.3 + i % 3 * .5, "#fff", f'class="bl" style="animation-duration:{3 + i % 4}s;animation-delay:-{i % 5 * .7:.1f}s"'))
        s.add(circ(800, 104, 104, "url(#glow)"), circ(800, 104, 27, "#f4f1dc"), circ(791, 97, 5, "#dcd8bd"), circ(808, 112, 7, "#dcd8bd"), circ(810, 93, 3.4, "#dcd8bd"))
    else:
        rays = "".join(f'<path d="M0-44V-54" transform="rotate({a})"/>' for a in range(0, 360, 30))
        s.add(oval(800, 112, 330, 112, "url(#glow)"), put(800, 104, 1, f'<g class="sp" stroke="#fcd34d" stroke-width="4.4" stroke-linecap="round">{circ(0, 0, 54, "none", "stroke=\"none\"")}{rays}</g>'), circ(800, 104, 31, "url(#sun)"))
        s.add(s.cloud(240, 66, .62), s.cloud(640, 46, .5), s.cloud(1180, 58, .6))
        s.add(put(520, 84, 1, line("M0 0q6-7 12 0q6-7 12 0M34 12q5-6 10 0q5-6 10 0M-26 14q5-6 10 0q5-6 10 0", "#e9f6ee", 2.4), cls="cl"))
    s.add(f'<path d="M0 148c140-46 300-50 470-20s330 26 520-8 400-34 610 12v88H0z" fill="{far}"/>')
    for x, y, k, t in ((92, 140, .5, 8), (404, 122, .5, 7), (704, 134, .46, 8), (1068, 118, .5, 7), (1300, 116, .52, 8), (1548, 130, .5, 7)):
        s.turbine(x, y, k, t, shade(white, .96))
    s.add(f'<path d="M0 178c180-40 360-36 560-10s420 8 600-16 300-20 440 2v66H0z" fill="{mid}"/>')
    for x, y, k, t in ((300, 158, .86, 11), (590, 172, .94, 12), (1000, 172, .92, 11), (1226, 156, .84, 10), (1420, 152, .84, 12)):
        s.turbine(x, y, k, t, white)
    s.add(f'<path d="M0 196c260-22 520-20 800-10s560 2 800-14v48H0z" fill="{near}"/>')
    # a tea factory among its bushes, on the left
    s.shed(70, 198, 132, 38, 30, 26, wall=wall, roof="#2c6b52" if night else "#4f9c78", band=None, ribs=False)
    s.windows(82, 170, 6, 12, 11, 7, lit).stack(222, 184, 66, 11, shade("#cdb7a4", .5) if night else "#cdb7a4").puffs(222, 112, 2, "#fff", 5)
    s.add("".join(s.tree(x, y, k, "#1f6b4e" if night else "#2f9a68") for x, y, k in ((30, 200, .44), (252, 198, .4), (330, 196, .42), (1180, 190, .4), (1544, 186, .46), (1584, 190, .4))))
    # a factory and a block of flats with solar on their roofs, on the right
    pt = s.shed(1280, 194, 150, 40, 38, 32, wall=wall, roof="#4a6b62" if night else ROOF, ribs=False)
    s.on(pt, .05, .95, .12, .9, 8, 3).windows(1292, 166, 6, 15, 12, 7, lit)
    pt = s.block(1476, 190, 48, 74, 16, 12, 3, 5, wall, lit, "#3b5c53" if night else "#dfe8e3")
    s.add(s.panel(pt(.0, .1), pt(.9, .1), (pt(.9, .1)[0] + 9, pt(.9, .1)[1] - 17), (pt(0, .1)[0] + 9, pt(0, .1)[1] - 17), 3, 2, 1.4))
    s.add(f'<path d="M0 210c260-10 520-10 800-6s560 0 800-8v24H0z" fill="{ground}"/>')
    # the solar rows, and the cable to the factory
    for y, x0, n, step, tw, th in ((194, 520, 6, 100, 90, 24), (214, 470, 6, 124, 112, 31)):
        for i in range(n):
            s.add(s.table(x0 + i * step, y, tw, th, th * .62, 6, 2, 11))
    s.wire("M1206 210H1350V198", "#6ee7b7" if night else GOLD, 2.6)
    bush = "".join(f"M{x} {216 + i % 2 * 5}c0-11 26-11 26 0z" for i, x in enumerate(range(-6, 440, 15)))
    s.add(f'<path d="{bush}" fill="{"#17694b" if night else "#2f9a68"}"/>')
    sky = ("#07261b 0", "#08303a .45", "#124a5c .8") if night else ("#07261b 0", "#0e5243 .24", "#4b9d86 .5", "#c5d7a0 .68", "#fbdc97 .8")
    return s.svg("Solar rows, windmills and a tea factory " + ("at night" if night else "in the morning sun"), w, h, sky, ("#1d4a63", "#0b2536") if night else ("#27719c", "#0d3a57"), .3 if night else .6,
                 '<radialGradient id="glow"><stop offset="0" stop-color="%s" stop-opacity="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (("#dff3ff", ".34", "#dff3ff") if night else ("#fff1b8", ".85", "#fbd68a")))


# ==================================================================== the industries ====
def tea():
    s = Scene().sky("tea", "grass")
    pt = s.shed(56, 420, 300, 104, 70, 66, roof="#4f9c78", band="#0f7a57")
    s.windows(76, 338, 7, 26, 24, 15).door(182, 420, 46, 46).stack(410, 372, 150, 24, "#cdb7a4", 3)
    s.sign(206, 334 - 104 + 82, "TEA FACTORY", "#0c5e44", 13)
    s.generator(392, 440, .72)
    s.field(500, 470, 2, 3, 176, 50, 20, 58)
    s.inverter(474, 470, .9)
    s.wire("M470 474H330V424")
    s.add(s.tree(934, 446, .9), s.tree(24, 446, .9))
    s.tea_rows(502, 4)
    basket = '<path d="M-15-44h9l-1 18h-7z" fill="#c79a5b"/>'
    s.add(s.person(238, 540, 1.05, "#d4537e", None, basket), s.person(610, 568, 1.2, "#e8a23a", None, basket), s.person(296, 580, 1.25, "#5b7fd0", None, basket))
    return s


def steel():
    s = Scene().sky("city", "yard")
    s.stack(96, 424, 250, 34, "#c9d3cf", 3).stack(150, 424, 210, 30, "#c9d3cf", 3)
    pt = s.shed(196, 436, 520, 150, 92, 88, roof="#b7c8c0", band="#33483f")
    s.on(pt, .04, .47, .12, .9, 12, 4).on(pt, .53, .96, .12, .9, 12, 4)
    s.add(rect(236, 322, 210, 114, "#2b2622"), rect(236, 322, 210, 10, "#f59e0b"), f'<g class="bl">{oval(344, 426, 88, 10, "#f97316", "opacity=\".6\"")}</g>', line("M250 340H432", "#8b9f96", 7), line("M344 340v30", "#8b9f96", 4),
          poly([(316, 370), (372, 370), (362, 408), (326, 408)], "#7a5140"), oval(344, 372, 28, 7, "#fde047"), line("M352 408c4 10 4 14 3 24", "#fbbf24", 6))
    s.windows(486, 336, 5, 32, 20, 12).door(650, 436, 48, 66)
    s.inverter(752, 440).wire("M752 446V466H560V440")
    for k in range(3):
        s.add(line(f"M806 {430 - k * 15}h120", ("#9b6a4b", "#b27c58", "#c48e68")[k], 11), line(f"M806 {430 - k * 15}h120", "#e6b994", 2, 'stroke-dasharray="2 8"'))
    s.road(516, 54).add(s.truck(120, 552, 1, "#c4452f", "#8b9aa0", cls="dr"), s.person(488, 500, 1, "#e2703a"), s.person(520, 500, 1, "#2f7fb5"))
    return s


def cement():
    s = Scene().sky("plain", "soil")
    s.add(rect(96, 190, 84, 246, "#d6ddda"), rect(158, 190, 22, 246, "#bcc8c3"), "".join(line(f"M96 {y}h84M96 {y}l84 48M180 {y}l-84 48", "#8fa39b", 3) for y in range(196, 420, 48)))
    for k in range(3):
        s.add(poly([(112, 210 + k * 70), (162, 210 + k * 70), (142, 250 + k * 70), (132, 250 + k * 70)], "#eef3f0", 'stroke="#8fa39b" stroke-width="2"'))
    s.add(put(0, 0, 1, '<g transform="rotate(4 330 380)">' + rect(178, 358, 300, 34, "#c6a07c", 8) + "".join(rect(x, 352, 12, 46, "#9b7a5b", 2) for x in (214, 300, 386, 450)) + "</g>"))
    s.stack(226, 432, 214, 26, "#dfe5e2", 3)
    s.silo(500, 436, 62, 190, "#e8eeeb").silo(568, 436, 62, 190, "#e8eeeb").silo(636, 436, 62, 190, "#e8eeeb")
    s.add(rect(500, 232, 200, 8, "#8fa39b"), line("M478 392L520 240", "#8fa39b", 8))
    s.pylon(884, 432, .92)
    s.field(470, 528, 2, 2, 200, 54, 18, 62).inverter(440, 526).wire("M436 530H330V484")
    s.add(rect(292, 440, 76, 44, "#eef3f0", 2), rect(286, 434, 88, 8, "#8fa39b", 2), rect(302, 454, 16, 30, "#7d938a"), rect(328, 452, 30, 14, GLASS, 2))
    s.add(rect(0, 548, W, 52, "#cdb487"), s.truck(90, 584, .98, "#7d5a3a", "#efe7d8", "CEMENT", cls="dr"))
    return s


def mines():
    s = Scene().sky("plain", "soil")
    for k, c in enumerate(("#d9b98a", "#cda776", "#bf9562", "#ad8352")):
        s.add(f'<path d="M0 {306 + k * 32}h{430 - k * 54}l-26 32H0z" fill="{c}"/>', f'<path d="M0 {334 + k * 32}h{404 - k * 54}v5H0z" fill="#8f6b41" opacity=".35"/>')
    s.add(rect(0, 432, 960, 6, "#c6a878"))
    s.add(put(196, 430, 1.05, rect(-6, -18, 62, 16, "#33483f", 8), rect(2, -52, 46, 34, "#f0a92b", 5), rect(28, -48, 16, 16, "#dff1f8", 2), f'<g class="bb">{line("M10-46L-34-92-70-54", "#d98f17", 10)}<path d="M-84-58h26l-6 26h-16z" fill="#5d7068"/></g>'))
    s.add(put(300, 440, 1, '<path d="M0-50h96l14 22H18z" fill="#f0a92b"/>', '<path d="M8-52c14-20 60-24 82 0z" fill="#8f6b41"/>', rect(20, -30, 92, 14, "#33483f", 3), rect(96, -62, 26, 32, "#d98f17", 4), rect(102, -57, 16, 14, "#dff1f8", 2), s.wheel(34, -14, 15), s.wheel(98, -14, 15), cls="dr"))
    s.add('<path d="M470 432c60-30 360-34 490-10v14H470z" fill="#a9d4a4"/>')
    s.field(500, 500, 2, 3, 180, 52, 18, 56)
    s.inverter(474, 506).pylon(934, 420, .8)
    s.wire("M474 512V540H252", "#6ee7b7")
    s.add(rect(120, 494, 132, 58, "#e8eeea", 3), poly([(110, 496), (262, 496), (246, 474), (128, 474)], "#7d938a"), rect(140, 512, 26, 40, "#0f7a57"), rect(182, 512, 52, 20, GLASS, 2), text(208, 548, "PUMPS", "#33483f", 12))
    s.add(s.person(330, 552, 1.05, "#e2703a"), s.person(362, 556, 1.05, "#2f7fb5"), s.tree(760, 560, .55), s.tree(820, 572, .62), s.tree(884, 562, .55))
    return s


def textile():
    s = Scene().sky("city", "yard")
    n, tw, x0, y0 = 6, 92, 70, 300
    s.add(rect(x0, y0, n * tw, 136, "#f3e3d6"), rect(x0, y0 + 118, n * tw, 18, "#c26a4a"))
    for i in range(n):
        x = x0 + i * tw
        s.add(poly([(x, y0), (x, y0 - 66), (x + tw, y0)], "#e3cdbc"), rect(x + 3, y0 - 58, 9, 54, GLASS))
        s.add(s.panel((x + tw - 1, y0 - 4), (x + tw + 27, y0 - 26), (x + 34, y0 - 88), (x + 5, y0 - 66), 3, 5))
    s.windows(92, 326, 10, 34, 34, 19, "#cfe9f1").door(330, 436, 56, 62, "#c26a4a")
    s.stack(668, 436, 210, 28, "#d9a183", 2)
    pt = s.shed(706, 436, 190, 90, 54, 56, band="#c26a4a")
    s.on(pt, .05, .95, .12, .88, 7, 3).windows(724, 366, 4, 28, 20, 14)
    s.inverter(652, 470, .9).wire("M652 474V492H380V444")
    for i, c in enumerate(("#d4537e", "#f3b63f", "#2f7fb5", "#48a677", "#8a63c4", "#e2703a")):
        x = 96 + i * 74
        s.add(oval(x + 20, 570, 30, 6, "#1f4a3a", 'opacity=".14"'), poly([(x, 566), (x + 40, 566), (x + 30, 508), (x + 10, 508)], c), line("".join(f"M{x + 4 + k} {556 - k * 7}l{32 - 2 * k}-5" for k in range(6)), "#fff", 2, 'opacity=".4"'), rect(x + 13, 500, 14, 10, "#c9a06f", 2), oval(x + 20, 566, 20, 4, shade(c, .8)))
    for k, c in enumerate(("#d4537e", "#48a677", "#f3b63f")):
        s.add(rect(600, 546 - k * 24, 250, 22, c, 11), circ(850, 557 - k * 24, 11, shade(c, 1.15)), circ(850, 557 - k * 24, 4, "#8a6242"))
    s.add(s.person(900, 572, 1.15, "#2f7fb5", None))
    return s


def auto():
    s = Scene().sky("city", "yard")
    pt = s.shed(66, 412, 560, 132, 96, 86, band="#2f5f8f")
    s.on(pt, .03, .32, .1, .9, 9, 4).on(pt, .36, .65, .1, .9, 9, 4).on(pt, .69, .97, .1, .9, 9, 4)
    s.add(rect(104, 316, 330, 96, "#23343a"), line("M112 336h314", "#f0a92b", 6))
    for i, c in enumerate(("#d5dde0", "#2f7fb5", "#e2574c")):
        s.add(put(120 + i * 106, 404, .86, "", s.car(0, 0, 1, c)), line(f"M{150 + i * 106} 336v18l16 12", "#f0a92b", 6))
    s.add(line("M108 408h322", "#8b9f96", 5, 'stroke-dasharray="10 7"')).windows(462, 326, 4, 30, 20, 10).door(550, 412, 50, 60, "#2f5f8f")
    s.stack(756, 412, 150, 24, "#cfd8d4", 0)
    for k in range(3):
        for i in range(3 - k):
            s.add(circ(812 + i * 44 + k * 22, 398 - k * 36, 20, "#2b3733"), circ(812 + i * 44 + k * 22, 398 - k * 36, 9, "#dbe5df"))
    s.carport(110, 520, 380, 4, ("#e2574c", "#2f7fb5", "#f3b63f", "#c2d0d3"), 64).carport(560, 520, 330, 3, ("#48a677", "#c2d0d3", "#8a63c4"), 64)
    s.inverter(528, 520, .9).wire("M528 464V416")
    s.add(rect(0, 556, W, 44, "#61736c"), line("M10 578H960", "#e8efeb", 4, 'stroke-dasharray="34 26"'), s.car(300, 592, .92, "#f3b63f", cls="dr"))
    return s


def engineering():
    s = Scene().sky("city", "yard")
    pt = s.shed(80, 436, 470, 142, 90, 84, band="#c98208")
    s.on(pt, .04, .47, .12, .9, 11, 4).on(pt, .53, .96, .12, .9, 11, 4)
    gear = "".join(rect(-5, -34, 10, 12, "#7d938a", 2, f'transform="rotate({a})"') for a in range(0, 360, 45))
    s.add(put(190, 372, 1.15, f'<g class="sp" style="animation-duration:18s">{gear}{circ(0, 0, 26, "#7d938a")}{circ(0, 0, 10, WALL)}</g>'), put(251, 398, .72, f'<g class="sp" style="animation-duration:12s;animation-direction:reverse">{gear}{circ(0, 0, 26, "#f0a92b")}{circ(0, 0, 10, WALL)}</g>'))
    s.windows(300, 330, 4, 36, 22, 14).door(318, 436, 70, 72, "#c98208", 26)
    s.add(line("M640 440V250H900V440M640 270H900M640 262H900", "#f0a92b", 11), rect(738, 254, 36, 22, "#33483f", 3), f'<g class="bb">{line("M756 276v66", "#33483f", 4)}{circ(756, 372, 34, "#c99a62")}{circ(756, 372, 22, "#e2703a")}{circ(756, 372, 8, "#8a6242")}</g>')
    for x, c in ((612, "#2f7fb5"), (700, "#d4537e"), (788, "#48a677"), (876, "#33483f")):
        s.add(oval(x, 528, 40, 6, "#1f4a3a", 'opacity=".15"'), circ(x, 490, 38, "#c99a62"), circ(x, 490, 27, c), "".join(circ(x, 490, r, "none", 'stroke="#fff" stroke-width="1.4" opacity=".35"') for r in (22, 17, 12)), circ(x, 490, 8, "#8a6242"))
    s.inverter(556, 482, .95).wire("M552 488V506H352V444")
    s.add(s.truck(90, 566, .98, "#2f5f8f", cls="dr"), s.person(470, 566, 1.12, "#e2703a"), s.person(506, 566, 1.12, "#2f7fb5"))
    return s


def plastics():
    s = Scene().sky("city", "yard")
    for i, c in enumerate(("#8ec9e6", "#f2c25b", "#e88f8f")):
        s.silo(76 + i * 62, 434, 54, 176, c)
    s.add(line("M100 250c0-30 180-34 200 40", "#8fa39b", 7))
    pt = s.shed(280, 436, 500, 138, 90, 84, band="#7a4fb0")
    s.on(pt, .04, .47, .12, .9, 12, 4).on(pt, .53, .96, .12, .9, 12, 4)
    s.add(rect(312, 340, 250, 96, "#2b3a40"), put(330, 428, 1, rect(0, -46, 74, 40, "#e8eeea", 4), rect(78, -34, 60, 20, "#9fb3ab", 3), rect(142, -52, 52, 46, "#7a4fb0", 4), rect(98, -62, 22, 28, "#f2c25b", 3), circ(20, -26, 5, "#10b981", 'class="bl"'), rect(0, -8, 194, 8, "#5d7068")))
    s.windows(594, 336, 4, 30, 20, 12).door(690, 436, 56, 64, "#7a4fb0")
    s.inverter(826, 440).wire("M826 446V468H640V442")
    for r in range(3):
        for i in range(4 - r):
            c = ("#e2574c", "#2f7fb5", "#48a677", "#f3b63f")[(i + r) % 4]
            s.add(rect(84 + i * 66 + r * 33, 546 - r * 34, 60, 30, c, 4), line(f"M{94 + i * 66 + r * 33} {556 - r * 34}h40M{94 + i * 66 + r * 33} {566 - r * 34}h40", "#fff", 3, 'opacity=".45"'))
    s.add(s.forklift(430, 576, 1.25, "#f0a92b", "#2f7fb5", cls="mv"), s.person(700, 574, 1.15, "#7a4fb0"), s.tree(900, 566, .8))
    return s


def plywood():
    s = Scene().sky("hills", "yard")
    s.stack(116, 432, 190, 28, "#c98d6d", 3, "#f4f1ea")
    s.add(rect(60, 366, 100, 68, "#b7654a", 3), poly([(52, 368), (168, 368), (154, 346), (66, 346)], "#8f4c37"), rect(84, 392, 44, 42, "#3a2a22"), f'<g class="bl">{oval(106, 424, 18, 12, "#f97316")}</g>')
    pt = s.shed(190, 436, 510, 134, 90, 86, wall="#f4eee4", roof="#c9bfae", band="#a9744a")
    s.on(pt, .04, .47, .12, .9, 12, 4).on(pt, .53, .96, .12, .9, 12, 4)
    s.windows(214, 334, 5, 34, 22, 14).door(470, 436, 78, 76, "#a9744a", 40).windows(576, 334, 3, 30, 22, 10)
    s.inverter(746, 440).wire("M746 446V466H560V442")
    for r in range(4):
        for i in range(5 - r):
            s.add(circ(806 + i * 32 + r * 16, 424 - r * 27, 16, "#8a5a36"), circ(806 + i * 32 + r * 16, 424 - r * 27, 11, "#d9b083"), circ(806 + i * 32 + r * 16, 424 - r * 27, 5, "none", 'stroke="#b98a5a" stroke-width="1.6"'))
    for j, x in enumerate((120, 286)):
        for k in range(8):
            s.add(rect(x, 560 - k * 9, 142, 7, ("#e3c08f", "#d4ab74")[k % 2], 1))
        s.add(rect(x + 10, 567, 20, 8, "#8a5a36"), rect(x + 112, 567, 20, 8, "#8a5a36"))
    s.add(s.tractor(520, 576, 1.05, "#d9503f"), put(640, 576, 1, rect(0, -24, 150, 8, "#5d7068"), s.wheel(30, -10, 11), s.wheel(120, -10, 11), "".join(circ(14 + i * 24, -36, 12, "#8a5a36") + circ(14 + i * 24, -36, 7, "#d9b083") for i in range(6)), "".join(circ(26 + i * 24, -56, 12, "#8a5a36") + circ(26 + i * 24, -56, 7, "#d9b083") for i in range(5))), s.person(876, 574, 1.15, "#e2703a"))
    return s


def pharma():
    s = Scene().sky("mount", "grass")
    pt = s.block(90, 436, 430, 172, 70, 60, 10, 3, "#fbfdfc", "#a9dbe9")
    s.tilted(pt, 6, 2, 56, 26, 12, .02, .78, .12, .6)
    for i in range(2):
        x, y = pt(.86, .2 + i * .42)
        s.add(rect(x - 8, y - 34, 58, 34, "#dfe7e3", 3)).fan(x + 20, y - 18, 11)
    s.add(rect(260, 372, 74, 64, "#0f7a57", 3), rect(268, 382, 26, 54, "#cfeee2", 2), rect(300, 382, 26, 54, "#cfeee2", 2), put(297, 352, 1, rect(-32, -11, 64, 22, "#fff", 11, 'stroke="#c3d2ca" stroke-width="2"'), '<path d="M0-11h21a11 11 0 0 1 0 22H0z" fill="#10b981"/>'))
    for i, h in enumerate((130, 156, 130)):
        s.tank(620 + i * 74, 440, 62, h)
    s.add(line("M620 330H590V400H596M682 296h12M756 296h12M842 340h40v96", "#8fb7c4", 8), line("M648 306v-28h150v34", "#8fb7c4", 7))
    s.puffs(886, 330, 2)
    s.inverter(588, 440).wire("M588 446V470H330V442")
    s.road(520, 50).add(s.truck(110, 554, .95, "#0f7a57", label="Rx", cls="dr"), s.tree(40, 500, .8), s.tree(910, 502, .85), s.person(430, 506, 1, "#ffffff", "#bfe3ee"), s.person(462, 506, 1, "#ffffff", "#bfe3ee"))
    return s


def paper():
    s = Scene().sky("plain", "yard")
    s.stack(870, 432, 184, 26, "#d8c3b0", 3)
    pt = s.shed(80, 436, 640, 140, 96, 86, band="#9b6f45")
    s.on(pt, .03, .32, .1, .9, 10, 4).on(pt, .36, .65, .1, .9, 10, 4).on(pt, .69, .97, .1, .9, 10, 4)
    s.add(rect(120, 334, 330, 102, "#2b3a40"), "".join(put(170 + i * 78, 392, 1, f'<g class="f1" style="animation-duration:6s">{circ(0, 0, 25, "#f4ead6")}{circ(0, 0, 7, "#8a6242")}{line("M0-24V-10", "#d9c8a4", 3)}</g>') for i in range(4)), line("M168 366H410M170 420H406", "#fff", 5))
    s.windows(488, 338, 4, 34, 22, 14).door(600, 436, 70, 70, "#9b6f45")
    s.inverter(812, 440).wire("M812 446V468H560V442")
    for x, y in ((96, 566), (164, 566), (130, 512)):
        s.add(oval(x + 30, y, 32, 7, "#1f4a3a", 'opacity=".14"') if y > 540 else "", rect(x, y - 54, 60, 52, "#f7efdf"), oval(x + 30, y - 2, 30, 7, "#e6d9bd"), oval(x + 30, y - 54, 30, 7, "#fffaf0"), oval(x + 30, y - 54, 8, 2.4, "#8a6242"))
    s.add(rect(300, 544, 360, 12, "#5d7068", 6), line("M320 556v24M480 556v24M640 556v24", "#5d7068", 6))
    s.add('<g class="mv">' + "".join(rect(312 + i * 64, 506, 42, 38, "#d4a36a", 2) + rect(328 + i * 64, 506, 9, 38, "#b98650") for i in range(5)) + "</g>", s.person(706, 580, 1.15, "#2f7fb5"), s.truck(748, 584, .98, "#9b6f45", "#fff"))
    return s


def msme():
    s = Scene().sky("city", "yard")
    s.add(rect(30, 322, 160, 114, "#e9ddcf"), poly([(22, 324), (198, 324), (240, 280), (64, 280)], "#c9b9a4")).windows(56, 356, 2, 40, 30, 20)
    pt = s.shed(250, 440, 360, 134, 88, 84, wall="#fdf6ea", roof="#c4d4cc", band="#c98208")
    s.on(pt, .05, .95, .12, .9, 12, 4)
    s.add(rect(284, 332, 292, 26, "#c98208", 4), text(430, 351, "WORKSHOP", "#fff", 17))
    s.door(296, 440, 122, 70, "#9fb3ab", 40)
    s.add(put(334, 440, .8, rect(0, -30, 58, 30, "#2f7fb5", 3), circ(42, -40, 13, "#c8d5ce"), circ(42, -40, 5, "#33483f")), f'<g class="bl">{line("M382 404l6-7M386 410l9-3M380 398l1-9", "#f59e0b", 3)}</g>')
    s.windows(452, 376, 3, 32, 26, 12)
    s.add(rect(700, 304, 190, 132, "#dfe9e4"), poly([(692, 306), (898, 306), (936, 266), (730, 266)], "#b7c8c0")).windows(722, 340, 3, 38, 28, 16).door(770, 436, 50, 54, "#6f867c")
    s.inverter(652, 444, .95).wire("M652 450V474H520V446")
    s.road(520, 54).add(put(120, 558, 1, oval(56, 1, 60, 5, "#1f4a3a", 'opacity=".18"'), '<path d="M2-14v-42c0-6 3-9 9-9h56c14 0 20 6 27 18l12 6c5 3 6 7 6 13v14z" fill="#0f7a57"/><path d="M70-56c10 0 14 5 19 15H70z" fill="#dff1f8"/>', text(34, -32, "PARTS", "#fff", 14), s.wheel(28, -10, 10), s.wheel(88, -10, 10), cls="dr"))
    s.add(s.person(456, 498, 1.05, "#2f7fb5", None), s.person(488, 498, 1.05, "#e2703a", None), rect(556, 476, 40, 24, "#d4a36a", 2), rect(566, 452, 32, 24, "#c4935a", 2), s.tree(928, 504, .8))
    return s


def food():
    s = Scene().sky("plain", "yard")
    for i in range(3):
        s.tank(60 + i * 66, 438, 56, 136 - (i == 1) * 26, "#e4edf0")
    s.add(line("M88 288v-18h200v60", "#8fb7c4", 7))
    pt = s.shed(272, 436, 500, 140, 90, 86, band="#d9503f")
    s.on(pt, .04, .47, .12, .9, 12, 4).on(pt, .53, .96, .12, .9, 12, 4)
    s.add(rect(306, 344, 290, 92, "#eaf6f2", 4, 'stroke="#c3d2ca" stroke-width="3"'), rect(316, 398, 270, 9, "#5d7068", 4))
    items = "".join((rect(322 + i * 64, 370, 18, 28, "#e2574c", 4) + rect(322 + i * 64, 377, 18, 8, "#fff")) if i % 2 else (f'<path d="M{322 + i * 64} 398v-20l5-6v-8h8v8l5 6v20z" fill="#48a677"/>' + rect(322 + i * 64, 384, 18, 8, "#fff")) for i in range(-1, 4))
    s.add(f'<svg x="312" y="350" width="278" height="50" viewBox="312 350 278 50"><g class="mv">{items}</g></svg>', line("M330 407v26M450 407v26M572 407v26", "#5d7068", 5))
    s.windows(626, 338, 3, 32, 20, 12).door(660, 436, 66, 66, "#d9503f")
    s.inverter(824, 440).wire("M824 446V468H620V442")
    for r in range(3):
        for i in range(4 - (r == 2)):
            s.add(rect(96 + i * 50 + (r == 2) * 25, 540 - r * 34, 46, 31, "#d4a36a", 2), rect(114 + i * 50 + (r == 2) * 25, 540 - r * 34, 9, 31, "#e8c793"))
    s.add(s.forklift(320, 572, 1.2, "#f0a92b", "#d4a36a", cls="mv"), s.truck(560, 578, 1.05, "#d9503f", "#fff", "FOODS"), s.person(500, 576, 1.1, "#fff", "#bfe3ee"), s.tree(908, 562, .9))
    return s


def mills():
    s = Scene().sky("plain", "grass")
    s.silo(74, 436, 70, 176, "#e8dfc8").silo(150, 436, 70, 176, "#e8dfc8").silo(226, 436, 70, 176, "#e8dfc8")
    s.add(line("M110 236H300L372 330", "#a58f63", 9), line("M118 236H292", "#d9c48f", 3, 'class="fl"'))
    pt = s.shed(340, 436, 420, 138, 88, 84, wall="#fbf5e6", band="#b58a34")
    s.on(pt, .04, .96, .12, .9, 18, 4)
    s.windows(366, 338, 6, 34, 24, 16).door(520, 436, 68, 66, "#b58a34").stack(864, 432, 170, 24, "#d0a98c", 3)
    s.inverter(796, 442, .95).wire("M796 448V466H640V442")
    for r in range(3):
        for i in range(4 - r):
            s.add(f'<path d="M{604 + i * 40 + r * 20} {466 - r * 20}c-5-16 4-19 18-19s24 3 19 19z" fill="{("#ead9ae", "#dfcb98")[(i + r) % 2]}" stroke="#bfa76c" stroke-width="1.4"/>')
    s.add(rect(0, 494, W, 106, "#c9b45a"), rect(0, 490, W, 7, "#a58f3d")).crops(530, 4, "#e3c84f")
    s.add(s.tractor(110, 520, .95, "#d9503f", cls="dr"), s.person(420, 520, 1.05, "#e8a23a", None), s.tree(36, 482, .8), s.tree(926, 480, .85))
    return s


def cold():
    s = Scene().sky("plain", "yard")
    pt = s.block(150, 438, 470, 176, 84, 70, 1, 1, "#f4f9fb", "#f4f9fb", win=(1, 1))
    s.add('<path d="' + "".join(f"M{x} 266V436" for x in range(176, 620, 26)) + '" stroke="#c9dbe2" stroke-width="2"/>', rect(150, 420, 470, 18, "#5aa9cc"))
    flake = "".join(f'<g transform="rotate({a})">{line("M0 0V-34M0-20l-9-9M0-20l9-9", "#5aa9cc", 5)}</g>' for a in range(0, 360, 60))
    s.add(put(256, 336, 1.1, f'<g class="sp" style="animation-duration:40s">{circ(0, 0, 38, "none")}{flake}</g>'))
    s.add(text(424, 326, "COLD", "#2f7fa3", 30), text(424, 356, "STORE", "#2f7fa3", 30))
    s.door(520, 438, 66, 80, "#5aa9cc")
    a, b = pt(0, .1), pt(1, .1)
    posts = "".join(f"M{f(pt(t, .1)[0])} {f(pt(t, .1)[1])}v-28M{f(pt(t, .8)[0])} {f(pt(t, .8)[1])}v-28" for t in (.03, .27, .5, .74, .97))
    s.add(line(posts, "#7d938a", 5))
    up = lambda u, v: (pt(u, v)[0], pt(u, v)[1] - 28)
    s.on(up, .0, .48, .08, .92, 11, 3).on(up, .52, 1, .08, .92, 11, 3)
    s.add(rect(744, 346, 150, 90, "#e3ebe7", 3), rect(744, 346, 150, 12, "#9fb3ab")).fan(784, 396, 24).fan(850, 396, 24)
    s.puffs(800, 336, 3, "#eef8fb", 10).generator(60, 440, .8).inverter(708, 442, .9)
    s.wire("M706 448V468H560V444")
    s.road(520, 54).add(s.truck(330, 556, 1.02, "#2f7fa3", "#eef8fb", "2-4 °C", cls="dr"))
    for r in range(2):
        for i in range(4 - r):
            s.add(f'<path d="M{672 + i * 38 + r * 19} {508 - r * 20}c-6-17 3-21 17-21s23 4 18 21z" fill="#d9b075" stroke="#b58a4c" stroke-width="1.4"/>')
    s.add(s.person(640, 508, 1.05, "#e2703a", None), s.person(850, 508, 1.05, "#2f7fb5", None), s.tree(926, 500, .75))
    return s


def dairy():
    s = Scene().sky("hills", "grass")
    for i, h in enumerate((170, 170, 140)):
        s.tank(70 + i * 72, 438, 62, h, "#e9f1f4")
    s.add(line("M100 252v-20h220v90", "#9cc2cf", 7))
    pt = s.shed(300, 438, 440, 130, 86, 80, wall="#fbfdfd", band="#2f7fb5")
    s.on(pt, .04, .47, .12, .9, 11, 4).on(pt, .53, .96, .12, .9, 11, 4)
    s.add(put(396, 382, 1, '<path d="M-14 30v-34l8-12v-10h12v10l8 12v34z" fill="#fff" stroke="#b9cad0" stroke-width="2.4"/>', rect(-14, 2, 28, 16, "#2f7fb5")), text(520, 372, "MILK PLANT", "#2f7fb5", 21))
    s.windows(604, 344, 3, 30, 22, 12).door(640, 438, 60, 62, "#2f7fb5")
    s.inverter(782, 442, .95).wire("M782 448V470H600V442")
    cow = lambda x, y, k, flip=False: put(x, y, k, oval(34, 1, 40, 4, "#1f4a3a", 'opacity=".16"'), line("M12-20V0M22-20V0M48-20V0M58-20V0", "#5b4636", 6), rect(4, -46, 62, 30, "#fff", 13), '<path d="M14-46c8 0 14 4 13 12s-12 9-15 2 0-14 2-14zM42-34c6-8 18-6 17 3s-15 11-18 6 0-7 1-9z" fill="#4a3a30"/>', rect(62, -58, 24, 18, "#fff", 8), oval(83, -47, 7, 6, "#eab9a8"), circ(73, -52, 2, "#33251c"), line("M4-38c-8 6-8 14-6 22", "#4a3a30", 3), flip=flip)
    s.add(rect(0, 500, W, 5, "#8a6242"), line("".join(f"M{x} 492v26" for x in range(20, 960, 74)), "#a47a52", 6))
    s.add(cow(96, 566, 1.15), cow(300, 584, 1.25), cow(520, 560, 1.05, True), s.tanker(560, 584, 1.02, "#2f7fb5", label="MILK"), s.tree(884, 494, .9), s.tree(28, 496, .8))
    return s


def farm():
    s = Scene().sky("plain", "grass")
    for k in range(2):
        x = 60 + k * 230
        s.add(rect(x, 350, 200, 84, "#fbf3e4"), poly([(x - 12, 352), (x + 212, 352), (x + 178, 304), (x + 22, 304)], "#c4714f"), rect(x + 22, 380, 156, 26, "#e9d9bd"), line("".join(f"M{x + 22 + i * 13} 380v26" for i in range(13)), "#b79c70", 2))
        s.fan(x + 58, 330, 15).fan(x + 142, 330, 15)
    s.field(548, 456, 2, 2, 160, 48, 18, 60).inverter(522, 458, .95)
    s.wire("M520 464V480H280V438")
    hen = lambda x, y, k=1: put(x, y, k, '<path d="M0-4c0-14 12-14 18-8l8-10c8 2 6 12 2 18-6 9-28 12-28 0z" fill="#fff"/>', '<path d="M25-23c0-5 6-5 6-1z" fill="#e2574c"/><path d="M31-18l6 2-6 2z" fill="#f0a92b"/>', line("M12 3v6M19 3v6", "#f0a92b", 2.4), cls="wt")
    s.add(hen(90, 462), hen(150, 474, 1.1), hen(330, 466), hen(392, 478, 1.1))
    s.add(rect(0, 500, W, 100, "#a47a52"), rect(0, 496, W, 6, "#8a6242")).crops(530, 4, "#62b56a")
    s.add(put(470, 520, 1, rect(-20, -34, 40, 32, "#2f7fb5", 5), rect(18, -26, 40, 11, "#5d7068", 5), '<path d="M56-22c24 0 34 8 40 26" fill="none" stroke="#7cc8e8" stroke-width="7" stroke-linecap="round" class="fl" style="stroke-dasharray:9 7"/>'))
    s.add(s.tractor(640, 556, 1.12, "#3f9f6f", cls="dr"), s.person(236, 574, 1.15, "#e8a23a", None), s.tree(940, 452, .75), s.tree(24, 448, .8))
    return s


def warehouse():
    s = Scene().sky("city", "yard")
    pt = s.shed(40, 420, 740, 116, 130, 104, band="#0f7a57")
    for i in range(4):
        s.on(pt, .03 + i * .242, .235 + i * .242, .08, .92, 9, 5)
    for i in range(6):
        x = 78 + i * 112
        s.add(rect(x - 6, 344, 72, 8, "#0f7a57", 2)).door(x, 420, 60, 60, "#dbe5df", 24 if i in (1, 4) else 0)
        s.add(text(x + 30, 338, str(i + 1), "#7d938a", 14))
    s.add(rect(0, 420, W, 14, "#c7d5cd"))
    s.add(put(116, 470, .92, "", s.truck(0, 0, 1, "#2f5f8f", "#fff", "CARGO", flip=False)), put(466, 470, .92, "", s.truck(0, 0, 1, "#c4452f", "#fff", "EXPRESS")))
    s.inverter(878, 428, 1).wire("M876 434V500H740", "#6ee7b7")
    s.add(rect(700, 444, 30, 58, "#0f7a57", 6), rect(706, 452, 18, 14, "#dff7ec", 2), '<path d="M717 470l-7 11h6l-3 10 9-13h-6z" fill="#fbbf24"/>')
    s.add(s.truck(752, 520, .98, "#10b981", "#fff", "EV"), line("M730 486c14 0 10 26 24 26", "#33483f", 4))
    s.road(534, 50).add(s.truck(60, 570, .98, "#7a4fb0", "#fff", cls="dr"), s.forklift(330, 516, 1.15, "#f0a92b", "#d4a36a", cls="mv"), s.person(640, 516, 1.05, "#e2703a"))
    return s


def office():
    s = Scene().sky("city", "yard")
    pt = s.block(110, 436, 190, 282, 52, 40, 5, 8, "#eef5f6", "#8fcbe0")
    s.tilted(pt, 3, 2, 50, 22, 10, .04, .92, .14, .62)
    pt2 = s.block(360, 436, 380, 150, 76, 62, 6, 2, "#fdf6ee", "#bfe3ee", win=(46, 38))
    s.tilted(pt2, 5, 2, 56, 25, 12, .02, .74, .12, .6)
    for i in range(2):
        x, y = pt2(.82, .12 + i * .42)
        s.add(rect(x - 6, y - 34, 60, 34, "#dfe7e3", 3)).fan(x + 24, y - 17, 12)
    s.sign(550, 312, "SHOPPING MALL", "#d4537e", 18)
    s.add(rect(500, 382, 104, 54, "#7ec4dc", 3), line("M552 382v54", "#fff", 4), "".join(rect(376 + i * 62, 396, 40, 40, "#cfe9f1", 2) for i in range(2)), "".join(rect(620 + i * 58, 396, 40, 40, "#cfe9f1", 2) for i in range(2)))
    s.add(rect(170, 388, 66, 48, "#2f6f8a", 3), line("M203 388v48", "#eef5f6", 3))
    s.inverter(332, 440, .85)
    s.carport(560, 524, 330, 3, ("#2f7fb5", "#c2d0d3", "#e2574c"), 62).wire("M548 528H520V468H440V440")
    s.road(540, 46).add(s.car(180, 576, .95, "#f3b63f", cls="dr"), s.person(300, 512, 1.05, "#2f5f8f", None), s.person(338, 512, 1.05, "#d4537e", None), s.person(420, 514, 1.05, "#48a677", None), s.tree(72, 500, .9))
    return s


def hotel():
    s = Scene().sky("mount", "grass")
    pt = s.block(230, 432, 440, 220, 66, 52, 9, 5, "#fff7ea", "#a9d9e8", win=(26, 24))
    s.add("".join(rect(242 + i * 48.6, 262 + j * 41, 34, 9, "#d9a066", 2) for i in range(9) for j in range(5) if not (j == 4 and 3 <= i <= 5)))
    s.tilted(pt, 7, 2, 52, 24, 11, .02, .97, .12, .62)
    s.sign(450, 236, "HOTEL", "#b5532f", 22)
    s.add(rect(392, 372, 116, 60, "#7a4a32", 4), rect(404, 382, 42, 50, "#ffe3a8", 2), rect(454, 382, 42, 50, "#ffe3a8", 2), poly([(376, 374), (524, 374), (508, 356), (392, 356)], "#b5532f"))
    s.add(line("M738 432v-70M880 432v-70M760 412v-70M902 412v-70", "#a9744a", 8))
    s.add(s.panel((724, 364), (892, 364), (922, 326), (754, 326), 7, 2), rect(768, 408, 60, 6, "#c98d5a", 3), line("M778 414v16M818 414v16", "#8a5a36", 4), s.person(852, 432, 1, "#d4537e", None))
    s.add(oval(420, 528, 250, 40, "#e9f3ee"), oval(420, 526, 232, 33, "#66c4e2"), line("M260 520h70M380 534h90M500 516h70", "#c9eef8", 5, 'class="wt"'), rect(196, 508, 64, 8, "#f3b63f", 4, 'transform="rotate(-10 228 512)"'), rect(608, 516, 64, 8, "#e2574c", 4, 'transform="rotate(8 640 520)"'))
    s.add(s.palm(120, 480, 1.35), s.palm(760, 540, 1.3), s.palm(176, 446, 1), s.tree(912, 512, .9), s.tree(40, 500, .85))
    s.inverter(696, 446, .85).wire("M694 452V470H600V440")
    s.add(s.car(800, 590, .95, "#e2574c"), rect(0, 584, W, 16, "#8bcaa4", 0, 'opacity=".5"'))
    return s


def pump():
    s = Scene().sky("plain", "yard")
    s.add(line("M250 440V262M290 440V262M560 440V262M600 440V262", "#dbe5df", 15), rect(176, 226, 500, 40, "#0f7a57", 5), rect(176, 252, 500, 7, "#fbbf24"), text(426, 247, "FUEL STATION", "#fff", 18))
    s.add(s.panel((180, 226), (672, 226), (712, 172), (220, 172), 19, 3))
    for x in (300, 520):
        s.add(rect(x - 30, 432, 60, 10, "#9fb3ab", 3), rect(x - 20, 358, 40, 76, "#fff", 6, 'stroke="#b9cac2" stroke-width="2.4"'), rect(x - 13, 366, 26, 18, "#0c3550", 2), rect(x - 20, 396, 40, 12, "#e2574c"), line(f"M{x + 20} 380c16 4 10 34 6 40", "#33483f", 4))
    s.add(s.car(328, 474, 1.15, "#2f7fb5"))
    pt = s.block(740, 432, 150, 92, 46, 36, 3, 1, "#fdf6ee", "#bfe3ee", win=(34, 34))
    s.tilted(pt, 2, 2, 54, 22, 10, .02, .9, .14, .6)
    s.add(rect(740, 340, 150, 20, "#e2574c"), text(815, 355, "SHOP", "#fff", 14))
    s.add(line("M60 440V250", "#9fb3ab", 6), line("M86 440V270", "#9fb3ab", 6), circ(60, 246, 6, "#e2574c"), circ(86, 266, 6, "#e2574c"), line("M100 300H172", "#e2574c", 2.6, 'stroke-dasharray="7 6"'), text(136, 292, "4 m", "#c4452f", 15))
    s.add(rect(0, 484, W, 6, "#c7d5cd"))
    s.add(rect(690, 456, 32, 62, "#10b981", 7), rect(697, 464, 18, 15, "#dff7ec", 2), '<path d="M708 484l-8 12h6l-3 11 10-14h-6z" fill="#fff"/>', s.car(742, 520, 1.12, "#f2c25b"), line("M722 496c18 0 14 6 26 6", "#33483f", 4))
    s.inverter(646, 440, .75).wire("M646 446V476H688", "#6ee7b7")
    s.road(534, 50).add(s.truck(90, 570, .98, "#c98208", "#fff", cls="dr"), s.person(470, 480, 1.05, "#0f7a57", "#fbbf24"))
    return s


def datacentre():
    s = Scene().sky("city", "yard")
    pt = s.block(110, 436, 560, 168, 84, 70, 1, 1, "#e9f0f2", "#e9f0f2", win=(1, 1))
    s.tilted(pt, 7, 2, 58, 27, 12, .02, .74, .1, .58)
    for i in range(4):
        x, y = pt(.79 + (i % 2) * .1, .12 + (i // 2) * .42)
        s.add(rect(x - 6, y - 30, 48, 30, "#cfdad4", 3)).fan(x + 18, y - 15, 10)
    s.add(rect(140, 300, 370, 120, "#0c2a3a", 5))
    for i in range(9):
        x = 152 + i * 39
        s.add(rect(x, 310, 31, 100, "#1b4257", 3), "".join(rect(x + 4, 316 + j * 13, 23, 7, "#2a5b74", 1.5) for j in range(7)))
        s.add("".join(circ(x + 8 + (j % 3) * 6, 319.5 + j * 13, 1.9, ("#6ee7b7", "#fbbf24", "#7cc8e8")[(i + j) % 3], f'class="bl" style="animation-delay:-{(i * 3 + j) % 7 * .4:.1f}s"') for j in range(7)))
    s.add(rect(544, 356, 76, 80, "#2f6f8a", 3), line("M582 356v80", "#e9f0f2", 3), text(582, 336, "DATA CENTRE", "#33596a", 14))
    s.generator(770, 440, .82)
    s.add(line("M862 436L884 210 906 436M868 376h32M872 330h24M876 290h16M880 250h8", "#8fa39b", 5), line("M884 210v-26", "#8fa39b", 5), circ(884, 180, 5, "#e2574c", 'class="bl"'), rect(866, 214, 10, 34, "#fff", 2), rect(892, 214, 10, 34, "#fff", 2))
    s.inverter(716, 442, .92).carport(120, 526, 400, 4, ("#c2d0d3", "#2f7fb5", "#33483f", "#48a677"), 62)
    s.wire("M716 448V474H582V442").add(s.person(610, 516, 1.05, "#2f5f8f", None), s.person(642, 516, 1.05, "#e2703a"), s.tree(790, 540, .8), s.tree(880, 556, .9), s.tree(50, 520, .8))
    return s


def housing():
    s = Scene().sky("city", "grass")
    for i, (x, h, c) in enumerate(((90, 262, "#fdf0e2"), (350, 300, "#eef6f3"), (610, 248, "#fbf3df"))):
        pt = s.block(x, 436, 178, h, 50, 40, 4, 7 if h > 280 else 6, c, "#a9d6e4")
        r = 7 if h > 280 else 6
        gy = (h - 14) / r
        s.add("".join(rect(x + 7 + k * 44.5, 436 - h + 12 + gy * j + gy * .5, 32, 7, ("#d9a066", "#7fb89c", "#c98d5a")[i], 1.5) for k in range(4) for j in range(r)))
        s.add(rect(x + 70, 398, 40, 38, "#7a5a43", 3))
        up = lambda u, v, pt=pt: (pt(u, v)[0], pt(u, v)[1] - 30)
        s.add(line("".join(f"M{f(pt(t, v)[0])} {f(pt(t, v)[1])}v-30" for t in (.03, .36, .68) for v in (.1, .85)), "#7d938a", 4)).on(up, 0, .72, .06, .94, 6, 3)
        q = pt(.8, .35)
        s.add(rect(q[0], q[1] - 34, 38, 34, "#33483f", 5), rect(q[0] + 4, q[1] - 38, 30, 6, "#4b5f57", 3))
    s.inverter(580, 442, .85).wire("M578 448V466H440V440")
    s.add(oval(480, 556, 520, 60, "#8bcaa4"), line("M80 560c200-40 560-40 800 0", "#e9ddc3", 18))
    s.add(line("M640 540l22-58 22 58M720 540l22-58 22 58M662 482h80", "#e2574c", 6), f'<g class="sw" style="transform-origin:50% 0">{line("M690 482v36M714 482v36", "#5d7068", 3)}{rect(684, 516, 36, 6, "#f3b63f", 2)}</g>')
    s.add(s.person(250, 548, 1.05, "#d4537e", None), s.person(276, 550, .72, "#f3b63f", None), s.person(420, 536, 1.02, "#2f7fb5", None), s.tree(58, 512, .95), s.tree(330, 500, .8), s.tree(868, 520, 1), s.tree(806, 486, .75), s.car(500, 590, .9, "#2f7fb5"), s.car(120, 594, .9, "#e2574c"))
    return s


def hospital():
    s = Scene().sky("city", "grass")
    pt = s.block(120, 434, 330, 230, 62, 48, 7, 5, "#fdfefd", "#a9dbe9")
    s.tilted(pt, 5, 2, 54, 25, 12, .03, .95, .12, .62)
    pt2 = s.block(450, 434, 230, 140, 62, 48, 5, 3, "#f1f8f5", "#a9dbe9")
    s.tilted(pt2, 3, 2, 56, 24, 12, .04, .94, .12, .62)
    s.add(rect(252, 218, 66, 40, "#0f7a57", 6), text(285, 247, "H", "#fff", 30), rect(236, 380, 100, 54, "#0f7a57", 4), rect(246, 388, 36, 46, "#d8f3e8", 2), rect(290, 388, 36, 46, "#d8f3e8", 2), text(286, 374, "EMERGENCY", "#c4452f", 14))
    s.add(rect(786, 300, 46, 118, "#fff", 22, 'stroke="#b9cad0" stroke-width="2.6"'), text(809, 366, "O2", "#2f7fb5", 19), line("M794 418v18M824 418v18", "#7d938a", 6), line("".join(f"M{x} 398v38" for x in range(762, 866, 15)) + "M756 408h108M756 424h108", "#e8a23a", 3))
    s.generator(882, 440, .66)
    s.carport(520, 524, 330, 3, ("#c2d0d3", "#2f7fb5", "#48a677"), 62).inverter(494, 524, .85).wire("M492 530H470V474H380V440")
    s.road(540, 46)
    amb = put(140, 576, 1.02, oval(60, 1, 64, 5, "#1f4a3a", 'opacity=".18"'), '<path d="M2-12v-50c0-5 3-8 8-8h68c14 0 20 8 27 24l12 5c4 2 5 6 5 12v17z" fill="#fff" stroke="#b9cad0" stroke-width="2"/>', rect(2, -36, 118, 8, "#0f7a57"), '<path d="M84-62c8 0 13 6 18 16H84z" fill="#cfeaf3"/>', text(42, -44, "AMBULANCE", "#0f7a57", 10), rect(52, -77, 18, 8, "#3b82f6", 3, 'class="bl" style="animation-duration:.9s"'), s.wheel(30, -10, 11), s.wheel(94, -10, 11), cls="dr")
    s.add(amb, s.person(400, 512, 1.05, "#fff", None), s.person(432, 512, 1.05, "#5fb8c9", "#5fb8c9"), s.tree(66, 500, .9), s.tree(26, 476, .7))
    return s


def school():
    s = Scene().sky("hills", "grass")
    pt = s.block(110, 432, 250, 128, 58, 46, 6, 2, "#fff4dc", "#a9d9e8")
    s.tilted(pt, 4, 2, 54, 24, 11, .02, .96, .12, .62)
    pt2 = s.block(540, 432, 270, 128, 58, 46, 6, 2, "#fff4dc", "#a9d9e8")
    s.tilted(pt2, 4, 2, 58, 24, 11, .02, .96, .12, .62)
    s.add(rect(372, 236, 168, 196, "#fbe6bd"), poly([(360, 238), (456, 180), (552, 238)], "#c4714f"), circ(456, 276, 24, "#fff", 'stroke="#c4714f" stroke-width="5"'), line("M456 276v-15M456 276l10 7", "#33483f", 4), text(456, 336, "SCHOOL", "#a3522f", 22))
    s.add(rect(420, 372, 72, 60, "#8a4a2f", 3), line("M456 372v60", "#fbe6bd", 3), rect(384, 350, 28, 32, "#a9d9e8", 2), rect(500, 350, 28, 32, "#a9d9e8", 2))
    s.inverter(510, 436, .72).wire("M560 440V460H470V438")
    s.add(oval(340, 548, 300, 46, "#c9e8b8"), line("M200 566v-44h96v44M200 522l96 44M200 566l96-44", "#fff", 3), circ(390, 560, 8, "#e2574c", 'class="bb"'))
    kid = lambda x, y, c, h=None, cl="": s.person(x, y, .86, c, h, rect(-14, -40, 7, 17, "#2f7fb5", 3), cl)
    s.add(kid(360, 560, "#f3b63f", None, "bb"), kid(430, 566, "#fff"), kid(470, 552, "#fff"), kid(500, 560, "#d4537e"), s.bus(640, 584, 1.05, "#f5b52e", "SCHOOL BUS", cls="dr"), s.tree(60, 500, 1), s.tree(884, 494, 1), s.tree(930, 520, .85), s.tree(148, 516, .7))
    return s


def government():
    s = Scene().sky("city", "grass")
    pt = s.block(100, 430, 560, 150, 70, 54, 12, 2, "#fbf4e6", "#b9dbe2", win=(24, 34))
    s.tilted(pt, 4, 2, 52, 24, 11, .02, .36, .12, .62).tilted(pt, 4, 2, 52, 24, 11, .66, 1, .12, .62)
    s.add(rect(296, 270, 168, 160, "#fffaf0"), poly([(284, 272), (380, 214), (476, 272)], "#efe1c4"), poly([(312, 266), (380, 226), (448, 266)], "#fffaf0"), "".join(rect(308 + i * 34, 282, 14, 134, "#e6d6b4", 3) for i in range(5)), rect(286, 416, 188, 14, "#e6d6b4"), rect(362, 352, 36, 64, "#7a5a43", 2))
    s.sign(380, 266, "PUBLIC OFFICE", "#5a6b3a", 11)
    s.field(690, 474, 1, 2, 180, 52, 16, 58).inverter(676, 476, .85).wire("M672 482V496H420V436")
    s.add(rect(0, 520, W, 50, "#61736c"), rect(0, 515, W, 5, "#eef3f0"), rect(470, 476, 48, 56, "#f3ead6", 3), poly([(462, 478), (526, 478), (514, 460), (474, 460)], "#5a6b3a"), rect(478, 488, 32, 18, GLASS, 2), text(494, 526, "GATE", "#33483f", 11), put(526, 528, 1, f'<g class="sw" style="transform-origin:0 50%;animation-duration:7s">{rect(0, -5, 160, 9, "#fff", 3)}{"".join(rect(12 + i * 34, -5, 17, 9, "#e2574c") for i in range(5))}</g>'))
    jeep = put(150, 562, 1.05, oval(50, 1, 56, 5, "#1f4a3a", 'opacity=".18"'), rect(4, -38, 92, 26, "#5a6b3a", 5), rect(14, -62, 50, 26, "#4a5930", 4), rect(20, -57, 18, 17, "#dff1f8", 2), rect(42, -57, 18, 17, "#dff1f8", 2), rect(88, -30, 10, 8, "#fbbf24", 2), s.wheel(24, -10, 12), s.wheel(78, -10, 12), cls="dr")
    s.add(jeep, s.person(440, 506, 1.08, "#5a6b3a", "#3f4c26"), s.person(600, 508, 1.05, "#fff", None), s.tree(52, 498, .95), s.tree(936, 500, .75), s.tree(260, 502, .7))
    return s


def transport():
    s = Scene().sky("sea", "grass")
    pt = s.shed(210, 424, 330, 74, 84, 60, wall="#eef5f7", band="#2f7fb5")
    s.on(pt, .04, .47, .12, .9, 9, 3).on(pt, .53, .96, .12, .9, 9, 3)
    s.add("".join(rect(224 + i * 44, 362, 36, 32, "#9fd3e6", 2) for i in range(7)), text(372, 418, "TERMINAL", "#fff", 12))
    s.add(poly([(110, 424), (118, 290), (142, 290), (150, 424)], "#dfe9ec"), poly([(98, 262), (162, 262), (152, 292), (108, 292)], "#5fa9c4"), rect(94, 254, 72, 9, "#33596a", 3), line("M130 254v-26", "#33596a", 4), circ(130, 226, 4, "#e2574c", 'class="bl"'))
    plane = '<path d="M0 0c40-14 120-20 176-18 16 0 26 6 26 12s-10 11-26 11H40z" fill="#fff" stroke="#b9cad0" stroke-width="2"/><path d="M6-2L-14-40h20l30 32z" fill="#0f7a57"/><path d="M84 0L50 34h22l56-32z" fill="#dbe7ec" stroke="#b9cad0" stroke-width="2"/><path d="M96-16L78-36h14l34 20z" fill="#cfdde3"/>' + "".join(circ(70 + i * 16, -9, 3, "#5fa9c4") for i in range(6))
    s.add(put(420, 190, .98, f'<g transform="rotate(-11)">{plane}</g>', cls="bb"))
    s.add(line("M700 424V250M790 424V250M690 252H940M712 252L760 216 940 252M700 330h90M700 424l90-94M790 424l-90-94", "#e2703a", 8), f'<g class="bb">{line("M872 252v60", "#33483f", 3)}{rect(842, 312, 62, 30, "#2f7fb5", 2)}</g>')
    s.add("".join(rect(810 + (i % 2) * 62, 396 - (i // 2) * 30, 58, 27, c, 2) for i, c in enumerate(("#48a677", "#f3b63f", "#e2574c"))))
    s.field(230, 494, 2, 1, 200, 50, 18).inverter(676, 494, .85).wire("M678 500H696V430H548")
    s.add(rect(0, 566, W, 34, "#b9a98a"), line("M0 574H960M0 588H960", "#6b7f77", 4), line("".join(f"M{x} 568v24" for x in range(10, 960, 26)), "#8a6f4e", 5), line("M0 508H960", "#5d7068", 2.4), line("".join(f"M{x} 574V500h26" for x in (40, 360, 680)), "#7d938a", 5))
    coach = lambda x: rect(x, 524, 142, 46, "#2f5f8f", 6) + rect(x, 552, 142, 6, "#fbbf24") + "".join(rect(x + 12 + i * 25, 532, 18, 14, "#dff1f8", 2) for i in range(5)) + s.wheel(x + 28, 572, 8) + s.wheel(x + 114, 572, 8)
    s.add(f'<g class="dr">{coach(90)}{coach(236)}<path d="M382 570v-46h84c20 0 32 20 36 46z" fill="#0f7a57"/>{rect(394, 532, 26, 16, "#dff1f8", 2)}<path d="M446 532h14c10 2 17 10 20 18h-34z" fill="#dff1f8"/>{line("M420 524l-10-10 12-6", "#33483f", 3)}{s.wheel(408, 572, 8)}{s.wheel(470, 572, 8)}</g>')
    return s


def temple():
    s = Scene().sky("hills", "grass")
    s.add(rect(112, 408, 250, 26, "#e6c79c"), rect(130, 330, 214, 80, "#f6dfb9"), "".join(rect(146 + i * 40, 344, 16, 66, "#e6c08b", 3) for i in range(5)), rect(216, 358, 42, 52, "#7a4a32", 4))
    s.add('<path d="M158 332c4-80 34-150 79-186 45 36 75 106 79 186z" fill="#f2cf9b"/>', '<path d="M190 332c2-74 20-136 47-172 27 36 45 98 47 172z" fill="#e9bd80"/>', line("M168 296h138M178 262h118M192 228h90M208 196h58", "#d9a562", 5), circ(237, 142, 11, "#d98a2b"), rect(233, 112, 8, 24, "#d98a2b", 3))
    s.add(line("M237 114V82", "#8a6242", 3), f'<g class="sw" style="transform-origin:0 50%;animation-duration:2.4s"><path d="M238 82l34 9-34 11z" fill="#f97316"/></g>')
    pt = s.block(470, 432, 330, 118, 70, 58, 8, 1, "#fff6e4", "#cfe3da", win=(26, 34))
    s.tilted(pt, 5, 2, 58, 25, 12, .02, .96, .12, .62)
    s.add(rect(600, 372, 60, 60, "#b5653c", 3), text(634, 336, "DINING HALL", "#a3522f", 17)).puffs(818, 330, 3)
    s.add(rect(806, 346, 14, 34, "#b98a6a"))
    s.inverter(446, 438, .85).wire("M446 444V466H560V438")
    s.add(oval(420, 548, 430, 50, "#e9ddc3"), "".join(put(330 + i * 60, 520 + (i % 2) * 10, 1, '<path d="M-9 0h18l-4 8H-5z" fill="#b5653c"/>', '<path class="bl" d="M0-13c5 6 4 12 0 12s-5-6 0-12z" fill="#f59e0b"/>') for i in range(6)))
    for x, y, c in ((180, 556, "#e2574c"), (216, 562, "#fff"), (420, 572, "#d4537e"), (470, 566, "#f3b63f"), (640, 560, "#fff"), (690, 566, "#8a63c4")):
        s.add(s.person(x, y, 1.05, c, None))
    s.add(s.tree(56, 500, 1), s.tree(896, 500, 1.05), s.tree(396, 438, .6))
    return s


def water():
    s = Scene().sky("plain", "grass")
    s.add(line("M118 434L138 270M222 434L202 270M170 434V270M124 390h92M130 334h80", "#9fb3ab", 9), '<path d="M96 196h148v46c0 22-30 34-74 34s-74-12-74-34z" fill="#8fcbe0"/>', oval(170, 196, 74, 15, "#b9e0ec"), rect(96, 214, 148, 10, "#5fa9c4"), text(170, 252, "WATER", "#1f5f7a", 18))
    pt = s.block(286, 434, 170, 92, 48, 40, 4, 1, "#f1f7f5", "#a9d9e8", win=(24, 28))
    s.tilted(pt, 3, 2, 46, 20, 10, .02, .96, .12, .62)
    s.add(rect(286, 420, 170, 14, "#2f7fb5"), text(371, 380, "PUMP HOUSE", "#2f5f7a", 13))
    for x, y in ((590, 420), (800, 420)):
        s.add(oval(x, y + 6, 96, 27, "#b9c9c2"), oval(x, y, 96, 27, "#dfe8e4"), oval(x, y, 84, 21, "#7cc8e8"), oval(x, y, 48, 12, "none", 'stroke="#c9eef8" stroke-width="3"'), f'<g transform="translate({x} {y}) scale(1 .25)"><g class="sp" style="animation-duration:14s">{circ(0, 0, 80, "none")}{rect(-80, -6, 160, 12, "#5d7068")}</g></g>', circ(x, y - 2, 7, "#33483f"))
    s.field(36, 524, 2, 1, 180, 52, 18)
    s.add('<path d="M520 474c90-22 380-20 440 0v94c-120 22-380 20-450-6-30-20-30-66 10-88z" fill="#7cc8e8"/>', line("M540 548h60M880 480h60M640 560h90", "#d6f1fa", 4, 'class="wt"'))
    for r in range(2):
        for i in range(2):
            x, y = 590 + i * 164 - r * 14, 520 + r * 38
            s.add(f'<g>{rect(x - 6, y - 2, 152, 9, "#f3b63f", 4)}{s.panel((x, y), (x + 134, y), (x + 154, y - 26), (x + 20, y - 26), 6, 2)}</g>')
    s.inverter(490, 446, .85).wire("M490 452V508H572")
    s.add(line("M288 428H170V278", "#2f7fb5", 12), line("M288 428H170V278", "#9fdcf2", 5, 'class="fl" style="stroke-dasharray:12 10"'), s.person(476, 566, 1.08, "#e2703a"), s.tree(40, 446, .7), s.tree(924, 444, .7))
    s.add(rect(0, 584, W, 16, "#8bcaa4"))
    return s


def developers():
    s = Scene().sky("plain", "soil")
    s.pylon(892, 424, 1).pylon(800, 412, .72)
    s.add(line("M866 276C700 300 780 302 776 306M918 276h42", "#7b938a", 2.4), rect(700, 372, 118, 54, "#e3ebe7", 3), rect(712, 386, 30, 40, "#7d938a", 2), rect(752, 386, 52, 26, "#5d7068", 3), circ(764, 399, 4, "#6ee7b7", 'class="bl"'), line("M780 372v-24M800 372v-24M760 372v-24", "#b98a5a", 5))
    s.field(60, 500, 3, 4, 178, 50, 16, 54, .84, 8)
    s.inverter(690, 440, .95).wire("M640 500H690V446").wire("M700 432h12", "#6ee7b7")
    s.add(rect(0, 520, W, 80, "#d3bb8c"))
    s.add(line("".join(f"M{x} 560v-30" for x in range(420, 800, 58)), "#8b9f96", 9), line("".join(f"M{x} 596v-34" for x in range(380, 800, 66)), "#8b9f96", 10))
    s.add(put(868, 592, 1.1, rect(-54, -22, 90, 20, "#33483f", 10), "".join(circ(-42 + i * 17, -12, 6, "#7d938a") for i in range(5)), rect(-46, -56, 52, 34, "#f0a92b", 5), rect(-40, -51, 24, 18, "#dff1f8", 2), rect(34, -134, 10, 132, "#d98f17"), f'<g class="up">{rect(28, -122, 22, 28, "#33483f", 3)}</g>', rect(36, -84, 6, 82, "#9fb3ab")))
    s.add(s.person(236, 586, 1.15, "#e2703a", "#fff"), s.person(268, 590, 1.15, "#5a6b3a", "#f5b52e"), s.truck(44, 594, .92, "#0f7a57", "#e8d6ae"), line("M360 520L960 520", "#c09c62", 3, 'stroke-dasharray="8 8"'))
    return s


# key: (file name without .svg, what the drawing shows, function, pins 1 to 4)
SCENES = {
    "tea-estates": ("solar-plant-at-tea-estate-assam", "A tea factory with a ground-mounted solar plant beside it, tea bushes, shade trees and pluckers at work", tea, [(690, 372), (206, 352), (548, 520), (430, 408)]),
    "steel-plants": ("rooftop-solar-on-steel-plant", "A steel plant with solar modules across its shed roof, a furnace bay, stacks and bundles of bar", steel, [(490, 246), (344, 384), (122, 250), (752, 408)]),
    "cement-ceramics-glass": ("ground-mounted-solar-at-cement-plant", "A cement works with kiln and silos, and rows of ground-mounted solar on the land beside it", cement, [(640, 478), (390, 376), (598, 214), (884, 300)]),
    "mines-minerals": ("solar-plant-on-reclaimed-mine-land", "Rows of solar modules on reclaimed land beside an open-cast mine with an excavator and a dump truck", mines, [(690, 420), (188, 494), (300, 350), (474, 470)]),
    "textile-mills": ("rooftop-solar-on-textile-mill-sawtooth-roof", "A textile mill with solar modules on its saw-tooth roof, and cones of yarn in front", textile, [(330, 238), (250, 344), (668, 262), (652, 428)]),
    "automotive-tyre-plants": ("solar-carport-and-rooftop-at-car-factory", "A car factory with solar on its roof, an assembly line inside and solar canopies over the parking", auto, [(392, 226), (268, 366), (300, 428), (528, 484)]),
    "engineering-electronics": ("rooftop-solar-on-engineering-and-cable-factory", "An engineering works with a solar roof, a gantry crane and drums of cable", engineering, [(350, 244), (222, 380), (770, 292), (556, 440)]),
    "plastics-rubber": ("rooftop-solar-on-plastics-factory", "A plastics factory with a solar roof, silos of granules and a moulding machine", plastics, [(570, 250), (440, 388), (166, 300), (826, 398)]),
    "plywood-wood-panels": ("rooftop-solar-on-plywood-factory", "A plywood factory with a solar roof, a wood-fired boiler, logs and stacks of board", plywood, [(490, 254), (508, 392), (106, 316), (746, 398)]),
    "pharma-chemicals": ("rooftop-solar-on-pharmaceutical-plant", "A medicine factory with solar on its flat roof beside air-handling units, and steel process tanks", pharma, [(280, 222), (520, 214), (724, 300), (588, 398)]),
    "paper-printing-packaging": ("rooftop-solar-on-paper-and-packaging-plant", "A paper and packaging plant with a solar roof, paper reels turning and boxes on a conveyor", paper, [(440, 252), (286, 392), (868, 300), (812, 398)]),
    "msme-factories": ("rooftop-solar-on-small-msme-factory", "A small workshop with solar on its sheet roof between two neighbours, and a delivery van", msme, [(470, 262), (362, 414), (250, 380), (652, 402)]),
    "food-beverage-fmcg": ("rooftop-solar-on-food-processing-plant", "A food plant with a solar roof, bottles and cans on a filling line, and boxes ready for the truck", food, [(560, 250), (452, 384), (126, 366), (824, 398)]),
    "rice-flour-oil-sugar-mills": ("rooftop-solar-on-rice-mill", "A rice mill with a solar roof, grain silos and sacks, behind a field of ripe paddy", mills, [(590, 252), (554, 396), (185, 330), (864, 300)]),
    "cold-storage": ("solar-panels-on-cold-storage-roof", "A cold store with solar on a steel frame above its insulated roof, condenser fans and a refrigerated truck", cold, [(440, 180), (818, 392), (150, 300), (94, 408)]),
    "dairies": ("rooftop-solar-on-dairy-plant", "A dairy with a solar roof, steel milk silos, a milk tanker and cows in the field", dairy, [(560, 262), (140, 340), (420, 420), (782, 400)]),
    "farms-agriculture": ("solar-panels-at-poultry-farm", "Poultry sheds with ventilation fans, ground-mounted solar beside them, a pump and a tractor in the field", farm, [(680, 402), (202, 330), (470, 494), (522, 416)]),
    "warehouses-logistics": ("rooftop-solar-on-warehouse", "A long warehouse with solar across its roof, trucks at the docks and an electric truck charging", warehouse, [(470, 256), (420, 392), (715, 470), (878, 384)]),
    "offices-malls-retail": ("rooftop-solar-on-office-and-shopping-mall", "An office tower and a shopping mall with solar on their flat roofs, chillers, and a solar canopy over the parking", office, [(520, 232), (720, 220), (730, 440), (205, 270)]),
    "hotels-resorts": ("rooftop-solar-on-hotel-and-resort", "A hotel with solar on its roof and on a pergola by the pool, palm trees and hills behind", hotel, [(470, 178), (820, 344), (420, 524), (696, 404)]),
    "petrol-pumps-ev-charging": ("solar-canopy-at-petrol-pump-with-ev-charger", "A fuel station with solar on the canopy and the shop roof, vent pipes kept at a distance and a car at an EV charger", pump, [(446, 200), (72, 330), (706, 482), (815, 318)]),
    "data-centres-telecom": ("rooftop-solar-on-data-centre", "A data centre with solar on its flat roof and over its car park, servers behind glass, chillers and a telecom tower", datacentre, [(330, 224), (330, 360), (806, 416), (320, 444)]),
    "housing-societies": ("rooftop-solar-on-apartment-building-housing-society", "Three apartment blocks with solar on raised frames above their terraces, a playground and trees", housing, [(440, 94), (520, 128), (440, 418), (580, 408)]),
    "hospitals": ("rooftop-solar-on-hospital", "A hospital with solar on its flat roofs and over the car park, an oxygen tank inside a fence, and an ambulance", hospital, [(290, 176), (240, 320), (809, 336), (914, 414)]),
    "schools-universities": ("rooftop-solar-on-school-building", "A school with solar on both wings, children in the playground and a school bus", school, [(240, 284), (700, 366), (340, 542), (510, 408)]),
    "government-psu-defence": ("rooftop-solar-on-government-building", "A public office with solar on its flat roof and on campus land, a gate with a barrier and a green jeep", government, [(210, 252), (380, 340), (520, 494), (790, 436)]),
    "airports-railways-ports": ("solar-at-airport-railway-and-port", "An airport terminal with a solar roof, low solar rows on buffer land, an electric train and a port crane", transport, [(400, 322), (350, 474), (520, 178), (680, 548)]),
    "temples-trusts": ("rooftop-solar-on-temple-dining-hall", "A temple left as it is, and solar on the flat roof of the dining hall next to it", temple, [(640, 286), (237, 240), (630, 402), (446, 398)]),
    "water-utilities": ("floating-solar-at-water-works", "A water works with an overhead tank, settling tanks, a pump house, solar on the land and floating solar on the pond", water, [(160, 490), (371, 404), (700, 520), (170, 226)]),
    "developers-utility-scale": ("solar-pile-driving-and-module-installation", "A large solar plant under construction: finished rows, driven piles, a piling rig and the substation behind", developers, [(330, 420), (906, 500), (758, 400), (252, 540)]),
}


def files():
    """{path under the site root: svg text}"""
    out = {f"assets/scenes/{name}.svg": fn().svg(alt) for name, alt, fn, _ in SCENES.values()}
    out["assets/scenes/footer-day.svg"], out["assets/scenes/footer-night.svg"] = footer_scene(), footer_scene(night=True)
    return out


def write(root):
    """Write the drawings that changed. Returns the drawings in the folder that this file no longer makes, for the build to report."""
    folder = os.path.join(root, "assets", "scenes")
    os.makedirs(folder, exist_ok=True)
    want = files()
    for rel, svg in want.items():
        p = os.path.join(root, rel)
        if not os.path.isfile(p) or open(p, encoding="utf8").read() != svg:
            open(p, "w", encoding="utf8").write(svg)
    return [f"assets/scenes/{n}" for n in sorted(os.listdir(folder)) if n.endswith(".svg") and f"assets/scenes/{n}" not in want]


if __name__ == "__main__":
    write(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for rel, svg in files().items():
        print(f"{len(svg) / 1024:5.1f} KB  {rel}", "BAD NUMBER" if re.search(r"nan|--\d", svg) else "")
