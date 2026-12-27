"""h0neyb0t / Whole unit • Tecmojo H • millimetres.
Python 3.12 + manifold3d numpy scipy trimesh shapely networkx pillow fonttools.
Run python whole.py in this directory to regenerate individual print files.
X is from rack centre, Y into the rack from case front, Z from the deck.
Print the front artwork down. Its reversal on the bed is intentional.
"""
from colors import *
import rackpi5 as rp
WALL_MIN,WALL_MAX=212.,216.
SPAN=219.
XPI=54.
FLOOR=1.6
GAP=1.2
STOP=6.8
POST_Y=9.8
POSTS=[-60.5,-36.5,98.55]
POST_Z=8.8
THUMB=4.8
D=3.2

def plain():
    save=rp.DRIVE
    try:
        rp.DRIVE=[]
        return rp.base().translate([XPI,0,0])
    finally:rp.DRIVE=save
def leaf(s=1,move=0.):
    # Rounded rubbing land with long tangents at both ends. Beam fixed at rear.
    # Free tip is narrower than the contact pad. Deflected versions for checks only.
    reach=SPAN/2
    edge=[(99.,88.7),(103.0,88.7),(104.0,87.5),(104.,81.),
          (103.1,78.5),(103.1,66.0),(reach-0.65,46.0),(reach,43.),
          (reach,31.3),(reach-.55,29.4),(105.4,23.8),(104.6,23.35),
          (102.45,24.2),(102.45,25.2),(reach-3.5,31.75),(reach-3.5,42.9),
          (reach-4.05,45.4),(99.8,65.4),(99.8,78.5),(99.1,79.7),
          (97.8,80.8),(96.2,81.2),(96.2,86.5)]
    def disp(y):
        u=max(0.,(81.-y)/38.)
        return move*(u*u*(3.-u)/2 if u<=1. else 1.+1.5*(u-1.))
    return flat([(s*(x-disp(y)),y) for x,y in edge],0,6.6)
def structure():
    # The thin crossbars sit over the shelf cutouts without fastening to the steel.
    a=plain()
    beams=[box(-97.3,-21.,3.,16.,0,3.2),box(-97.3,-21.,81.4,90.,0,3.2),
        box(-94.,-89.,9.,85.,0,3.2),box(-67.,-60.,10.,86.,0,3.2),
        box(-35.,-28.,10.,86.,0,3.2),box(89,97.3,3.,16.,0,3.2),
        box(89,97.4,81.4,89.,0,3.2),box(90.2,94.,10,86.,0,3.2)]
    for s in SIDES:
        beams += [flat([(s*x,y) for x,y in [(90.,81.2),(104.,81.2),(104.,89.),
            (100.,93.),(94.,93.),(90.,89.)]],0,6.6)]
    beams += [flat([(x,y) for x,y in [(-103,6),(-100,3),(-90,3),(-90,16),(-100,16),(-103,13)]],0,4.4)]
    holes=[]
    for x in POSTS:
        beams.append(rod(x,POST_Y,4.75,0,POST_Z))
        holes+=[rod(x,POST_Y,1.325,1.05,POST_Z+.1),rod(x,POST_Y,1.325,POST_Z-.55,POST_Z+.05,1.95)]
    return minus(join([a]+beams),holes).simplify(.0002)
def bedpiece():
    return join([structure(),leaf(-1),leaf(1)]).simplify(.0002)
def front_regions():
    base=poly(F['panel'])-union2(F['open'][4:60])
    # Leave solid bosses behind the lower ends of the three raked vents.
    ventcut=union2(F['open'][60:63])
    tie=poly([(92.,9.65),(105.4,9.65),(105.4,16.45),(92.,16.45)])
    base=base-(ventcut-tie)
    ink=layers()[1]
    assert (ink-base).area()<1e-6
    return base,ink
def front_hardware():
    # Installed coordinates. All hardware leaves with the h0neyb0t.
    lugs=[]
    for x in POSTS:
        w=4.65 if x>0 else 6.4
        s=flat([(x-w,-GAP-.15),(x+w,-GAP-.15),(x+w,14.6),(x+w-1.7,16.3),
               (x-w+1.7,16.3),(x-w,14.6)],POST_Z,POST_Z+THUMB)
        gusset=yz([(-GAP-.1,POST_Z+THUMB-.2),(-GAP-.1,POST_Z+THUMB+3.75),
                    (2.65,POST_Z+THUMB-.2)],x-w,x+w)
        if x<0:s=s+gusset
        else:s=s+yz([(-GAP-.1,POST_Z+.14),(-GAP-.1,POST_Z-0.74),(-.4,POST_Z+.14)],x-w,x+w)
        lugs.append(s-rod(x,POST_Y,1.87,POST_Z-.6,POST_Z+THUMB+.6))
    for s in SIDES:
        lugs.append(xz([(s*x,z-FLOOR) for x,z in [(109.6,16.7),(110.9,15.4),(120.6,15.4),
                     (121.9,16.7),(121.9,26.3),(120.6,27.6),(110.9,27.6),(109.6,26.3)]],-GAP-.15,STOP-GAP))
    return join(lugs)
def printed_front(plain_black=False):
    base,ink=front_regions()
    def mirror(p):return p.mirror([0,1]).translate([0,43])
    main=flat(mirror(base),0,D)
    mount=front_hardware().rotate([90,0,0]).translate([0,43-FLOOR,GAP+D])
    art=flat(mirror(ink),0,.60)
    body=(main+mount)-flat(mirror(ink),-.2,.6)
    black=('Front and hidden mounts',1,body.simplify(.00008))
    if plain_black:return [black]
    return [black,('Bee + h0neyb0t + stripes',2,art)]
def installed(front):
    return join([p for name,c,p in front]).translate([0,FLOOR-43,-GAP-D]).rotate([-90,0,0])
def zero(p):
    return p.translate([-k for k in p.bounding_box()[:3]])
def slide_check():
    # Cheap, full-width sample. Same contact profile, root, spans, and stop widths.
    frame=[leaf(s) for s in SIDES]
    for s in SIDES:
        frame += [flat([(s*x,y) for x,y in [(93,81.2),(104,81.2),(104,89),(100,93),(93,93)]],0,6.6),
            box(min(s*94,s*90),max(s*94,s*90),8,88,0,2.4)]
    frame+=[box(-94,94,81.5,88,0,2.4),box(-103.3,103.3,5,13,0,2.4)]
    for s in SIDES:
        frame += [flat([(s*x,y) for x,y in [(91,66),(91,76),(38,13),(47,13)]],0,2.4)]
    return join(frame).simplify(.0002)
def spacer_set():
    return [(('Spacer %.1f mm'%h),(101+18*(i//2),114+16*(i%2)),mono('M2.5',1,rod(0,0,2.75,0,h)-rod(0,0,1.47,-1,h+1))) for i,h in enumerate([.6,.6,1.2,1.2,2.4,2.4,4.8,4.8])]
def case_colors(p):
    # Stripe only along the electronics side. Keep the tray springs a single material.
    mask=box(84.50,202.5,-1,96,5.6,12.)
    return [('Sled',1,p-mask),('Upper rim',2,p^mask)]
def whole_files():
    f=printed_front()
    b=bedpiece()
    cover=rp.lid()
    tag=rp.badge()
    g=slide_check()
    flat_b=zero(b)
    flat_l=zero(cover.rotate([180,0,0]))
    flat_tag=zero(tag)
    # Rotate the artwork and the backing together for A1 bed margins.
    project(DIR/'00-Shelf-fit.3mf',[('Shelf width check',(18.5,83.5),mono('Flex gauge',1,zero(g)))],(26,205),'Shelf fit')
    project(DIR/'01-h0neyb0t-front.3mf',[('249 mm face',(128,128),diagonal(f))],(36,51),'h0neyb0t front')
    project(DIR/'02-Sled-and-cover.3mf',[('Full sled',(18.5,18),mono('Sled',1,flat_b)),
        ('Turbine lid',(69,136),mono('Cover',1,flat_l))],(17,182),'Whole unit')
    project(DIR/'03-Striped-sled-AMS.3mf',[('Full sled',(18.5,18),case_colors(flat_b)),
        ('Turbine lid',(69,136),mono('Cover',1,flat_l)),('Badge',(204,151),mono('Optional 5',2,flat_tag))],(17,182),'Whole unit with stripe')
    project(DIR/'04-Adapter-spacers.3mf',spacer_set(),(27,180),'Optional spacers')
    for name,p in [('00-Shelf-fit',zero(g)),('01-Front-engraved',f[0][2].translate([124.5,0,0])),
        ('02-Sled',flat_b),('03-Turbine-cover',flat_l),('04-Optional-5',flat_tag)]:
        tri_data(p).export(DIR/(name+'.stl'))
    for name,c,p in diagonal(f):
        tri_data(p).export(DIR/('Pair-%d.stl'%c))
    return f,b,cover,tag,g
if __name__=='__main__':whole_files()
