import cairocffi as cairo, math, random

W, H = 1124, 440
S = 2
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W*S, H*S)
c = cairo.Context(surf); c.scale(S, S)
random.seed(3)

SANS = "DejaVu Sans Condensed"; SERIF = "DejaVu Serif"

def rr(x, y, w, h, r):
    c.new_sub_path()
    c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi)
    c.close_path()

def text(s, x, y, size, rgb, font=SANS, bold=True, align="c", spacing=0):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    widths = [c.text_extents(ch)[4] for ch in s]
    tw = sum(widths) + spacing*(len(s)-1)
    sx = x - tw/2 if align == "c" else (x - tw if align == "r" else x)
    for ch, w in zip(s, widths):
        # engraved: dark shadow below, light above
        c.set_source_rgba(1, 1, 1, 0.35); c.move_to(sx, y+0.8); c.show_text(ch)
        c.set_source_rgb(*rgb); c.move_to(sx, y); c.show_text(ch)
        sx += w + spacing

def screw(x, y, r=7, ang=0.6):
    g = cairo.RadialGradient(x-2, y-2, 1, x, y, r)
    g.add_color_stop_rgb(0, .92, .92, .90); g.add_color_stop_rgb(1, .45, .45, .43)
    c.arc(x, y, r, 0, 2*math.pi); c.set_source(g); c.fill()
    c.set_source_rgba(0, 0, 0, .55); c.set_line_width(1.6)
    c.move_to(x - r*.75*math.cos(ang), y - r*.75*math.sin(ang)); c.line_to(x + r*.75*math.cos(ang), y + r*.75*math.sin(ang)); c.stroke()

# ---------- panel: deep teal-green hammertone enamel ----------
c.set_source_rgb(.10, .10, .10); c.paint()
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, .14, .14, .14); g.add_color_stop_rgb(.5, .10, .10, .10); g.add_color_stop_rgb(1, .07, .07, .07)
rr(2, 2, W-4, H-4, 6); c.set_source(g); c.fill()
for yy in range(4, H-4):  # brushed metal: horizontal streaks
    c.set_source_rgba(1, 1, 1, random.uniform(0, .045)); c.set_line_width(random.uniform(.4, 1.2))
    x0 = random.uniform(0, 200); c.move_to(4 + x0, yy + .5); c.line_to(W - 4 - random.uniform(0, 200), yy + .5); c.stroke()
for _ in range(1500):
    x, y = random.uniform(4, W-4), random.uniform(4, H-4); L = random.uniform(30, 260)
    c.set_source_rgba(1, 1, 1, random.uniform(.01, .04)); c.set_line_width(.6)
    c.move_to(x, y); c.line_to(min(W-4, x+L), y); c.stroke()
g = cairo.LinearGradient(0, 0, W, 0)  # soft sheen
g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(.35, 1, 1, 1, .05); g.add_color_stop_rgba(.6, 1, 1, 1, 0); g.add_color_stop_rgba(1, 1, 1, 1, .03)
rr(2, 2, W-4, H-4, 6); c.set_source(g); c.fill()
# rack ears
for ex in (2, W-52):
    rr(ex, 2, 50, H-4, 6); c.set_source_rgba(0, 0, 0, .05); c.fill()
    for ey in (48, H-48):
        rr(ex+12, ey-8, 26, 16, 8); c.set_source_rgb(.02, .02, .02); c.fill()
c.set_source_rgba(0, 0, 0, .15); c.set_line_width(1)
for ex in (52, W-52): c.move_to(ex, 4); c.line_to(ex, H-4); c.stroke()

# brass nameplate strip (top)
px, py, pw, ph = 70, 18, W-140, 54
g = cairo.LinearGradient(0, py, 0, py+ph)
g.add_color_stop_rgb(0, .86, .74, .48); g.add_color_stop_rgb(.5, .74, .61, .36); g.add_color_stop_rgb(1, .62, .50, .28)
rr(px, py, pw, ph, 4); c.set_source(g); c.fill_preserve()
c.set_source_rgba(0, 0, 0, .5); c.set_line_width(1.2); c.stroke()
for i in range(0, pw, 2):  # brushed lines
    c.set_source_rgba(1, 1, 1, random.uniform(0, .06)); c.move_to(px+i, py+1); c.line_to(px+i, py+ph-1); c.stroke()
screw(px+14, py+ph/2, 5, .3); screw(px+pw-14, py+ph/2, 5, 1.2)
import os
_lg = cairo.ImageSurface.create_from_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "brand", "rki_logo_black.png"))
_lh = ph - 8; _ls = _lh / _lg.get_height()
c.save(); c.translate(px+30, py+4); c.scale(_ls, _ls); c.set_source_surface(_lg, 0, 0); c.paint_with_alpha(.85); c.restore()
text("PLUGINS", px+30 + _lg.get_width()*_ls + 9, py+33, 13, (.18, .12, .05), SANS, True, "l", 3.5)
text("UREI 1176LN", px+pw/2, py+38, 30, (.18, .12, .05), SERIF, True, "c", 6)
text("FET LIMITING AMPLIFIER", px+pw-32, py+33, 11.5, (.22, .15, .06), SANS, True, "r", 2.5)

CREAM = (.90, .88, .82)

# ---------- VU meter (left) ----------
mx, my, mw, mh = 676, 100, 300, 300
rr(mx-8, my-8, mw+16, mh+16, 10); c.set_source_rgb(.06, .06, .06); c.fill()
g = cairo.LinearGradient(0, my, 0, my+mh)
g.add_color_stop_rgb(0, .98, .90, .66); g.add_color_stop_rgb(1, .93, .80, .52)
rr(mx, my, mw, mh, 6); c.set_source(g); c.fill()
cx, cy, R = mx+mw/2, my+mh-30, 198
def ang(db):  # -20..+3
    lo, hi = 10**(-20/20), 10**(3/20)
    t = (10**(db/20) - lo) / (hi - lo)
    return math.radians(-138 + t*96)
c.set_line_width(2); c.set_source_rgb(.15, .12, .08)
c.arc(cx, cy, R-40, ang(-20), ang(0)); c.stroke()
c.set_source_rgb(.72, .10, .08); c.set_line_width(6)
c.arc(cx, cy, R-37, ang(0), ang(3)); c.stroke()
for db in (-20, -10, -7, -5, -3, -1, 0, 1, 2, 3):
    a = ang(db); red = db > 0
    c.set_source_rgb(*((.72, .10, .08) if red else (.15, .12, .08))); c.set_line_width(2)
    c.move_to(cx + (R-40)*math.cos(a), cy + (R-40)*math.sin(a)); c.line_to(cx + (R-28)*math.cos(a), cy + (R-28)*math.sin(a)); c.stroke()
    lbl = str(abs(db)) if db != 0 else "0"
    c.select_font_face(SANS, 0, 1); c.set_font_size(13)
    e = c.text_extents(lbl); tx, ty = cx + (R-16)*math.cos(a), cy + (R-16)*math.sin(a)
    c.move_to(tx - e[4]/2, ty + 5); c.show_text(lbl)
text("VU", cx, my+mh-92, 28, (.15, .12, .08), SERIF, True)
text("GAIN REDUCTION", cx, my+mh-70, 11, (.15, .12, .08), SANS, True, "c", 2)
# needle at -6 dB GR
a = ang(-6)
c.set_source_rgba(0, 0, 0, .18); c.set_line_width(2.4)
c.move_to(cx+4, cy+4); c.line_to(cx+4 + (R-30)*math.cos(a), cy+4 + (R-30)*math.sin(a)); c.stroke()
c.set_source_rgb(.08, .06, .05); c.set_line_width(1.8)
c.move_to(cx, cy); c.line_to(cx + (R-30)*math.cos(a), cy + (R-30)*math.sin(a)); c.stroke()
# pivot cover
rr(mx+20, my+mh-36, mw-40, 26, 4); c.set_source_rgb(.10, .09, .08); c.fill()
# glass glare
g = cairo.LinearGradient(mx, my, mx+mw*.6, my+mh*.6)
g.add_color_stop_rgba(0, 1, 1, 1, .22); g.add_color_stop_rgba(.5, 1, 1, 1, .04); g.add_color_stop_rgba(1, 1, 1, 1, 0)
rr(mx, my, mw, mh, 6); c.set_source(g); c.fill()

# ---------- knobs ----------

def chrome_cap(x, y, rad):
    c.arc(x, y, rad+1.2, 0, 2*math.pi); c.set_source_rgb(.02, .02, .02); c.fill()
    g = cairo.LinearGradient(x-rad, y-rad, x+rad, y+rad)
    for t, v in ((0, .96), (.18, .70), (.33, .93), (.5, .52), (.66, .88), (.82, .45), (1, .80)):
        g.add_color_stop_rgb(t, v, v, v*1.01)
    c.arc(x, y, rad, 0, 2*math.pi); c.set_source(g); c.fill()
    for k in range(int(rad*1.6)):  # spun-metal rings
        rr_ = rad*(k+1)/(rad*1.6)
        c.arc(x, y, rr_, 0, 2*math.pi); c.set_line_width(.5)
        c.set_source_rgba(1, 1, 1, .10) if k % 2 else c.set_source_rgba(0, 0, 0, .07); c.stroke()
    g = cairo.RadialGradient(x-rad*.35, y-rad*.45, 0, x-rad*.35, y-rad*.45, rad*.7)
    g.add_color_stop_rgba(0, 1, 1, 1, .55); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.arc(x, y, rad, 0, 2*math.pi); c.set_source(g); c.fill()

def pointer(x, y, a, r_in, r_cap, r_out, w):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(.08, .08, .08); c.set_line_width(w*.8)
    c.move_to(x + r_in*math.cos(a), y + r_in*math.sin(a)); c.line_to(x + (r_cap-2)*math.cos(a), y + (r_cap-2)*math.sin(a)); c.stroke()
    c.set_source_rgb(.97, .97, .97); c.set_line_width(w)
    c.move_to(x + (r_cap+3)*math.cos(a), y + (r_cap+3)*math.sin(a)); c.line_to(x + r_out*math.cos(a), y + r_out*math.sin(a)); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)

def knob(x, y, r, val, title, scale_labels, sub=None):
    # scale ring 0..10
    for i in range(41):
        a = math.radians(135 + i*270/40)
        major = i % 4 == 0
        r1, r2 = r+8, r+(18 if major else 13)
        c.set_source_rgb(*CREAM); c.set_line_width(2 if major else 1)
        c.move_to(x + r1*math.cos(a), y + r1*math.sin(a)); c.line_to(x + r2*math.cos(a), y + r2*math.sin(a)); c.stroke()
    for i, lb in enumerate(scale_labels):
        a = math.radians(135 + i*270/(len(scale_labels)-1))
        c.select_font_face(SANS, 0, 1); c.set_font_size(12); c.set_source_rgb(*CREAM)
        e = c.text_extents(lb); tx, ty = x + (r+31)*math.cos(a), y + (r+31)*math.sin(a)
        c.move_to(tx - e[4]/2, ty + 5); c.show_text(lb)
    # shadow
    c.arc(x+4, y+7, r+6, 0, 2*math.pi); c.set_source_rgba(0, 0, 0, .6); c.fill()
    c.arc(x, y, r+4.5, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, .18); c.set_line_width(1.2); c.stroke()
    # chrome skirt
    g = cairo.LinearGradient(x-r, y-r, x+r, y+r)
    g.add_color_stop_rgb(0, .32, .32, .32); g.add_color_stop_rgb(.5, .10, .10, .10); g.add_color_stop_rgb(1, .03, .03, .03)
    c.arc(x, y, r+3, 0, 2*math.pi); c.set_source(g); c.fill()
    # oxblood bakelite cap with flutes
    rc = r*.78
    g = cairo.RadialGradient(x-rc*.35, y-rc*.4, 2, x, y, rc*1.1)
    g.add_color_stop_rgb(0, .30, .30, .30); g.add_color_stop_rgb(.6, .10, .10, .10); g.add_color_stop_rgb(1, .02, .02, .02)
    n = 18
    for i in range(n*2):
        a = 2*math.pi*i/(n*2); rad = rc if i % 2 == 0 else rc*.93
        px_, py_ = x + rad*math.cos(a), y + rad*math.sin(a)
        c.line_to(px_, py_) if i else c.move_to(px_, py_)
    c.close_path(); c.set_source(g); c.fill()
    chrome_cap(x, y, rc*.66)
    a = math.radians(135 + val*270)
    pointer(x, y, a, rc*.12, rc*.66, r+2, 3.5)
    text(title, x, y + r + 50, 17, CREAM, SANS, True, "c", 3)
    if sub: text(sub, x, y + r + 68, 10, (.62, .62, .60), SANS, True, "c", 2)

def toggle(x, y, up, top, bot, title):
    text(top, x, y-34, 11, CREAM, SANS, True)
    text(bot, x, y+46, 11, CREAM, SANS, True)
    g = cairo.RadialGradient(x-3, y-3, 1, x, y, 15)
    g.add_color_stop_rgb(0, .95, .95, .93); g.add_color_stop_rgb(1, .45, .45, .43)
    c.arc(x, y, 14, 0, 2*math.pi); c.set_source(g); c.fill()
    c.arc(x, y, 8, 0, 2*math.pi); c.set_source_rgb(.15, .15, .15); c.fill()
    ty = y - 26 if up else y + 26
    c.set_source_rgba(0, 0, 0, .4); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x+3, y+3); c.line_to(x+3, ty+3); c.stroke()
    g = cairo.LinearGradient(x-4, 0, x+4, 0)
    g.add_color_stop_rgb(0, .55, .55, .53); g.add_color_stop_rgb(.5, .98, .98, .96); g.add_color_stop_rgb(1, .50, .50, .48)
    c.set_source(g); c.set_line_width(7); c.move_to(x, y); c.line_to(x, ty); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.arc(x, ty, 5.5, 0, 2*math.pi); c.set_source_rgb(.92, .92, .90); c.fill()
    text(title, x, y+66, 12, (.62, .62, .60), SANS, True, "c", 2)

def trim(x, y, val, title):
    c.arc(x, y, 13, 0, 2*math.pi); c.set_source_rgb(.15, .15, .15); c.fill()
    g = cairo.RadialGradient(x-3, y-3, 1, x, y, 10)
    g.add_color_stop_rgb(0, .9, .9, .88); g.add_color_stop_rgb(1, .5, .5, .48)
    c.arc(x, y, 10, 0, 2*math.pi); c.set_source(g); c.fill()
    a = math.radians(135 + val*270)
    c.set_source_rgb(.1, .1, .1); c.set_line_width(2.4)
    c.move_to(x - 8*math.cos(a), y - 8*math.sin(a)); c.line_to(x + 8*math.cos(a), y + 8*math.sin(a)); c.stroke()
    for i in range(11):
        aa = math.radians(135 + i*27)
        c.set_source_rgb(*CREAM); c.set_line_width(1)
        c.move_to(x + 16*math.cos(aa), y + 16*math.sin(aa)); c.line_to(x + 20*math.cos(aa), y + 20*math.sin(aa)); c.stroke()
    text(title, x+32, y+4, 10, (.62, .62, .60), SANS, True, "l", 2) if False else text(title, x+26, y+4, 10, (.62, .62, .60), SANS, True, "l", 2)


nums = [str(i) for i in range(0, 11)]
def medknob(x, y, r, val, title, labels, sub):
    for i in range(len(labels)):
        a = math.radians(135 + i*270/(len(labels)-1))
        c.set_source_rgb(*CREAM); c.set_line_width(1.6)
        c.move_to(x + (r+6)*math.cos(a), y + (r+6)*math.sin(a)); c.line_to(x + (r+12)*math.cos(a), y + (r+12)*math.sin(a)); c.stroke()
        c.select_font_face(SANS, 0, 1); c.set_font_size(11)
        e = c.text_extents(labels[i]); tx, ty = x + (r+22)*math.cos(a), y + (r+22)*math.sin(a)
        c.move_to(tx - e[4]/2, ty + 4); c.show_text(labels[i])
    c.arc(x+3, y+5, r+3, 0, 2*math.pi); c.set_source_rgba(0, 0, 0, .6); c.fill()
    c.arc(x, y, r+1.5, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, .18); c.set_line_width(1.2); c.stroke()
    g = cairo.RadialGradient(x-r*.35, y-r*.4, 1, x, y, r*1.1)
    g.add_color_stop_rgb(0, .32, .32, .32); g.add_color_stop_rgb(.6, .10, .10, .10); g.add_color_stop_rgb(1, .02, .02, .02)
    c.arc(x, y, r, 0, 2*math.pi); c.set_source(g); c.fill()
    chrome_cap(x, y, r*.6)
    a = math.radians(135 + val*270)
    pointer(x, y, a, r*.1, r*.6, r-3, 3)
    text(title, x, y + r + 32, 13, CREAM, SANS, True, "c", 2)
    text(sub, x, y + r + 46, 9, (.62, .62, .60), SANS, True, "c", 1)


knob(150, 200, 56, .45, "INPUT", nums, "DRIVE / THRESHOLD")
knob(360, 200, 56, .55, "OUTPUT", nums, "MAKE-UP")
seven = [str(i) for i in range(1, 8)]
medknob(512, 150, 24, .5, "ATTACK", seven, "7 = FAST")
medknob(512, 296, 24, .66, "RELEASE", seven, "7 = FAST")

def button_col(x, title, labels, lit_idx, side):
    bw, bh = 40, 40
    y0 = 124
    n = len(labels)
    text(title, x+bw/2, 112, 12, CREAM, SANS, True, "c", 2)
    rr(x-4, y0-4, bw+8, bh*n+8, 3); c.set_source_rgb(.01, .01, .01); c.fill()
    for i, lb in enumerate(labels):
        bx, by = x, y0 + i*bh
        pressed = (i == lit_idx)
        g = cairo.LinearGradient(0, by, 0, by+bh)
        if pressed:
            g.add_color_stop_rgb(0, .03, .03, .03); g.add_color_stop_rgb(1, .10, .10, .10)
        else:
            g.add_color_stop_rgb(0, .30, .30, .30); g.add_color_stop_rgb(.15, .17, .17, .17); g.add_color_stop_rgb(1, .07, .07, .07)
        c.rectangle(bx+1, by+1, bw-2, bh-2); c.set_source(g); c.fill()
        c.set_line_width(1.4)
        c.set_source_rgba(1, 1, 1, .06 if pressed else .28)
        c.move_to(bx+1.5, by+bh-1.5); c.line_to(bx+1.5, by+1.5); c.line_to(bx+bw-1.5, by+1.5); c.stroke()
        c.set_source_rgba(0, 0, 0, .9)
        c.move_to(bx+1.5, by+bh-1.5); c.line_to(bx+bw-1.5, by+bh-1.5); c.line_to(bx+bw-1.5, by+1.5); c.stroke()
        if pressed:
            g2 = cairo.LinearGradient(0, by, 0, by+10); g2.add_color_stop_rgba(0, 0, 0, 0, .8); g2.add_color_stop_rgba(1, 0, 0, 0, 0)
            c.rectangle(bx+1, by+1, bw-2, 10); c.set_source(g2); c.fill()
        ty = by + bh/2 + 5
        if side == "l":
            text(lb, x - 12, ty, 13, CREAM if pressed else (.62, .62, .60), SANS, True, "r")
        else:
            text(lb, x + bw + 12, ty, 13, CREAM if pressed else (.62, .62, .60), SANS, True, "l")

button_col(608, "RATIO", ["4", "8", "12", "20", "ALL"], 0, "l")
button_col(992, "METER", ["GR", "+8", "+4", "OFF"], 0, "r")

# bottom row: trims, power lamp, bypass
trim(110, 400, 1.0, "MIX")
trim(250, 400, .2, "SC HPF")
lx, ly = 410, 400
c.arc(lx, ly, 13, 0, 2*math.pi); c.set_source_rgb(.75, .75, .72); c.fill()
g = cairo.RadialGradient(lx-3, ly-4, 1, lx, ly, 10)
g.add_color_stop_rgb(0, 1, .93, .6); g.add_color_stop_rgb(.5, .98, .62, .12); g.add_color_stop_rgb(1, .55, .25, .02)
c.arc(lx, ly, 10, 0, 2*math.pi); c.set_source(g); c.fill()
g = cairo.RadialGradient(lx, ly, 8, lx, ly, 30)
g.add_color_stop_rgba(0, 1, .65, .15, .35); g.add_color_stop_rgba(1, 1, .65, .15, 0)
c.arc(lx, ly, 30, 0, 2*math.pi); c.set_source(g); c.fill()
text("POWER", lx+24, ly+4, 10, (.62, .62, .60), SANS, True, "l", 2)
toggle(1012, 345, True, "IN", "BYPASS", "")

surf.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "RKI 1176 latvanyterv v10.png"))
print("ok")
