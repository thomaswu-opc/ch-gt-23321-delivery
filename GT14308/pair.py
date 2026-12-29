"""One common-scale view of two control states, framed by evaluated vertices."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import re

import bpy
import numpy as np
from mathutils import Vector


def check(ok,reason):
    if not ok:raise ValueError(reason)


def sha(file):
    return sha256(file.read_bytes()).hexdigest()


def values(task,label):
    return {**{c["name"]:c["initial"]for c in task["controls"]},**task["poses"][label]}


def set_pose(ctrl,task,label):
    for name,value in values(task,label).items():
        if type(ctrl[name]) is int:
            check(float(value).is_integer(),"fractional control")
            ctrl[name]=int(value)
        else:ctrl[name]=float(value)
    ctrl.update_tag()
    bpy.context.view_layer.update()
    check(all(abs(ctrl[k]-v)<.0001 for k,v in values(task,label).items()),"control drift")
    return bpy.context.evaluated_depsgraph_get()


def caption(task,pose,label):
    initial,target=values(task,"default"),values(task,pose)
    state=values(task,label)
    names=[k for k in initial if initial[k]!=target[k]]
    check(names,"missing comparison states")
    parts=[]
    for name in names:
        clean=name.replace("_"," ")
        parsed=re.fullmatch(r"(.*) (mm|cm|deg|rad)",clean,re.I)
        unit=" "+parsed[2] if parsed else ""
        title=parsed[1] if parsed else clean
        parts.append(f"{title} = {state[name]:g}{unit}")
    return "      ".join(parts)


def flat(col,name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    out=tree.nodes.new("ShaderNodeOutputMaterial")
    emit=tree.nodes.new("ShaderNodeEmission")
    emit.inputs[0].default_value=(*col,1)
    tree.links.new(emit.outputs[0],out.inputs[0])
    return mat


def plane_item(scene,cam,geo,name,loc,material):
    obj=bpy.data.objects.new(name,geo)
    scene.collection.objects.link(obj)
    obj.matrix_world=cam.matrix_world.copy()
    obj.location=cam.matrix_world@Vector(loc)
    obj.visible_shadow=obj.visible_diffuse=obj.visible_glossy=False
    obj.visible_transmission=obj.visible_volume_scatter=False
    obj.data.materials.append(material)
    return obj


def projection(matrix,mesh):
    co=np.empty((len(mesh.vertices),3),dtype=np.float32)
    check(len(co)>0,"empty comparison mesh")
    mesh.vertices.foreach_get("co",co.ravel())
    transform=np.array(matrix)
    p=co@transform[:3,:3].T+transform[:3,3]
    check(np.isfinite(p).all(),"non-finite evaluated mesh")
    return p.min(0),p.max(0)


def side_projection(matrix,mesh):
    """Orthographic view along X. Compute contact on each individual YZ outline."""
    local=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get("co",local.ravel())
    transform=np.array(matrix)
    yz=(local@transform[1:3,:3].T+transform[1:3,3])*1000.
    check(np.isfinite(yz).all() and len(yz),"invalid support projection")
    lowest=yz[np.argmin(yz[:,1])]
    return dict(contact_yz_mm=[round(float(x),5) for x in lowest],
                y_limits_mm=[round(float(fn(yz[:,0])),5) for fn in (np.min,np.max)],
                count=len(yz))


def render(source,task,work,index):
    view=task["views"][index-1]
    target=view["pose"]
    check(view["ortho"]>0 and target!="default","orthographic variant required")
    check("FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),use_scripts=False,load_ui=False),
          "failed to reopen")
    scene=bpy.context.scene
    check(scene.unit_settings.system=="METRIC" and scene.unit_settings.scale_length==1
          and not bpy.data.libraries and not bpy.data.texts and not bpy.data.actions and
          not any(bpy.utils.blend_paths(absolute=True,packed=False)),"external data or wrong project")
    ctrl=scene.objects[task.get("controller","CONTROL")]
    cam=scene.objects["View_%02d"%index]
    check(cam.type=="CAMERA" and cam.data.type=="ORTHO" and cam["capture_pose"]==target,
          "not the selected camera")
    scene.camera=cam
    bpy.context.view_layer.update()
    materialized=[o for o in scene.objects if o.type in ("MESH","CURVE") and not o.hide_render
        and not o.get("construction_tool",False) and o.name not in ("StudioFloor","StudioCove")]
    check(materialized,"empty product")
    inv=cam.matrix_world.inverted()
    panels=[]
    ground={}
    for label in ("default",target):
        deps=set_pose(ctrl,task,label)
        required={q["a"] for q in task["checks"] if q["op"]=="test" and q["metric"]=="min_z"
                  and q["expected"]==0 and q["pose"] in ("*",label)}
        ground[label]={}
        meshes=[]
        bounds=[]
        for obj in materialized:
            ev=obj.evaluated_get(deps)
            mesh=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=False,depsgraph=deps)
            matrix=ev.matrix_world.copy()
            if obj.name in required:
                ground[label][obj.name]=side_projection(matrix,mesh)
            meshes.append((mesh,matrix))
            bounds.extend(projection(inv@matrix,mesh))
        pts=np.array(bounds)
        check(set(ground[label])==required,"ground witness missing")
        panels.append((meshes,pts.min(0),pts.max(0)))
    for o in materialized:o.hide_render=True
    for name in ("StudioFloor","StudioCove"):
        if scene.objects.get(name):scene.objects[name].visible_camera=False
    low=min(lo[1] for _,lo,hi in panels)
    high=max(hi[1] for _,lo,hi in panels)
    depth=min(lo[2] for _,lo,hi in panels)
    nearest=max(hi[2] for _,lo,hi in panels)
    span=max(hi[0]-lo[0] for _,lo,hi in panels)
    height=high-low
    check(span>.0001 and height>.0001 and nearest<0,"invalid evaluated envelope")
    full=float(max(span*2.28,height*1.6*1.25))
    axis=cam.matrix_world.to_3x3()
    centre=max(span*.563,full*.203)
    xaxis=axis@Vector((1,0,0))
    yaxis=axis@Vector((0,1,0))
    results=[]
    for j,(meshes,lo,hi) in enumerate(panels):
        offset=xaxis*((2*j-1)*centre-(lo[0]+hi[0])/2)
        for mesh,matrix in meshes:
            obj=bpy.data.objects.new("Evaluated variant",mesh)
            scene.collection.objects.link(obj)
            matrix.translation+=offset
            obj.matrix_world=matrix
        results.append(dict(width_px=round(float((hi[0]-lo[0])*3200/full),2),
                            height_px=round(float((hi[1]-lo[1])*3200/full),2)))
    check(centre+span/2<.49*full and all(max(k["width_px"]/1600,k["height_px"]/2000)>=.48 for k in results),
          "insufficient projected coverage")
    cam.location+=yaxis*((high+low)/2-full*.026)
    cam.data.ortho_scale=full
    cam.data.shift_x=cam.data.shift_y=0
    cam.data.clip_end=max(cam.data.clip_end,abs(depth)+full*2)
    bpy.context.view_layer.update()
    backdrop=bpy.data.meshes.new("Proof paper")
    backdrop.from_pydata([(-full,-full,0),(full,-full,0),(full,full,0),(-full,full,0)],[],[(0,1,2,3)])
    plane_item(scene,cam,backdrop,"Paper",(0,0,depth-full*.24),flat((.83,.824,.795),"Paper tone"))
    ink=flat((.025,.046,.064),"Type colour")
    labels=[caption(task,target,k)for k in ("default",target)]
    for j,label in enumerate(labels):
        font=bpy.data.curves.new("Actual controls","FONT")
        font.align_x=font.align_y="CENTER"
        font.body=label
        font.size=full*.014
        text=plane_item(scene,cam,font,"Control values",((2*j-1)*centre,-full*.266,depth-.1*full),ink)
        bpy.context.view_layer.update()
        evaluated=text.evaluated_get(bpy.context.evaluated_depsgraph_get())
        try:width=projection(cam.matrix_world.inverted()@text.matrix_world,evaluated.to_mesh())
        finally:evaluated.to_mesh_clear()
        factor=min(1.,full*.36/max(.00001,width[1][0]-width[0][0]))
        font.size*=factor
        check(font.size*3200/full>=19,"comparison label crowded")
    # Soft front fill is limited to this temporary comparison scene, shared by both states.
    lamp=bpy.data.lights.new("Comparison fill","AREA")
    lamp.shape="DISK"
    lamp.size=1.22*full
    lamp.energy=68*full*full
    light=bpy.data.objects.new("Comparison fill",lamp)
    scene.collection.objects.link(light)
    aim=cam.matrix_world@Vector((0,full*.045,(depth+nearest)/2))
    light.location=aim+axis@Vector((-.15*full,.31*full,.85*full))
    light.rotation_euler=(aim-light.location).to_track_quat("-Z","Y").to_euler()
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=48
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.018
    scene.render.resolution_x=3200
    scene.render.resolution_y=2000
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    image=work/f"{index:02d}.png"
    check(not image.exists(),"existing measurement")
    scene.render.filepath=str(image.resolve())
    bpy.context.view_layer.update()
    check("FINISHED" in bpy.ops.render.render(write_still=True) and image.is_file(),"failed render")
    return dict(index=index,poses=["default",target],labels=labels,controls=[values(task,k) for k in ("default",target)],
             side_orthographic_yz=ground,projection_direction=[-1,0,0],
             common_height_reference=True,framing="evaluated vertices",content_bounds_px=results,
             horizontal_mm=round(full*1000,5),objects_per_panel=len(materialized),fill_watts=round(lamp.energy,5),
             samples=48,device="CPU",width=3200,height=2000,sha256=sha(image))


def main(args):
    mode,native,spec,raw,index=args
    check(mode=="compare" and bpy.app.version==(5,0,0) and not bpy.app.online_access
          and not bpy.context.preferences.filepaths.use_scripts_auto_execute,"offline mode required")
    src,taskfile,out=Path(native),Path(spec),Path(raw)
    out.mkdir(parents=True,exist_ok=True)
    check(out.resolve()==out.absolute() and not src.is_symlink() and not taskfile.is_symlink(),"unsafe input")
    original,tasksha=sha(src),sha(taskfile)
    task=json.loads(taskfile.read_bytes())
    check(task["file"]==src.name and 1<=int(index)<=len(task["views"]),"wrong inputs")
    result=render(src,task,out,int(index))
    check(original==sha(src) and tasksha==sha(taskfile),"source drift")
    result.update(env=dict(build=bpy.app.build_hash.decode(),offline=True,autoexec=False),
        source_sha256=original,task_sha256=tasksha,script_sha256=sha(Path(__file__)))
    with (out/"compare.json").open("x",encoding="utf8")as f:
        json.dump(result,f,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":"))


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
