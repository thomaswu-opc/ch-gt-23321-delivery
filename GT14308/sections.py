"""Independent radial cross-sections of hollow, axisymmetric native mesh parts."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json
import math
import sys

import bpy
from mathutils import Vector


def require(value, reason):
    if not value:
        raise ValueError(reason)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def circular_levels(mesh):
    # Discover a body of revolution by its rings in local coordinates, never by a part name.
    counts=Counter()
    for v in mesh.vertices:
        p=v.co
        r=math.hypot(p.x,p.y)
        if r>1e-6:
            counts[(round(p.z*1000,4),round(r*1000,4))]+=1
    rings=[(z,r) for (z,r),n in counts.items() if n>=12]
    levels=sorted({z for z,r in rings})
    if len(levels)<2 or len({r for z,r in rings})<2:
        return []
    intervals=sorted(((b-a,a,b) for a,b in zip(levels,levels[1:]) if b-a>.05),reverse=True)
    return intervals[:5]


def section(obj,z_mm):
    # Cast separately from the origin and from beyond the exterior, at the same station.
    # Reject a solid disk, a coincident hit, a sloping endcap, or non-opposed normals.
    world=obj.matrix_world
    extent=max(math.hypot(v[0],v[1]) for v in obj.bound_box)*1.25+.001
    origin=Vector((0,0,z_mm*.001))
    pairs=[]
    for angle in range(0,360,30):
        a=math.radians(angle)
        ray=Vector((math.cos(a),math.sin(a),0))
        hit_i,p_i,n_i,i=obj.ray_cast(origin,ray)
        hit_o,p_o,n_o,o=obj.ray_cast(origin+ray*extent,-ray)
        if not hit_i or not hit_o or i==o:continue
        if n_i.dot(n_o)>-.95 or abs(n_o.dot(ray))<.96 or abs(n_i.dot(ray))<.96:continue
        ri=(p_i-origin).dot(ray)
        ro=(p_o-origin).dot(ray)
        if not 0<ri<ro-1e-6:continue
        # A ray spanning two disconnected annuli is not a wall. The next surface
        # outward from the inside must be the same boundary as the exterior hit.
        again,p_far,_,_=obj.ray_cast(p_i+ray*1e-6,ray)
        if not again or (p_far-p_o).length>5e-6:continue
        to_mm=lambda p:[round(float(x)*1000,5) for x in p]
        pairs.append(dict(azimuth_deg=angle,inner_face=i,outer_face=o,
            inner_local_mm=to_mm(p_i),outer_local_mm=to_mm(p_o),
            inner_radius_mm=round(ri*1000,5),outer_radius_mm=round(ro*1000,5),
            wall_mm=round((world.to_3x3()@(p_o-p_i)).length*1000,5)))
    if not pairs:return None
    values=[q["wall_mm"] for q in pairs]
    return dict(local_z_mm=round(z_mm,5),sampled=12,paired=len(pairs),
                range_mm=[min(values),max(values)],readings=pairs)


def sections(scene):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    results={}
    for part in sorted(scene.objects,key=lambda q:q.name):
        if part.type!="MESH" or part.hide_render:continue
        levels=circular_levels(part.data)
        if not levels:continue
        obj=part.evaluated_get(deps)
        rows=[]
        for width,lo,hi in levels:
            # Include midspan and a few internal stations away from bevels.
            grid=[lo+width*step/100 for step in (25,35,45,50,55,65,75)]
            # Use the longest central interval with opposed inner and outer surfaces.
            for station in grid:
                record=section(obj,station)
                if record and record["paired"]>=8:
                    rows.append(record)
            if rows:break
        if rows:
            results[part.name]=dict(local_axis="Z",interval_mm=[lo,hi],
                reference="evaluated cross-section, millimetres",stations=rows)
    return results


def main(args):
    mode,source,spec,dest=args
    require(mode=="section" and bpy.app.version==(5,0,0) and not bpy.app.online_access and
            not bpy.context.preferences.filepaths.use_scripts_auto_execute,"offline Blender 5 required")
    path,task,out=Path(source),Path(spec),Path(dest)
    out.mkdir(exist_ok=True,parents=True)
    require(out.resolve()==out.absolute() and not path.is_symlink() and not task.is_symlink(),"unsafe input")
    native,tasksha=sha(path),sha(task)
    require(json.loads(task.read_bytes())["file"]==path.name,"wrong native input")
    require("FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),use_scripts=False),"cannot open source")
    data=sections(bpy.context.scene)
    require(sha(path)==native and sha(task)==tasksha,"input changed")
    result=dict(source_sha256=native,task_sha256=tasksha,script_sha256=sha(Path(__file__)),
             env=dict(build=bpy.app.build_hash.decode(),offline=True,autoexec=False),radial_sections=data)
    with (out/"section.json").open("x",encoding="utf8") as f:
        json.dump(result,f,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
