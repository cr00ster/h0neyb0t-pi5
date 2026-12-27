from whole import *
from itertools import combinations
def clear(a,b,name='interference'):
    v=a^b
    if abs(v.volume())>1e-5:raise ValueError((name,v.volume(),v.bounding_box()))
def check_geometry(f,sled,cover,badge,g):
    face=installed(f)
    print('Bounding boxes',face.bounding_box(),sled.bounding_box(),g.bounding_box())
    assert np.allclose(face.bounding_box(),[-124.5,-4.4,-1.6,124.5,16.3,41.4])
    assert np.allclose(sled.bounding_box(),[-109.5,0,0,109.5,95,9])
    case=[sled,cover.translate([XPI,0,0]),badge.translate([XPI,0,0]),face]
    for v in case+[g]:
        assert v.status()==m.Error.NoError and len(v.decompose())==1,(v.status(),len(v.decompose()))
        t=tri_data(v)
        assert t.body_count==1 and t.is_volume
    for i,(a,b) in enumerate(combinations(case,2)):clear(a,b,'body pair '+str(i))
    def offset(v):return v.translate([XPI,0,0])
    pcb=box(-28,28,3.2,88.2,9,10.6)
    leads=[box(x-w/2,x+w/2,.2,21,10.6,z) for x,w,z in [(-17.8,16.4,24.65),(1.1,14.6,26.65),(19,14.6,26.65)]]
    board=join([pcb,box(-67.25,-28.1,-2.1,83,6.,22.),box(-8.,8.,72.5,91,6.4,9),
              box(-17,-7,86,89,9.,15.9),box(-21.25,21.25,24.,87.5,10.6,25.6)]+leads)
    heads=join([rod(x,y,2.9,32.2,34.05) for x,y in PILLARS])
    cables=[box(x-w/2,x+w/2,-36,end,z,z+h) for x,w,z,h,end in [
             (-57.5,11.5,9.8,8.,2.),(-40.4,20.5,9.5,11.2,-.4),
             (-17.8,16.,10.,14.,.10),(1.1,14.8,10.,8.,.18),(19.,14.8,10.,8.,.18)]]
    for item in case:
        clear(item,offset(board),'electronics')
        clear(item,offset(heads),'lid heads')
        for cab in cables:clear(item,offset(cab),'cable')
    for a,b in combinations(cables,2):clear(a,b,'plug separation')
    for x in POSTS:
        pilot=rod(x,POST_Y,1.319,3.6,POST_Z)
        clear(pilot,sled,'pilot')
        clear(rod(x,POST_Y,1.5,POST_Z,13.6),face,'M3 shank')
        tool=rod(x,POST_Y,3.5,13.61,65)
        for a in case:clear(a,tool,'head and driver')
    print('PASS panel, shell, mounting tabs, Pi, modeled adapter, all five ports, driver reach')
    rest=structure()
    for s in SIDES:
        for v in [face,rest,case[1],case[2],g]:
            if v is g:continue
            clear(v,box(105.9 if s>0 else -200,200 if s>0 else -105.9,STOP-GAP+.01,130.,-.01,48.),'rigid width')
        for h in [5.625,37.375]:
            # 13 mm diameter and 5.8 mm high head on the shelf.
            head=rod(s*118.26,h-FLOOR,6.5,0,5.8).rotate([90,0,0]).translate([0,STOP-GAP,0])
            for item in case:clear(head,item,'rail head')
        for d in np.linspace(0,3.75,11):
            shape=leaf(s,d)
            assert (shape^rest).volume()>100
            clear(shape^box(-112.,112.,0,80.5,-1,10),rest,'spring against deck')
            clear(shape,face,'spring against face')
        for width in (212,213.,214.,215.,216.):
            d=(SPAN-width)/2
            bent=leaf(s,d)
            assert abs(bent.bounding_box()[3 if s==1 else 0])-width/2 < .001
            clear(bent,box(-112 if s<0 else width/2+.01,-width/2-.01 if s<0 else 112.,-155,115,-1,34),'sliding path')
    print('PASS width sweep 212..216 in idealized flex positions, rail heads, sidewall path')
    for name,p in [('front',join([a for _,_,a in f])),('deck',zero(sled)),('cover',zero(cover.rotate([180,0,0]))),
                   ('badge',zero(badge)),('fit',zero(g))]:
        prev=None
        for z in np.arange(.1,p.bounding_box()[5],.2):
            now=p.slice(z)
            if prev is not None:
                for group in now.decompose():
                    assert (group^prev).area()>1.e-6,('unattached',name,z,group.bounds())
            prev=now
        print(name,'volume cm3',round(p.volume()/1000,2),'no detached layers')
    for file in DIR.glob('*.stl'):
        t=trimesh.load(file,process=True)
        print(file.name,t.extents.round(3),t.body_count)
        assert t.is_volume and t.is_watertight and t.is_winding_consistent
        if not file.name.startswith('Pair-'):assert t.body_count==1
    print('PASS STL, stack, part integrity')
if __name__=="__main__":
    check_geometry(*whole_files())
