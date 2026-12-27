from whole import *
import re
from copy import deepcopy
core='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ET.register_namespace('',core)
def assemble():
    whole_files()
    names=['00-Shelf-fit','01-h0neyb0t-front','02-Sled-and-cover']
    xys=[(0,0),(307.2,0),(0,-307.2)]
    thumbs=[]
    for k,(n,(dx,dy)) in enumerate(zip(names,xys)):
        with ZipFile(DIR/(n+'.3mf')) as z:
            main=ET.fromstring(z.read('3D/3dmodel.model'))
            model=ET.fromstring(z.read('Metadata/model_settings.config'))
            thumbs.append(z.read('Metadata/plate_1.png'))
            if k==0:
                data={a:z.read(a) for a in z.namelist()}
                cfg=json.loads(data['Metadata/project_settings.config'])
                cfg.update({'wipe_tower_x':['26','36','17'],'wipe_tower_y':['205','51','182']})
                merged=deepcopy(main); merged.find('{*}build').clear()
                res=merged.find('{*}resources')
                for o in res.findall('{*}object'):res.remove(o)
                merged.find('{*}metadata[@name="Title"]').text='h0neyb0t A1'
                mo=ET.Element('config')
                plates=[]; asm=ET.Element('assemble')
        def plus(o,key):
            o.set(key,str(int(o.get(key))+100*k))
        def shift(o):
            a=o.get('transform').split()
            a[-3]=str(float(a[-3])+dx)
            a[-2]=str(float(a[-2])+dy)
            o.set('transform',' '.join(a))
        for ob in main.findall('./{*}resources/{*}object'):
            plus(ob,'id')
            for sub in ob.findall('./{*}components/{*}component'):plus(sub,'objectid')
            res.append(ob)
        for item in main.findall('./{*}build/{*}item'):
            plus(item,'objectid');shift(item);merged.find('{*}build').append(item)
        for ob in model.findall('object'):
            plus(ob,'id')
            for part in ob.findall('part'):plus(part,'id')
            mo.append(ob)
        for ob in model.findall('assemble/assemble_item'):
            plus(ob,'object_id');shift(ob);asm.append(ob)
        plate=model.find('plate')
        for a in plate.findall(".//metadata"):
            key=a.get('key')
            if key in ['object_id','identify_id']:plus(a,'value')
            if key=='plater_id':a.set('value',str(k+1))
            if key=='plater_name':a.set('value',['01   Shelf fit','02   h0neyb0t front','03   Sled and turbine lid'][k])
            if key=='thumbnail_file':a.set('value','Metadata/plate_%d.png'%(k+1))
        plates.append(plate)
    for p in plates:mo.append(p)
    mo.append(asm)
    raw=ET.tostring(merged,encoding='utf-8',xml_declaration=True).replace(b'<model ',b'<model xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" ')
    data['3D/3dmodel.model']=raw
    data['Metadata/model_settings.config']=ET.tostring(mo,encoding='utf-8',xml_declaration=True)
    data['Metadata/project_settings.config']=json.dumps(cfg,indent=4)
    src=DIR/'h0neyb0t-Whole-Unit.3mf'
    with ZipFile(src,'w',ZIP_DEFLATED) as z:
        for a,v in data.items():z.writestr(a,v)
        for i in [2,3]:z.writestr('Metadata/plate_%d.png'%i,thumbs[i-1])
    return src,thumbs

if __name__ == "__main__":
    print("Exported",assemble()[0])
