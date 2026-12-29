"""Read a saved Blender workspace before changing selection, mode, pose or view."""
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

import bpy
import numpy as np


def check(ok,message):
    if not ok:raise ValueError(message)


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def values(items):
    return [round(float(x),6) for x in items]


def inspect(source,spec):
    check("FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=True,use_scripts=False),
          "workspace open failed")
    ctx=bpy.context
    scene=ctx.scene
    check(ctx.window and ctx.screen and ctx.workspace and not bpy.data.libraries and not bpy.data.texts
          and not bpy.data.actions and not any(bpy.utils.blend_paths(absolute=True,packed=False)),
          "unexpected workspace")
    views=[a for a in ctx.screen.areas if a.type=="VIEW_3D"]
    check(views,"no saved 3D area")
    area=max(views,key=lambda a:a.width*a.height)
    view=area.spaces.active
    window=next(r for r in area.regions if r.type=="WINDOW")
    rv=view.region_3d
    cam=view.camera if view.use_local_camera else scene.camera
    check(rv.view_perspective=="CAMERA" and cam and cam.type=="CAMERA" and
          cam==scene.camera and cam.data.type in ("ORTHO","PERSP"),"saved workspace is not in the scene camera")
    check(tuple(rv.view_camera_offset)==(0.,0.) and not view.local_view
          and not rv.use_clip_planes and window.width>0 and window.height>0,"unsupported crop, local view or clipping")
    controller=scene.objects[spec.get("controller","CONTROL")]
    dep=ctx.evaluated_depsgraph_get()
    camera=cam.evaluated_get(dep)
    rs=scene.render
    p=camera.calc_matrix_camera(dep,x=rs.resolution_x,y=rs.resolution_y,
                                 scale_x=rs.pixel_aspect_x,scale_y=rs.pixel_aspect_y)
    world=camera.matrix_world.normalized().inverted()
    def visible(obj):
        return obj.visible_get(view_layer=ctx.view_layer,viewport=view)
    parts={}
    hidden=[]
    visible_tools=[]
    tools=[]
    groups={}
    studio={}
    for obj in scene.objects:
        if obj.get("construction_tool",False):
            tools.append(obj.name)
            if visible(obj):visible_tools.append(obj.name)
            continue
        if obj.type not in ("MESH","CURVE"):continue
        if obj.users_collection and all(re.fullmatch(r"(?:\d+[ _-]+)?(?:Studio|影棚|摄影棚)",
                c.name,re.I) for c in obj.users_collection):
            studio[obj.name]=dict(collections=sorted(c.name for c in obj.users_collection),visible=visible(obj))
            continue
        if not visible(obj):hidden.append(obj.name)
        ev=obj.evaluated_get(dep)
        mesh=ev.to_mesh()
        try:
            xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
            check(len(xyz)>0,"empty evaluated part")
            mesh.vertices.foreach_get("co",xyz.ravel())
            m=np.array(world@ev.matrix_world)
            eye=xyz@m[:3,:3].T+m[:3,3]
            check(np.isfinite(eye).all(),"non-finite coordinates")
            clip=eye@np.array(p)[:,:3].T+np.array(p)[:,3]
            check((clip[:,3]>0).all(),"geometry behind camera")
            xy=clip[:,:2]/clip[:,3,None]*.5+.5
            depth=-eye[:,2]
            bounds=values([*xy.min(0),*xy.max(0)])
            parts[obj.name]=dict(camera_xy=bounds,nearest_m=round(float(depth.min()),6),
                farthest_m=round(float(depth.max()),6),vertices=len(xyz),visible=visible(obj))
            for collection in obj.users_collection:
                groups[collection.name]=groups.get(collection.name,0)+1
        finally:ev.to_mesh_clear()
    check(parts,"empty display")
    ranges=np.array([q["camera_xy"] for q in parts.values()])
    frame=values([*ranges[:,:2].min(0),*ranges[:,2:].max(0)])
    control=dict(name=controller.name,visible=visible(controller),selected=controller.select_get(),
                 active=ctx.active_object==controller,collections=sorted(g.name for g in controller.users_collection),
                 values={c["name"]:controller[c["name"]] for c in spec["controls"]})
    good=all(x["nearest_m"]>cam.data.clip_start and x["farthest_m"]<cam.data.clip_end
             and x["visible"] for x in parts.values())
    return dict(workspace=ctx.workspace.name,screen=ctx.screen.name,layer=ctx.view_layer.name,
        saved_window_px=[window.width,window.height],mode=rv.view_perspective,zoom=rv.view_camera_zoom,
        pan=values(rv.view_camera_offset),camera=cam.name,projection=cam.data.type,material_mode=view.shading.color_type,
        overlays=view.overlay.show_overlays,render_px=[rs.resolution_x,rs.resolution_y],camera_xy=frame,
        clip_m=values((cam.data.clip_start,cam.data.clip_end)),camera_matrix=[values(r) for r in cam.matrix_world],
        has_outliner=any(a.type=="OUTLINER" for a in ctx.screen.areas),controller=control,collections=groups,
        parts=parts,studio=studio,hidden_parts=sorted(hidden),tools=sorted(tools),visible_tools=sorted(visible_tools),
        complete=bool(good and min(frame[:2])>=0 and max(frame[2:])<=1 and not hidden and not visible_tools
            and control["visible"] and control["active"] and control["collections"]
            and all(abs(control["values"][c["name"]]-c["initial"])<1e-5 for c in spec["controls"])))


def main(args):
    mode,native,task,record=args
    check(mode=="workspace" and bpy.app.background and bpy.app.version==(5,0,0) and
          not bpy.app.online_access and not bpy.context.preferences.filepaths.use_scripts_auto_execute,
          "expected offline Blender factory launch")
    source,task,out=map(Path,(native,task,record))
    check(not out.exists() and not source.is_symlink() and not task.is_symlink(),"invalid file")
    before=sha(source),sha(task)
    spec=json.loads(task.read_bytes())
    check(source.name==spec["file"],"wrong native file")
    result=inspect(source.resolve(),spec)
    check((sha(source),sha(task))==before,"edited verification source")
    payload=dict(source_sha256=before[0],task_sha256=before[1],script_sha256=sha(Path(__file__)),
                 env=dict(build=bpy.app.build_hash.decode(),offline=True,autoexec=False,load_ui=True),saved=result)
    with out.open("x",encoding="utf8") as dst:
        json.dump(payload,dst,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    print("SAVED_VIEW_RECORDED",len(result["parts"]),result["complete"])


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
