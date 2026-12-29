"""Read-only secondary metrology. Cross-check real support, actual face normals, silhouette and light paths."""
import bpy
import json
import math
import sys
import hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view


def physical(ob,graph):
    e=ob.evaluated_get(graph)
    geo=e.to_mesh()
    try:
        M=e.matrix_world
        lowest=min((M@v.co).z for v in geo.vertices)*1000
        return lowest
    finally:e.to_mesh_clear()


def normal(ob,graph):
    e=ob.evaluated_get(graph)
    geo=e.to_mesh()
    try:
        bottom=min(v.co.z for v in geo.vertices)
        # Select a real, large bottom facet by vertex depth and area, not the object's rotation matrix.
        candidates=[p for p in geo.polygons if max(geo.vertices[i].co.z for i in p.vertices)-bottom<.00001]
        if not candidates:return dict(found=False)
        polygon=max(candidates,key=lambda p:p.area)
        n=(e.matrix_world.to_3x3().inverted().transposed()@polygon.normal).normalized()
        return dict(found=True,face=polygon.index,area_mm2=round(polygon.area*1e6,6),normal=list(n),
                    degrees_down=math.degrees(n.angle(Vector((0,0,-1)))))
    finally:e.to_mesh_clear()


def centreline(obj,graph):
    """Walk the circular rings of an evaluated, capped tube after deformation."""
    ev=obj.evaluated_get(graph);mesh=ev.to_mesh()
    try:
        # Blender may triangulate caps and duplicate their vertices. Identify the
        # two boundary loops on the quad strip, ignoring duplicated cap vertices.
        from collections import Counter
        edges=Counter(e for p in mesh.polygons if len(p.vertices)==4 for e in p.edge_keys)
        links=[set() for _ in mesh.vertices]
        boundary={}
        for (a,b),count in edges.items():
            links[a].add(b);links[b].add(a)
            if count==1:
                boundary.setdefault(a,set()).add(b);boundary.setdefault(b,set()).add(a)
        if any(len(n)!=2 for n in boundary.values()):return dict(available=False,reason="open edge")
        caps=[];remaining=set(boundary)
        while remaining:
            pending={min(remaining)};cap=set()
            while pending:
                a=pending.pop();cap.add(a)
                pending.update(boundary[a]-cap)
            caps.append(cap);remaining-=cap
        if len(caps)!=2 or len(caps[0])<6 or len(caps[0])!=len(caps[1]):
            return dict(available=False,reason="not a single circular tube")
        seen=set();ring=caps[0];centres=[];radii=[]
        while ring:
            if len(ring)!=len(caps[0]):return dict(available=False,reason="nonuniform section")
            seen.update(ring)
            points=[ev.matrix_world@mesh.vertices[v].co for v in sorted(ring)]
            point=Vector([math.fsum(p[i] for p in points)/len(points) for i in range(3)])
            centres.append(point*1000)
            radii.append(max((p-point).length for p in points)*1000)
            if ring==caps[-1]:break
            ring=set().union(*(links[v] for v in ring))-seen
        if len(seen)!=sum(bool(x) for x in links) or ring!=caps[-1]:return dict(available=False,reason="discontinuous tube")
        # Discrete circumradii from successive rings are observations, not a bound on a spline.
        samples=[]
        for j in range(1,len(centres)-1):
            u,v=centres[j-1]-centres[j],centres[j+1]-centres[j]
            double_area=u.cross(v).length
            if min(u.length,v.length)>.05 and double_area>1e-5:
                samples.append((u.length*v.length*(u-v).length/(2*double_area),j))
        # Only the side strip is tested. Blender can duplicate coincident cap vertices.
        mesh.calc_loop_triangles()
        faces=[tuple(t.vertices) for t in mesh.loop_triangles if len(mesh.polygons[t.polygon_index].vertices)==4]
        vertices=[ev.matrix_world@v.co for v in mesh.vertices]
        tree=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
        crossings=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(faces[a]).intersection(faces[b])]
        station=min(samples)[1] if samples else None
        lengths=[(a-b).length for a,b in zip(centres,centres[1:])]
        return dict(available=True,sections=len(centres),samples=len(samples),
                    min_sample_radius_mm=round(min(samples)[0],5) if samples else None,
                    station=station,arc_mm=round(sum(lengths[:station]),5) if station else None,
                    station_world_mm=[round(x,5) for x in centres[station]] if station else None,
                    adjacent_steps_mm=[round(x,6) for x in lengths[station-1:station+1]] if station else [],
                    max_section_mm=round(max(radii),5),self_intersections=len(crossings),
                    triangle_examples=sorted(crossings)[:3],side_triangles=len(faces),
                    mm_length=round(sum(lengths),4))
    finally:ev.to_mesh_clear()


def curve_check(obj,graph):
    original=centreline(obj,graph)
    if not original["available"]:return original
    shape=obj.data
    if any(s.type=="BEZIER" for s in shape.splines) and original["sections"]<=5000:
        initial=shape.resolution_u
        try:
            shape.resolution_u=min(64,2*initial)
            bpy.context.view_layer.update()
            extra=centreline(obj,bpy.context.evaluated_depsgraph_get())
            if extra.get("sections",0)>original["sections"]:original["refined"]=extra
        finally:
            shape.resolution_u=initial
            bpy.context.view_layer.update()
    return original


def opening_probe(host,tool,array,graph):
    # Sample the final host, using cutter coordinates only to locate the test.
    src=tool.data
    if not src.vertices:return
    lo=Vector([min(v.co[i] for v in src.vertices) for i in range(3)])
    hi=Vector([max(v.co[i] for v in src.vertices) for i in range(3)])
    step=Vector(array.constant_offset_displace)
    size=hi-lo
    if min(size)<=.000001 or abs(step.z)>.000001 or step.length<.000001:return
    T=tool.evaluated_get(graph).matrix_world.copy()
    body=host.evaluated_get(graph)
    inv=body.matrix_world.inverted()
    def cast(p,v):
        start=inv@(T@p)
        direction=(inv.to_3x3()@T.to_3x3()@v).normalized()
        hit,point,normal,face=body.ray_cast(start,direction)
        if not hit:return None
        return round((body.matrix_world@point-T@p).length*1000,5)
    reach=max(1.,body.dimensions.length*2+size.length)
    axes=[Vector(t) for t in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))]
    z=Vector((0,0,1));mid=(lo+hi)/2
    samples=[]
    for i in range(array.count):
        p=mid+i*step
        walls=[cast(p+z*offset,v) for offset in (-size.z*.075,0,size.z*.075) for v in axes]
        # Include off-centre rays so a single pinhole is not counted as an entire slot.
        axial=[cast(p+Vector((u*size.x,v*size.y,0))+z*reach,-z)
               for u,v in ((0,0),(-.28,0),(.28,0),(0,-.25),(0,.25))]
        enclosed=all(x is not None and 0<x<1000*size[j//2]*.7 for j,x in enumerate(walls[4:8]))
        samples.append(dict(index=i+1,axial_clear=axial.count(None),wall_hits=12-walls.count(None),
                   mid_wall_distances_mm=walls[4:8],through_sample=enclosed and all(x is None for x in axial)))
    center=mid+step*(array.count-1)*.5
    size2=Vector([size[i]+abs(step[i])*(array.count-1) for i in range(3)])
    metrics=dict(part=host.name,cutter=tool.name,pose="default",count=array.count,per_opening=samples,
                 through_samples=sum(q["through_sample"] for q in samples),wall_rays=12,axial_rays=5)
    return metrics,T,center,size2


def capture_macro(scene,dest,meta,T,center,size):
    import struct
    lens=bpy.data.cameras.new("Inspection")
    camera=bpy.data.objects.new("Inspection",lens)
    scene.collection.objects.link(camera)
    aim=T@center
    direction=(T.to_3x3()@Vector((.45,-.75,1.2))).normalized()
    width=max(.003,1.40*size.length*max(T.to_scale()))
    camera.location=aim+direction*max(.05,width*1.3)
    camera.rotation_euler=(-direction).to_track_quat("-Z","Y").to_euler()
    lens.type="ORTHO";lens.ortho_scale=width;lens.clip_start=.0001
    scene.camera=camera
    scene.render.resolution_x=960;scene.render.resolution_y=960
    scene.render.resolution_percentage=100
    scene.render.filepath=str(dest)
    scene.render.image_settings.file_format="PNG"
    scene.cycles.samples=24
    bpy.ops.render.render(write_still=True)
    raw=dest.read_bytes()
    pos=8;sha=hashlib.sha256()
    while pos<len(raw):
        n,k=struct.unpack_from(">I4s",raw,pos)
        if k==b"IDAT":sha.update(raw[pos+8:pos+8+n])
        pos+=n+12
    return dict(meta,file=dest.name,idat_sha256=sha.hexdigest(),width_mm=width*1000,
        camera_mm=list(camera.location*1000),target_mm=list(aim*1000))


def inspect_openings(objects,scene,output):
    candidates=[]
    for body in objects:
        for mod in body.modifiers:
            if mod.type!="BOOLEAN" or mod.operation!="DIFFERENCE" or not mod.show_render:continue
            tool=mod.object
            if not tool or tool.type!="MESH":continue
            arrays=[m for m in tool.modifiers if m.type=="ARRAY" and m.show_render]
            if len(arrays)!=1:continue
            arr=arrays[0]
            if arr.use_constant_offset and not arr.use_relative_offset and not arr.use_object_offset:
                candidates.append((body,tool,arr))
    out=[]
    for ob,tool,arr in sorted(candidates,key=lambda v:(-v[2].count,v[0].name,v[1].name)):
        if len(out)>=2:break
        sample=opening_probe(ob,tool,arr,bpy.context.evaluated_depsgraph_get())
        if not sample:continue
        dest=output/("macro%02d.png"%(len(out)+1))
        if dest.exists():raise ValueError("use empty evidence folder")
        out.append(capture_macro(scene,dest,*sample))
    return out


def travel_sweeps(scene,ctrl,task,base):
    """Move one input at a time and read actual post-constraint transforms in memory."""
    axes={}
    for obj in scene.objects:
        if not obj.animation_data or not any(c.type=="LIMIT_ROTATION" for c in obj.constraints):continue
        for fc in obj.animation_data.drivers:
            if fc.data_path!="rotation_euler" or len(fc.driver.variables)<2:continue
            sources={var.targets[0].data_path for var in fc.driver.variables}
            for key in base:
                if '["'+key+'"]' in sources:axes.setdefault(key,[]).append((obj,fc.array_index))
    spans={p["name"]:(p["low"],p["high"]) for p in task["controls"]}
    sensors=sorted({x["emitter"] for x in task["illumination"] if scene.objects[x["emitter"]].type=="MESH"})
    output={}
    for pose,values in task["poses"].items():
        row={}
        for key,watched in sorted(axes.items()):
            if not watched:continue
            low,high=spans[key]
            sequence=sorted({float(x) for x in (low,(3*low+high)/4,(low+high)/2,
                                               (low+3*high)/4,high,values.get(key,base[key]))})
            if type(ctrl[key]) is int:sequence=sorted({round(x) for x in sequence})
            angles={};planes={}
            for val in sequence:
                for name,prop in {**base,**values,key:val}.items():ctrl[name]=type(ctrl[name])(prop)
                ctrl.update_tag();bpy.context.view_layer.update()
                graph=bpy.context.evaluated_depsgraph_get()
                for ob,axis in watched:
                    actual=ob.evaluated_get(graph)
                    M=actual.matrix_world
                    if ob.parent:
                        M=ob.parent.evaluated_get(graph).matrix_world.inverted()@M
                    direction="XYZ"[axis]
                    radians=M.to_quaternion().to_swing_twist(direction)[1]
                    angles.setdefault(ob.name+"/"+direction,[]).append(round(math.degrees(radians),5))
                for name in sensors:
                    face=normal(scene.objects[name],graph)
                    planes.setdefault(name,[]).append([round(x,6) for x in face["normal"]] if face["found"] else None)
            row[key]=dict(input=sequence,local_twist_deg=angles,down_face_world_normals=planes)
        if row:output[pose]=row
    return output


def inspect(path,task,output):
    if (bpy.app.version!=(5,0,0) or bpy.app.online_access or
        bpy.context.preferences.filepaths.use_scripts_auto_execute):raise ValueError("offline data required")
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    ctrl=scene.objects[task.get("controller","CONTROL")]
    base={c["name"]:c["initial"] for c in task["controls"]}
    objects=[o for o in scene.objects if o.type in ("MESH","CURVE") and not o.hide_render and o.name!="StudioFloor"]
    results={}
    parts={o.name:dict(type=o.type,parent=o.parent.name if o.parent else None,
          material=[slot.material.name for slot in o.material_slots],collections=[g.name for g in o.users_collection],
          modifiers=[m.type for m in o.modifiers]) for o in objects}
    for pose,change in task["poses"].items():
        for name,value in {**base,**change}.items():ctrl[name]=type(ctrl[name])(value)
        ctrl.update_tag()
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        ground={o.name:physical(o,graph) for o in objects}
        key=min(ground,key=ground.get)
        normals={}
        for x in task["checks"]:
            if x.get("metric")=="axis_down" and x["pose"] in (pose,"*"):
                ob=scene.objects[x["a"]]
                if ob.type=="MESH":
                    v=normal(ob,graph)
                    if v["found"]:v["error_deg"]=abs(v["degrees_down"]-x["expected"])
                    v["tolerance_deg"]=x["tolerance"]
                    normals[ob.name]=v
        for x in task["illumination"]:
            if x["pose"]!=pose:continue
            ob=scene.objects[x["emitter"]]
            if ob.name not in normals and ob.type=="MESH":normals[ob.name]=normal(ob,graph)
        cameras={}
        for j,view in enumerate(task["views"],1):
            if view["pose"]!=pose:continue
            cam=scene.objects[f"View_{j:02d}"]
            visible=[]
            # World-space corners of all model parts, not the backdrop or the control empties.
            for ob in objects:
                ev=ob.evaluated_get(graph)
                coords=[world_to_camera_view(scene,cam,ev.matrix_world@Vector(c)) for c in ev.bound_box]
                visible.extend(x for x in coords if x.z>0)
            if not visible:raise ValueError("camera looks away from product")
            cameras[str(j)]=[round(x,5) for x in (
                min(c.x for c in visible),max(c.x for c in visible),min(c.y for c in visible),max(c.y for c in visible))]
        curves={o.name:curve_check(o,graph) for o in objects if o.type=="CURVE"}
        results[pose]=dict(lowest_mm=round(ground[key],6),support=key,planes=normals,curves=curves,
                           below_ground={k:round(v,5) for k,v in ground.items() if v<-.05},framing=cameras)
    sweeps=travel_sweeps(scene,ctrl,task,base)
    for name,value in base.items():ctrl[name]=type(ctrl[name])(value)
    ctrl.update_tag()
    bpy.context.view_layer.update()
    macros=inspect_openings(objects,scene,output)
    return dict(build=bpy.app.build_hash.decode(),source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        parts=parts,poses=results,macros=macros,travel_sweeps=sweeps)

if __name__=="__main__":
    source,plan,out=map(Path,sys.argv[sys.argv.index("--")+1:])
    out.write_text(json.dumps(inspect(source,json.loads(plan.read_bytes()),out.parent),ensure_ascii=False,indent=2,allow_nan=False),"utf8")
