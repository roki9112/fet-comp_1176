# Builds jsfx/Effects/RKI plugins/UREI 1176LN/gui/panel.png from the approved design source (v10 = v9 + RKI nameplate).
# Top half: everything released / unlit. Bottom half: everything pressed / lit. No pointers, no needle.
import os,cairocffi as cairo
here=os.path.dirname(os.path.abspath(__file__));src=open(here+'/../mockups/mock_fet10.py').read()
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a,s.count(a));return s.replace(a,b)
def render(on):
    s=src
    s=rep(s,"    pointer(x, y, a, rc*.12, rc*.66, r+2, 3.5)\n","")
    s=rep(s,"    pointer(x, y, a, r*.1, r*.6, r-3, 3)\n","")
    s=rep(s,"    c.move_to(x - 8*math.cos(a), y - 8*math.sin(a)); c.line_to(x + 8*math.cos(a), y + 8*math.sin(a)); c.stroke()\n","")
    i=s.index("# needle at -6 dB GR");j=s.index("# pivot cover");s=s[:i]+s[j:]
    s=rep(s,"pressed = (i == lit_idx)","pressed = %s"%on)
    s=rep(s,'toggle(1012, 345, True,','toggle(1012, 345, %s,'%(not on))
    k=s.index("surf.write_to_png");s=s[:k]
    lit="CREAM" if on else "(.42, .42, .41)"
    s+=f'''
for yy,t,opts in((382,"STAGE",("F","D")),(401,"LINK",("ON","OFF")),(420,"SIDE CH",("INT","EXT"))):
    text(t,512,yy,10,(.62,.62,.60),SANS,True,"l",1.5)
    for q,o in enumerate(opts): text(o,592+q*34,yy,11,{lit},SANS,True,"c",1)
'''
    ns={'__file__':here+'/../mockups/mock_fet10.py'};exec(compile(s,'panel','exec'),ns);return ns['surf']
a,b=render(False),render(True);o=cairo.ImageSurface(cairo.FORMAT_RGB24,2248,1760);c=cairo.Context(o)
for k,x in enumerate((a,b)):c.set_source_surface(x,0,880*k);c.paint()
o.write_to_png(here+'/../jsfx/Effects/RKI plugins/UREI 1176LN/gui/panel.png')
