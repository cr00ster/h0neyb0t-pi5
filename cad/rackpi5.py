"""RackPi 5 | printable case for Tecmojo shelf H with one front I/O adapter, dimensions in mm.
The final assembly and export are defined in whole.py.
The assembly origin is the front edge under the Pi centerline. +Y points into the rack.
"""
from pathlib import Path
from math import sin, cos, pi, radians, sqrt
from zipfile import ZipFile, ZIP_DEFLATED
import manifold3d as m
import numpy as np
import trimesh

W, L, H = 118., 95., 33.6
SEAM, DECK, CEILING = 7.2, 3.2, 31.2
BOARD_Y, PCB, TOP = 88.2, 9.0, 10.6
MOUNT_PITCH, DEPTH_PITCH, MOUNT_FRONT = 61.72, 76.60, 7.4
M3_PILOT, M25_PILOT = 2.65, 2.20
SIDES = [-1, 1]
PILLARS = [((-73.8 if s<0 else 33.8),y) for s in SIDES for y in (16.3,89.6)]
DRIVE = [(s * MOUNT_PITCH / 2,y) for s in SIDES for y in (MOUNT_FRONT,MOUNT_FRONT+DEPTH_PITCH)]
PI = [(s*24.5,BOARD_Y-u) for s in SIDES for u in (3.5,61.5)]
PORTS = [(-17.8,18.2,26.4), (1.1,16.0,27.8), (19.0,16.0,27.8)]
M, C, Op = m.Manifold, m.CrossSection, m.OpType
def join(seq): return M.batch_boolean(list(seq), Op.Add)
def minus(item, seq): return M.batch_boolean([item]+list(seq), Op.Subtract)
def box(x0,x1,y0,y1,z0,z1):
    return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rod(x,y,r,z0,z1,rt=None,n=48):
    return M.cylinder(z1-z0,r,r if rt is None else rt,n).translate([x,y,z0])
def poly(poly):
    # Set the sign explicitly, including reflected polygons.
    a=np.asarray(poly,dtype=float)
    if np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))<0: a=a[::-1]
    return C([a.copy()])
def flat(shape,lo,hi):
    if not isinstance(shape,C): shape=poly(shape)
    return shape.extrude(hi-lo).translate([0,0,lo])
def xz(shape,y0,y1):
    return flat(shape,0,y1-y0).rotate([90,0,0]).translate([0,y1,0])
def yz(shape,x0,x1):
    return flat(shape,0,x1-x0).rotate([90,0,0]).rotate([0,0,90]).translate([x0,0,0])
def outline(d=0):
    a=39-d; left=-79+d
    f,b=d,L-d
    c,e=4.6-(2-sqrt(2))*d, 3.2-(2-sqrt(2))*d
    return [(left+c,f),(a-c,f),(a,f+c),(a,b-e),(a-e,b),(left+e,b),(left,b-e),(left,f+c)]
def bevel(z0,z1,d0,d1):
    return M.hull_points([[x,y,z] for z,d in [(z0,d0),(z1,d1)] for x,y in outline(d)])
def regular(x,y,af):
    return [(x+af/sqrt(3)*cos(radians(30+60*k)),y+af/sqrt(3)*sin(radians(30+60*k))) for k in range(6)]
def port(x,w,low,high,ch=0.9):
    a,b=x-w/2,x+w/2
    return [(a,low),(b,low),(b,high-ch),(b-ch,high),(a+ch,high),(a,high-ch)]
def slash(u,z,width,height,lean,clip=.55):
    a=width/2
    return [(u-a+clip,z),(u+a-clip,z),(u+a+lean*clip/height,z+clip),
            (u+a+lean*(1-clip/height),z+height-clip),(u+a+lean-clip,z+height),
            (u-a+lean+clip,z+height),(u-a+lean*(1-clip/height),z+height-clip),
            (u-a+lean*clip/height,z+clip)]
def base():
    plate=join([bevel(0,1,1,0),flat(outline(),1,SEAM-.45),bevel(SEAM-.45,SEAM,0,.45)])
    plate=plate-flat(outline(2.6),DECK,9)
    add=[plate]
    cuts=[]
    for x,y in DRIVE:
        add += [rod(x,y,4.26,DECK-.4,5.0)]
        cuts += [rod(x,y,1.84,-.4,2.45),flat(regular(x,y,6.0),2.2,10),
                 rod(x,y,2.12,-.02,.28,1.84)]
    for x,y in PI:
        add += [rod(x,y,2.85,DECK-.2,PCB),rod(x,y,3.58,DECK-.05,DECK+.85,2.85)]
        cuts += [rod(x,y,M25_PILOT/2,1.2,PCB+.2),rod(x,y,M25_PILOT/2,PCB-.4,PCB+.05,1.55)]
    for x,y in PILLARS:
        add += [rod(x,y,4.06,DECK-.15,SEAM)]
        cuts += [rod(x,y,M3_PILOT/2,.8,SEAM+.2),rod(x,y,M3_PILOT/2,SEAM-.48,SEAM+.05,1.855)]
    # Solid pilot field. The fitted Tecmojo PCB determines the final two hole centers.
    # Top surface is 5.0 above the metal tray. Transfer marks only after a dry fit.
    add.append(flat([(-70,16),(-37,16),(-35.5,17.5),(-35.5,36.5),(-37,38),(-70,38),
                     (-71,37),(-71,17)],DECK-.2,5.0))
    # Extra intake under the adapter, behind the mounting pad.
    for j in range(6):
        y=43+6.1*j
        cuts.append(flat([(-69,y),(-40,y+5.6),(-40,y+8.85),(-69,y+3.25)],-.4,3.7))
    # Deep finger relief below microSD. Lower sills for the side cables and rear switch.
    cuts += [box(-70,-27,-1,3.4,DECK,10),box(-20,13,90.0,98,DECK,10),
             flat([(-10.4,98),(-10.4,83.4),(-7,80),(7,80),(10.4,83.4),(10.4,98)],-.5,10)]
    for s in SIDES:
        for k in range(4 if s<0 else 5):
            cuts += [xz(slash(s*(4.5+5.55*k),1.5,3.28,3.6,-s*1.7,.44),-1,3.25)]
        for j in range(10):
            y=8.4+6.85*j
            cuts += [flat([(s*x,t) for x,t in [(2.1,y+4.8),(18.7,y),(19.5,y+.6),
                 (19.5,y+3.5),(2.75,y+8.3),(2.1,y+7.85)]],-.35,DECK+.3)]
    return minus(join(add),cuts).simplify(.0003)
def spiral(ri,ro,theta):
    def pt(r,i):
        a=radians(theta+1.15*(r-10)+.045*(r-10)**2)
        # Side clearance follows the circumference, maintaining the blade width.
        a+=i*(pi/16-(.97+.028*(r-10))/r)
        return (r*cos(a),L/2+r*sin(a))
    return [pt(r,1) for r in np.linspace(ri,ro,14)]+[pt(r,-1) for r in np.linspace(ro,ri,14)]
def ring(a,b,ri,ro):
    return [(r*cos(t),L/2+r*sin(t)) for r,i,j in [(ri,a,b),(ro,b,a)] 
            for t in np.linspace(radians(i),radians(j),26)]
def five():
    return poly([(x,L/2+y) for x,y in [
        (-4.9,6.6),(5.4,6.6),(4.25,3.65),(-1.95,3.65),(-1.95,1.55),
        (2.82,1.55),(5.05,-.68),(5.05,-4.22),(2.67,-6.6),(-5.38,-6.6),
        (-4.18,-3.65),(1.27,-3.65),(1.97,-2.95),(1.97,-2.03),
        (1.35,-1.41),(-4.9,-1.41)]])
def badge():
    return join([rod(0,L/2,8.9,CEILING-.8,CEILING,n=80),
                 flat(five().offset(-.20),CEILING-.08,H-.10)]).simplify(.0003)
def roof_vents():
    shapes=[five()]
    for k in range(16):
        for a,b in [(10.5,18.2),(19.95,27.15)]: shapes += [poly(spiral(a,b,22.50*k))]
    for k in range(8):
        shapes += [poly(ring(45*k+4,45*k+41,28.95,30.5))]
    # Two mirrored banks of tapered, swept slots echo the turbine surround.
    for s in SIDES:
        for end in SIDES:
            for k in range(6):
                x=2.85+4.41*k
                h=47.5-sqrt(32.95**2-(x+1.2)**2)
                path=[(x-1.01,5.15),(x+1.02,5.15),(x+1.62,5.72),
                      (x+1.62+.235*(h-5.72),h-.56),(x+1.03+.235*(h-5.15),h),
                      (x-1.03+.235*(h-5.15),h),(x-1.62+.235*(h-5.72),h-.56),(x-1.62,5.72)]
                shapes.append(poly([(s*u,v if end==1 else L-v) for u,v in path]))
    # Honeycomb exhaust directly above the adapter.
    for row in range(10):
        for col in range(4):
            x=-65.4+8.28*col+4.14*(row%2)
            y=10.4+7.97*row
            shapes.append(poly(regular(x,y,6.28)))
    return C.batch_boolean(shapes,Op.Add)
def lid():
    shell=join([flat(outline(),SEAM,H-1.4),bevel(H-1.4,H,0,1.4)])-flat(outline(2.4),SEAM-.5,CEILING)
    add=[shell]
    cuts=[flat(roof_vents(),CEILING-.25,H+.5)]
    for x,y in PILLARS:
        add += [rod(x,y,4.04,SEAM,CEILING+.35)]
        # Two short bridging layers behind the button-head recess, printed roof-down.
        c=1.81
        cuts += [rod(x,y,1.79,SEAM-.5,H+.5),rod(x,y,3.25,H-1.4,H+.5),
             rod(x,y,3.25,H-1.60,H-1.3)^box(x-c,x+c,y-4,y+4,H-1.65,H-1.25),
             box(x-c,x+c,y-c,y+c,H-1.8,H-1.50)]
    for x,w,high in PORTS: cuts += [xz(port(x,w,SEAM-1,high,.7),-1,3.1)]
    # Open to the seam so the cover lowers over an already mated board.
    cuts += [xz(port(-47.7,44.6,SEAM-1,23.5,1.25),-1,3.05),
             xz(port(-3.5,33,SEAM-1,18.4,1.75),91,97)]
    for s in SIDES:
        for k in range(2 if s>0 else 0):
            cuts.append(xz(slash(s*(30.15+k*3.15),10.3,1.78,14.9,s*1.28,.48),-1,4.1))
        for k in range(2):
            cuts.append(yz(slash(4.9+3.95*k,10.3,2.18,16.7,2.08,.51),-81 if s<0 else 35,-75 if s<0 else 41))
        # The side slots are only a few millimeters across at the bridge.
        for k in range(11):
            start=22.1+5.57*k
            bottom=10.2
            dy=(28.25-bottom)*.285
            path=slash(start+5.15-dy,bottom,3.25,28.25-bottom,dy,.58)
            cuts.append(yz(path,-81 if s<0 else 35.8,-75.8 if s<0 else 41))
    for x in [-66.3,-60.3,-54.3,-48.3,-42.3,-36.3,-30.3,-24.3,15.9,20.3,24.7]:
        cuts.append(xz(slash(x,10,2.58,17.7,1.75),91.8,97))
    return minus(join(add),cuts).simplify(.0003)
def meshes():
    return [base(),lid(),badge()]
def tri(part):
    mesh=part.to_mesh()
    return trimesh.Trimesh(np.array(mesh.vert_properties[:,:3]), np.array(mesh.tri_verts),process=False)
