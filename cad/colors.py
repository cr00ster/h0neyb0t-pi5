"""Two-filament A1 project exporter. No print jobs are sent.
Profiles come from the included generic A1 project.
The 3MF parts use the same frame, with the seam defined by the CAD model.
"""
from front import *
from pathlib import Path
import io,uuid,os,subprocess,shutil,sys,xml.etree.ElementTree as ET
from PIL import Image, ImageDraw
from itertools import combinations
from xml.sax.saxutils import escape
from shapely.geometry import MultiPoint

COLORS=['#222933','#00DBBB']
NAMES_RGB=['Graphite black','Turquoise']
DIR=Path('Print')
DIR.mkdir(exist_ok=True)
APP='02.09.00.00'
def config(px,py):
    # Use the same generic printer and material presets as the archived print.
    template=Path(__file__).resolve().parents[1]/"print"/"h0neyb0t-Whole-Unit-A1.3mf"
    with ZipFile(template) as z:
        cfg=json.loads(z.read("Metadata/project_settings.config"))
    cfg.update({"wipe_tower_x":[str(px)],"wipe_tower_y":[str(py)]})
    return cfg

def diagonal(parts):
    return [(n,c,x.translate([0,-21.5,0]).rotate([0,0,-45])) for n,c,x in parts]
def mono(name,color,m):
    return [(name,color,m)]
def tri_data(m):
    t=tri(m)
    assert t.is_watertight and t.is_volume and t.is_winding_consistent and t.area_faces.min()>1e-11,(t.bounds,t.area_faces.min())
    return t
def image_for(bodies):
    k=5
    canvas=Image.new('RGB',(256*k,256*k),'#E4EAED')
    pn=ImageDraw.Draw(canvas)
    for i in range(0,257,16):
        pn.line((i*k,0,i*k,256*k),fill='#D5DDDF')
        pn.line((0,i*k,256*k,i*k),fill='#D5DDDF')
    for _,(x,y),vols in bodies:
        faces=[]
        for n,c,m in vols:
            mesh=tri(m)
            for t in mesh.triangles[mesh.face_normals[:,2]>.001]:
                faces.append((t[:,2].mean(),c,t))
        for z,c,t in sorted(faces,key=lambda e:e[0]):
            pn.polygon([(round((x+u)*k),round((256-y-v)*k)) for u,v,l in t],fill=COLORS[c-1])
    buf=io.BytesIO()
    canvas.resize((512,512),Image.Resampling.LANCZOS).save(buf,format='PNG')
    return buf.getvalue()
def trans(x=0,y=0,z=0):
    return '1 0 0 0 1 0 0 0 1 %.7f %.7f %.7f'%(x,y,z)
def project(dest,objects,tower=(39,55),title='h0neyb0t'):
    cfg=config(*tower)
    start='<?xml version="1.0" encoding="UTF-8"?>\n'
    xmlns='xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"'
    attrs=xmlns+' xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"'
    common='<model unit="millimeter" xml:lang="en-US" '+attrs+'>\n'
    head=(start+common+
          '<metadata name="Application">BambuStudio-'+APP+'</metadata>'
          '<metadata name="BambuStudio:3mfVersion">1</metadata>'
          '<metadata name="Designer">Chris Russell (@cr00ster) and the h1ve</metadata>'
          '<metadata name="Title">'+escape(title)+'</metadata>'
          '<metadata name="Description">Two-colour PETG. Graphite in slot 1, turquoise in slot 2. Select the real spools before slicing.</metadata><resources>\n')
    material='<basematerials id="900">'+''.join('<base name="%s" displaycolor="%sFF"/>'%(n,c) for n,c in zip(NAMES_RGB,COLORS))+'</basematerials>\n'
    res=[];build=[]; meshes=[];meta=[];ids=[];assemblies=[]
    idx=0; bounds=[]
    for oi,(name,(x,y),vols) in enumerate(objects):
        oid=idx+len(vols)+1
        comp=[]; mdl=['<object id="%d"><metadata key="name" value="%s"/><metadata key="extruder" value="%d"/>'%(oid,escape(name),vols[0][1])]
        points=[]
        for lab,col,m in vols:
            t=tri_data(m)
            points.append(t.vertices)
            idx+=1
            coord=''.join('<vertex x="%.7f" y="%.7f" z="%.7f"/>'%tuple(v) for v in t.vertices)
            polys=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in t.faces)
            meshes.append('<object id="%d" name="%s" type="model" pid="900" pindex="%d"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>\n'%(idx,escape(lab),col-1,coord,polys))
            comp.append('<component objectid="%d" transform="%s"/>'%(idx,trans()))
            mdl.append('<part id="%d" subtype="normal_part"><metadata key="name" value="%s"/><metadata key="extruder" value="%d"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><mesh_stat face_count="%d" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/></part>'%(idx,escape(lab),col,len(t.faces)))
        p=np.vstack(points)+[x,y,0]
        assert p[:,:2].min()>=3.9 and p[:,:2].max()<252.1 and abs(p[:,2].min())<1e-4,(name,p.min(axis=0),p.max(axis=0))
        bounds.append(MultiPoint(p[:,:2]).convex_hull)
        for p0,p1 in combinations(vols,2):assert abs((p0[2]^p1[2]).volume())<1.e-5
        res.append('<object id="%d" type="model" name="%s"><components>%s</components></object>\n'%(oid,escape(name),''.join(comp)))
        build.append('<item objectid="%d" transform="%s" printable="1"/>'%(oid,trans(x,y)))
        ids.append('<model_instance><metadata key="object_id" value="%d"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="%d"/></model_instance>'%(oid,oi+51))
        assemblies.append('<assemble_item object_id="%d" instance_id="0" transform="%s" offset="0 0 0"/>'%(oid,trans(x,y)))
        meta.append(''.join(mdl)+'</object>\n')
        idx=oid
    gap=min([p.distance(q) for p,q in combinations(bounds,2)],default=999)
    assert gap>3.94,gap
    th=image_for(objects)
    main=head+material+''.join(meshes+res)+'</resources><build>'+''.join(build)+'</build></model>'
    mc=start+'<config>'+''.join(meta)+'<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value="'+escape(title)+'"/><metadata key="locked" value="false"/><metadata key="thumbnail_file" value="Metadata/plate_1.png"/>'+''.join(ids)+'</plate><assemble>'+''.join(assemblies)+'</assemble></config>'
    with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=5) as zp:
        zp.writestr('[Content_Types].xml',start+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="png" ContentType="image/png"/><Default Extension="config" ContentType="application/octet-stream"/></Types>')
        zp.writestr('_rels/.rels',start+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/><Relationship Target="/Metadata/plate_1.png" Id="rel2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"/></Relationships>')
        zp.writestr('3D/3dmodel.model',main)
        zp.writestr('Metadata/model_settings.config',mc)
        zp.writestr('Metadata/project_settings.config',json.dumps(cfg,indent=2))
        zp.writestr('Metadata/plate_1.png',th)
        zp.writestr('Metadata/slice_info.config',start+'<config><header><header_item key="X-BBL-Client-Type" value="slicer"/><header_item key="X-BBL-Client-Version" value="'+APP+'"/></header></config>')
    with ZipFile(dest) as z:
        assert z.testzip() is None
        cfg=json.loads(z.read('Metadata/project_settings.config'))
        assert cfg['filament_colour']==COLORS
        raw=ET.fromstring(z.read('3D/3dmodel.model'))
        md=ET.fromstring(z.read('Metadata/model_settings.config'))
        slots=[]
        for obj,it,(_,pos,vols) in zip(md.findall('object'),raw.findall('.//{*}item'),objects,strict=True):
            assert it.get('objectid')==obj.get('id')
            for part,(nm,color,ref) in zip(obj.findall('part'),vols,strict=True):
                slot=int(part.find('metadata[@key="extruder"]').get('value'))
                o=raw.find('.//{*}object[@id="'+part.get('id')+'"]')
                assert slot==int(o.get('pindex'))+1==color
                slots.append(slot)
                v=np.array([[float(k.get(a)) for a in ['x','y','z']] for k in o.findall('.//{*}vertex')])
                f=np.array([[int(k.get(a)) for a in ['v1','v2','v3']] for k in o.findall('.//{*}triangle')])
                mesh=trimesh.Trimesh(v,f)
                assert mesh.is_volume and mesh.is_watertight and abs(mesh.volume-ref.volume())<.15
        print(dest.name,'filaments',slots,'gap',round(gap,2))
