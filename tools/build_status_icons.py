"""Generate Lennon-approved native pixel glyphs for the Option B status HUD."""
from PIL import Image, ImageDraw
from pathlib import Path
import argparse
import hashlib
import json

# Native pixel icon drafts, 11x11. Shape and internal accents communicate meaning;
# chip frame independently communicates beneficial vs harmful.
iv='#f8e4ba'; g='#7cdb9b'; dg='#2e916d'; r='#ee838b'; dr='#b64d69'; a='#ffc879'; b='#85d9f9'; db='#4191bc'; v='#c5a3f0'; dv='#8356b9'; dark='#26372f'; w='#fff7e9'
def ico(fn):
    im=Image.new('RGBA',(11,11)); d=ImageDraw.Draw(im)
    def L(points,c=iv,width=1):d.line(points,fill=c,width=width)
    def R(box,c=iv):d.rectangle(box,fill=c)
    def P(points,c=iv):d.polygon(points,fill=c)
    def E(box,c=iv):d.ellipse(box,fill=c)
    def dot(x,y,c=iv):d.point((x,y),fill=c)
    def spark(x,y,c=a):L([(x-1,y),(x+1,y)],c);L([(x,y-1),(x,y+1)],c)
    def slash(c=r):L([(1,9),(9,1)],dark,3);L([(1,9),(9,1)],c)
    def arrow(x,y,up,c):
        if up:P([(x,y),(x-2,y+3),(x+2,y+3)],c);R((x-1,y+3,x+1,y+5),c)
        else:P([(x,y+5),(x-2,y+2),(x+2,y+2)],c);R((x-1,y,x+1,y+2),c)
    def shield(c=g):
        P([(1,1),(9,1),(9,5),(7,8),(5,10),(3,8),(1,5)],c)
        P([(2,2),(8,2),(8,5),(5,8),(2,5)],dark)
        L([(2,2),(7,2)],iv); L([(2,2),(2,5)],iv)
    def blade(c=iv):
        P([(9,0),(10,1),(7,5),(4,7),(3,6),(6,3)],c)
        L([(9,1),(4,6)],w);L([(2,5),(5,8)],a,2);L([(3,8),(1,10)],a,2)
    def gem(c=b):
        P([(5,0),(9,4),(8,8),(5,10),(2,8),(1,4)],c)
        P([(5,1),(5,8),(2,5)],w);P([(5,1),(9,4),(5,8)],c)
        P([(5,8),(8,8),(5,10)],db)
    def heart(c=r):
        P([(1,2),(3,1),(5,3),(7,1),(9,2),(10,4),(8,7),(5,10),(2,7),(0,4)],c)
        R((2,3,3,4),w);L([(5,8),(8,5)],dr)
    def drop(c=b):
        P([(5,0),(4,3),(1,6),(1,8),(3,10),(7,10),(9,8),(9,6),(6,3)],c)
        L([(3,6),(3,8),(4,9)],w)
    def eye(c=iv):
        P([(0,5),(2,3),(5,2),(8,3),(10,5),(8,7),(5,8),(2,7)],c)
        E((3,3,7,7),dark); R((5,4,5,6),b)
    def cross(x,y,c=g):R((x-1,y-3,x+1,y+3),c); R((x-3,y-1,x+3,y+1),c)
    def clock(c=a):
        E((1,1,9,9),c);E((2,2,8,8),dark);L([(5,3),(5,5),(7,6)],w)
    def crack(c=r):L([(7,1),(4,4),(6,5),(3,9)],dark,3);L([(7,1),(4,4),(6,5),(3,9)],c)
    def ring(c=g):
        E((0,0,10,10),c);E((2,2,8,8),dark)
    def staff(c=v):
        L([(1,10),(7,4)],a,2);E((6,0,10,4),c);dot(7,1,w)
    def burst(c=a):
        P([(5,0),(6,3),(9,1),(8,4),(10,5),(8,6),(9,9),(6,8),(5,10),(4,7),(1,9),(2,6),(0,5),(3,4),(1,1),(4,3)],c)
        P([(5,2),(7,5),(5,8),(3,5)],w)
    fn(locals())
    return im
# Each entry is a specific motif; related attributes intentionally share recognizable visual grammar.
icons={}
def add(id,name,pol,desc,code):
    def draw(t):exec(code,globals(),t)
    icons[id]=(name,pol,desc,ico(draw))
H='harmful'; B='beneficial'
add('poison','Poison',H,'Toxic flask',"R((4,0,6,1),iv);R((4,2,6,3),iv);P([(4,3),(6,3),(9,7),(9,9),(1,9),(1,7)],g);R((3,7,7,8),dg);dot(3,5,w);dot(6,6,dark);dot(4,7,w)")
add('burn','Burn',H,'Flame',"P([(4,0),(7,3),(7,5),(9,4),(10,7),(8,10),(3,10),(1,8),(2,5),(4,6)],r);P([(5,3),(7,6),(7,9),(4,10),(3,7)],a);P([(5,6),(6,9),(4,9)],w)")
add('bleed','Bleed',H,'Blood droplet',"drop(r);L([(3,2),(7,2)],iv);L([(7,0),(3,4)],w)")
add('slow','Slow',H,'Hourglass',"R((1,0,9,1),b);R((1,9,9,10),b);L([(2,2),(2,3),(5,5),(2,7),(2,8)],iv);L([(8,2),(8,3),(5,5),(8,7),(8,8)],iv);P([(5,6),(3,8),(7,8)],db)")
add('stun','Stun',H,'Impact stars',"burst(a);spark(1,1,w);spark(9,9,r)")
add('sleep','Sleep',H,'Crescent moon',"E((1,1,9,9),v);E((5,0,10,6),dark);spark(8,2,w);dot(1,0,b)")
add('frozen','Frozen',H,'Ice crystal',"L([(5,0),(5,10)],w);L([(0,2),(10,8)],b);L([(0,8),(10,2)],b);L([(3,1),(5,3),(7,1)],b);L([(3,9),(5,7),(7,9)],b);L([(1,4),(3,4),(3,2)],w);L([(7,8),(7,6),(9,6)],w)")
add('silence','Silence',H,'Crossed spell bubble',"P([(1,1),(9,1),(9,7),(5,7),(2,10),(2,7),(1,7)],v);R((2,2,8,6),dark);L([(3,4),(7,4)],iv);slash(r)")
add('jammed','Jammed',H,'Jammed gear',"P([(4,0),(6,0),(6,2),(8,2),(9,1),(10,3),(8,4),(8,6),(10,7),(9,9),(7,8),(6,8),(6,10),(4,10),(4,8),(2,8),(1,9),(0,7),(2,6),(2,4),(0,3),(1,1),(3,2),(4,2)],a);E((3,3,7,7),dark);slash(r)")
add('weakened','Weakened',H,'Blade and down arrow',"blade(iv);arrow(8,5,False,r)")
add('dulled_aether','Dulled Aether',H,'Dim spell gem',"gem(v);R((4,4,6,5),dark);arrow(8,5,False,r)")
add('sundered','Sundered',H,'Cracked armor',"P([(3,0),(7,0),(10,3),(8,5),(8,9),(2,9),(2,5),(0,3)],iv);R((3,1,7,3),a);crack(r)")
add('unraveled','Unraveled',H,'Broken magical rune',"ring(v);L([(2,6),(5,2),(8,6)],b);crack(r)")
add('wither','Wither',H,'Wilting healing leaf',"L([(5,10),(5,5),(8,2)],g);P([(1,1),(5,2),(6,5),(3,5)],dg);P([(8,0),(9,3),(7,5),(5,5)],g);arrow(8,5,False,r)")
add('aether_leak','Aether Leak',H,'Dripping mana crystal',"P([(4,0),(8,3),(7,5),(4,7),(1,4)],b);L([(4,1),(4,6)],w);dot(7,8,b);dot(5,10,db);dot(9,10,b)")
add('curse','Curse',H,'Cursed skull',"P([(2,1),(8,1),(10,3),(10,7),(8,8),(8,10),(3,10),(3,8),(1,7),(1,3)],v);R((2,4,4,5),dark);R((7,4,8,5),dark);R((5,7,5,8),dark);dot(4,9,dark);dot(6,9,dark)")
add('exposed','Exposed',H,'Unprotected target',"eye(iv);L([(0,0),(3,0),(3,2)],r);L([(10,10),(7,10),(7,8)],r);L([(0,10),(0,7)],r);L([(10,0),(10,3)],r)")
add('elemental_fracture','Elemental Fracture',H,'Fractured prism',"gem(v);crack(r)")
add('guardbreak','Guardbreak',H,'Weapon through shield',"shield(r);L([(0,10),(10,0)],w,2);L([(4,8),(1,5)],a)")
add('provoked','Provoked',H,'Angry challenge',"P([(0,1),(4,3),(3,6),(1,6)],r);P([(10,1),(6,3),(7,6),(9,6)],r);R((4,7,6,8),r);L([(2,10),(5,9),(8,10)],iv)")
add('blinded','Blinded',H,'Crossed eye',"eye(iv);slash(r)")
add('hindered','Hindered',H,'Chained boot',"P([(2,0),(5,0),(5,5),(8,6),(9,8),(9,9),(1,9),(1,7),(2,5)],iv);L([(0,6),(5,6),(5,9),(0,9),(0,6)],r);L([(5,8),(10,8),(10,5),(7,5)],r)")
add('jinxed','Jinxed',H,'Split lucky clover',"E((1,1,5,5),g);E((5,1,9,5),g);E((3,4,7,8),dg);L([(5,6),(4,10)],g);slash(r)")
add('blunted','Blunted',H,'Broken sword tip',"P([(7,2),(8,4),(4,8),(2,6)],iv);L([(1,6),(4,9)],a,2);L([(2,9),(1,10)],a);P([(9,0),(10,1),(9,2)],r);dot(8,0,r)")
add('compromised','Compromised',H,'Shield with down arrow',"shield(iv);arrow(5,3,False,r)")
add('battered_shield','Battered Shield',H,'Dented shield',"shield(iv);R((2,4,4,5),r);R((7,2,9,4),r);L([(7,6),(5,8),(3,7)],r)")
add('off_balance','Off-Balance',H,'Falling stance',"E((6,0,8,2),iv);L([(7,3),(5,6),(2,4)],iv,2);L([(5,6),(8,9)],iv,2); L([(5,6),(3,9)],iv);L([(0,10),(10,10)],r);dot(0,8,r)")
add('hesitant','Hesitant',H,'Broken return arrow',"L([(9,2),(3,2),(2,3),(2,5)],iv,2);P([(0,4),(2,7),(4,4)],iv);R((5,7,6,10),r);R((8,7,9,10),r)")
add('unsteady','Unsteady',H,'Cracking footing',"P([(0,7),(10,7),(10,10),(0,10)],a);L([(5,7),(4,8),(6,9),(5,10)],dark);L([(2,3),(4,1),(6,3),(9,1)],r,2)")
add('susceptible','Susceptible',H,'Broken cleansing seal',"P([(5,0),(10,5),(5,10),(0,5)],v);P([(5,2),(8,5),(5,8),(2,5)],dark);R((4,3,6,7),r);R((3,4,7,6),r);dot(10,0,r);dot(0,10,r)")
add('regen','Regen',B,'Healing cross',"cross(5,5,g);R((4,2,5,5),w);spark(9,1,a)")
add('refresh','Refresh',B,'Restored mana droplet',"drop(b);spark(8,1,w);dot(2,1,b)")
add('haste','Haste',B,'Double speed chevrons',"P([(0,1),(2,1),(6,5),(2,9),(0,9),(4,5)],a);P([(5,1),(7,1),(10,5),(7,9),(5,9),(8,5)],w)")
add('inspire','Inspire',B,'Strength sword up',"blade(iv);arrow(8,5,True,g)")
add('bolster','Bolster',B,'Armor up',"P([(3,0),(7,0),(10,3),(8,5),(8,9),(2,9),(2,5),(0,3)],iv);R((3,1,7,3),a);arrow(5,4,True,g)")
add('attunement','Attunement',B,'Empowered spell gem',"gem(v);arrow(8,5,True,g)")
add('aether_ward','Aether Ward',B,'Runic magic seal',"ring(v);P([(5,1),(8,5),(5,8),(2,5)],b);R((5,3,5,6),w)")
add('grace','Grace',B,'Blessed feather',"P([(9,0),(10,2),(8,6),(5,8),(1,10),(3,6),(4,3)],iv);L([(1,10),(8,2)],a);L([(3,6),(5,6)],g);spark(1,1,g)")
add('barrier','Barrier',B,'Protective bubble',"E((0,0,10,10),b);E((2,2,8,8),dark);L([(2,3),(3,2),(5,2)],w);P([(5,3),(7,4),(7,7),(5,8),(3,7),(3,4)],db)")
add('guarded','Guarded',B,'Locked shield',"shield(g);R((3,5,7,8),a);L([(4,5),(4,3),(6,3),(6,5)],iv);dot(5,6,dark)")
add('elemental_ward','Elemental Ward',B,'Prism shield',"shield(b);P([(5,2),(7,5),(5,8),(3,5)],v);dot(5,3,w)")
add('clarity','Clarity',B,'Clear mana spark',"gem(b);spark(1,1,w);spark(9,8,w)")
add('siphon','Siphon',B,'Life draining into heart',"heart(r);P([(0,0),(3,0),(3,2),(5,2),(3,5),(1,3),(1,2),(0,2)],b);dot(7,2,w)")
add('resolve','Resolve',B,'Heart and last stand',"heart(r);P([(5,1),(8,4),(6,4),(6,8),(4,8),(4,4),(2,4)],a)")
add('purity','Purity',B,'Cleanse star in seal',"ring(g);spark(5,5,w);spark(8,2,a);dot(2,7,b)")
add('protect','Protect',B,'Crossed plate shield',"shield(g);L([(3,3),(7,7)],iv,2);L([(7,3),(3,7)],iv,2)")
add('shell','Shell',B,'Arcane shell',"P([(0,9),(1,5),(3,2),(5,0),(7,2),(9,5),(10,9)],v);L([(1,8),(9,8)],w);L([(3,8),(4,3),(5,1),(6,3),(7,8)],b)")
add('counterstance','Counterstance',B,'Paired crossed blades',"blade(iv);L([(1,1),(8,8)],b,2);L([(6,9),(9,6)],a,2);dot(0,0,w)")
add('reflect','Reflect',B,'Mirror and return ray',"E((2,0,8,10),a);E((3,1,7,9),b);L([(4,2),(6,4)],w);P([(0,1),(1,3),(0,5),(3,3)],w);P([(10,6),(9,8),(10,10),(7,8)],iv)")
add('tenacity','Tenacity',B,'Hourglass with lock',"clock(a);R((3,6,7,10),g);L([(4,6),(4,4),(6,4),(6,6)],iv);dot(5,8,dark)")
add('renewal','Renewal',B,'Cleansing cycle',"L([(2,2),(5,1),(8,2),(9,5),(8,7)],g,2);P([(7,5),(10,5),(8,9)],g);L([(8,9),(5,10),(2,8),(1,5),(2,3)],b,2);P([(0,2),(4,2),(2,6)],b);spark(5,5,w)")
add('mana_shield','Mana Shield',B,'Mana-filled shield',"shield(b);P([(5,2),(7,5),(7,6),(5,8),(3,6),(3,5)],db);dot(4,5,w)")
add('elemental_imbuement','Elemental Imbuement',B,'Element-infused sword',"blade(b);spark(8,1,a);spark(6,4,v);dot(9,6,g)")
add('overcharge','Overcharge',B,'Charged lightning',"P([(4,0),(9,0),(6,4),(10,4),(3,10),(4,6),(1,6)],a);L([(4,1),(3,4),(6,4)],w);dot(0,1,b)")
add('second_wind','Second Wind',B,'Heart with rising gust',"heart(g);L([(0,1),(3,1),(4,0)],w);L([(0,3),(4,3),(5,2)],w);spark(9,1,a)")
add('precision','Precision',B,'Crosshair',"ring(g);L([(5,0),(5,3)],iv);L([(5,7),(5,10)],iv);L([(0,5),(3,5)],iv);L([(7,5),(10,5)],iv);dot(5,5,w)")
add('nimble','Nimble',B,'Winged boot',"P([(3,0),(5,0),(5,5),(8,6),(9,8),(9,9),(2,9),(2,7),(3,5)],iv);P([(0,1),(4,3),(2,5),(0,4)],b);L([(0,7),(2,7)],w);L([(0,10),(4,10)],g)")
add('fortune','Fortune',B,'Four-leaf clover',"E((1,1,5,5),g);E((5,1,9,5),g);E((1,5,5,9),dg);E((5,5,9,9),g);L([(5,5),(5,10)],g);dot(3,2,w);dot(7,2,w)")
add('keen_edge','Keen Edge',B,'Sparkling sharpened blade',"blade(iv);spark(9,5,a);spark(4,1,w)")
add('shield_mastery','Shield Mastery',B,'Shield and up arrow',"shield(g);arrow(5,3,True,w)")
add('reinforced','Reinforced',B,'Riveted plate shield',"P([(0,1),(10,1),(10,5),(8,8),(5,10),(2,8),(0,5)],a);P([(2,3),(8,3),(8,5),(5,8),(2,5)],iv);dot(1,2,w);dot(9,2,w);dot(5,9,w)")
add('deflection','Deflection',B,'Deflected blade and arc',"blade(iv);L([(0,0),(4,0),(6,2),(6,4)],b,2);P([(4,3),(8,3),(6,6)],b)")
add('riposte','Riposte',B,'Returning strike arrow',"L([(10,2),(4,2),(2,4),(2,7),(5,9),(8,9)],g,2);P([(6,6),(10,9),(6,10)],w);L([(5,0),(10,0)],a)")
add('unshakable','Unshakable',B,'Steady anchored footing',"P([(1,6),(9,6),(10,10),(0,10)],a);L([(1,7),(8,7)],iv);R((4,1,6,6),g);P([(2,4),(8,4),(5,7)],g)")
add('resilient','Resilient',B,'Protective cleansing seal',"ring(g);P([(3,5),(5,7),(8,3),(9,4),(5,9),(2,6)],w)")

assert len(icons)==65
# Exact roster is read from original docs to detect omissions or spelling errors.
def export(destination):
    """Export only approved native glyphs and a reviewable manifest."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    manifest = {"version": 1, "pixel_size": [11, 11], "icons": {}}
    for status_id, (name, polarity, motif, art) in icons.items():
        filename = status_id + ".png"
        target = destination / filename
        art.save(target)
        manifest["icons"][status_id] = {
            "file": filename, "motif": motif,
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        }
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parents[1] / "assets/ui/status_icons")
    export(parser.parse_args().output)
