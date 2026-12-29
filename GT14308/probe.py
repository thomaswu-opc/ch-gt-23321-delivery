"""Supplementary measurements on disposable native projects, in two offline Blender processes."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import bpy
import numpy as np
from mathutils import Vector


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def env():
    check(bpy.app.version == (5, 0, 0) and not bpy.app.online_access and
          not bpy.context.preferences.filepaths.use_scripts_auto_execute, "offline 5.0.0 required")
    return dict(build=bpy.app.build_hash.decode(), offline=True, autoexec=False)


def update():
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()


def opened(path, task):
    env()
    check(path.is_file() and not path.is_symlink(), "missing project")
    check("FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False,
                                                use_scripts=False), "project did not open")
    env()
    scene = bpy.context.scene
    check(Path(bpy.data.filepath).resolve() == path.resolve() and len(bpy.data.scenes) == 1 and
          not bpy.data.libraries and not bpy.data.texts and not bpy.data.actions and
          not any(bpy.utils.blend_paths(absolute=True, packed=False)) and
          not any(i.source == "FILE" and not i.packed_file for i in bpy.data.images) and
          scene.unit_settings.system == "METRIC" and scene.unit_settings.scale_length == 1,
          "external data or units")
    bpy.context.preferences.filepaths.save_version = 0
    scene.cycles.device = "CPU"
    update()
    return scene, scene.objects[task.get("controller", "CONTROL")]


def values(task, pose):
    return {**{s["name"]:s["initial"] for s in task["controls"]}, **task["poses"][pose]}


def set_pose(ctrl, task, pose):
    for k, v in values(task, pose).items():
        if type(ctrl[k]) is int:
            check(float(v).is_integer(), "fractional integer control")
            ctrl[k] = int(v)
        else:
            ctrl[k] = float(v)
    ctrl.update_tag()
    return update()


def require_pose(ctrl, task, pose):
    for k, v in values(task, pose).items():
        check(abs(ctrl[k] - v) < 1e-5, "unexpected saved control " + k)


def points(ob, deps):
    obj = ob.evaluated_get(deps)
    mesh = obj.to_mesh()
    try:
        p = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        check(len(p) > 0, "empty " + ob.name)
        mesh.vertices.foreach_get("co", p.ravel())
        m = np.array(obj.matrix_world)
        return (p @ m[:3,:3].T + m[:3,3]) * 1000.
    finally:
        obj.to_mesh_clear()


def vec(x):
    return [round(float(v), 5) for v in x]


def bounds(p):
    return vec(p.min(axis=0)) + vec(p.max(axis=0))


def snapshot(scene, ctrl, task):
    deps = update()
    objects = {}
    ids = hashlib.sha256()
    refs = []
    for ob in sorted(scene.objects, key=lambda x:x.name):
        tick = ob.evaluated_get(deps)
        matrix = np.array(tick.matrix_world)
        entry = dict(origin_mm=vec(matrix[:3,3]*1000), basis=[vec(v) for v in matrix[:3,:3].T],
                     parent=ob.parent.name if ob.parent else "")
        if ob.type in ("MESH", "CURVE") and not ob.hide_render:
            p = points(ob, deps)
            entry["bounds_mm"] = bounds(p)
            entry["vertices"] = len(p)
            entry["mesh_sha256"] = hashlib.sha256(np.rint(p*10000).astype("<i8").tobytes()).hexdigest()
            ids.update(ob.name.encode() + b"\0" + entry["mesh_sha256"].encode())
        for mod in ob.modifiers:
            for slot in ("object", "offset_object", "mirror_object", "curve"):
                target = getattr(mod, slot, None)
                if isinstance(target,bpy.types.Object):
                    check(scene.objects.get(target.name) == target,"dangling modifier")
                    refs.append([ob.name, mod.type, slot, target.name])
            if mod.type in ("BOOLEAN", "HOOK"):
                check(mod.object is not None, "empty modifier reference")
            if mod.type == "ARRAY" and mod.use_object_offset:
                check(mod.offset_object is not None, "empty array reference")
        if ob.type in ("MESH", "CURVE", "EMPTY"):
            objects[ob.name] = entry
    return dict(controls={k:ctrl[k] for k in values(task, "default")}, geometry=ids.hexdigest(),
                modifier_references=refs, objects=objects)


def displacement(before, after):
    rows = {}
    check(before["objects"].keys() == after["objects"].keys(), "parts changed")
    for name, a in before["objects"].items():
        b = after["objects"][name]
        delta = np.subtract(b["origin_mm"], a["origin_mm"])
        u, v = np.array(a["basis"]), np.array(b["basis"])
        scales = np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1)
        cos = np.einsum("ij,ij->i", u, v) / np.maximum(scales, 1e-12)
        row = dict(delta_mm=vec(delta), translation_mm=round(float(np.linalg.norm(delta)), 5),
                   basis_change_deg=vec(np.rad2deg(np.arccos(np.clip(cos,-1.,1.)))))
        if "bounds_mm" in a:
            row["bounds_delta_mm"] = vec(np.subtract(b["bounds_mm"], a["bounds_mm"]))
            row["lowest_mm"] = b["bounds_mm"][2]
        rows[name] = row
    return rows


def materials():
    result = {}
    for mat in bpy.data.materials:
        if not mat.node_tree or not mat.users:
            continue
        found, edges, nodes, settings = set(), [], [], []
        stack = [n for n in mat.node_tree.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output]
        while stack:
            n = stack.pop()
            if n in found:
                continue
            found.add(n)
            nodes.append(n.type)
            if n.type in ("TEX_WAVE","TEX_NOISE","MAPPING","BUMP","MATH","TEX_COORD"):
                params={}
                for plug in n.inputs:
                    if not plug.is_linked and plug.name in ("Scale","Distance","Strength","Detail","Roughness"):
                        value=plug.default_value
                        params[plug.name]=round(value,8) if isinstance(value,float) else vec(value)
                for field in ("wave_type","bands_direction","operation"):
                    if hasattr(n,field):params[field]=getattr(n,field)
                if n.type=="TEX_COORD":
                    params["object"]=n.object.name if n.object else "self"
                settings.append([n.type,params])
            for plug in n.inputs:
                for link in plug.links:
                    if link.is_valid and not link.is_muted:
                        edges.append([link.from_node.type, link.from_socket.name, n.type, plug.name])
                        stack.append(link.from_node)
        if nodes:
            result[mat.name] = dict(active_nodes=sorted(nodes), edges=sorted(edges),settings=settings)
    return result


def world_array(scene, deps, name):
    """Check real vertices, independent of the driver's reported count."""
    ob = scene.objects[name]
    ev = ob.evaluated_get(deps)
    mod, = [m for m in ev.modifiers if m.type == "ARRAY"]
    step = np.asarray(ev.matrix_world.to_3x3() @ mod.constant_offset_displace)*1000.
    norm = float(np.linalg.norm(step))
    check(norm > .0001 and mod.use_constant_offset and not mod.use_relative_offset, "unsupported array step")
    p = points(ob, deps)
    mesh = ev.to_mesh()
    try:
        links = np.empty((len(mesh.edges), 2), dtype=np.int32)
        mesh.edges.foreach_get("vertices", links.ravel())
    finally:
        ev.to_mesh_clear()
    labels = np.arange(len(p))
    for _ in range(len(p)):
        old = labels.copy()
        np.minimum.at(labels, links[:,0], old[links[:,1]])
        np.minimum.at(labels, links[:,1], old[links[:,0]])
        labels = labels[labels]
        if np.array_equal(labels,old):
            break
    axis = step/norm
    blocks = [p[labels==i] for i in np.unique(labels)]
    blocks.sort(key=lambda part:float(part.mean(axis=0) @ axis))
    limits = [(float((b@axis).min()),float((b@axis).max())) for b in blocks]
    return dict(mesh_parts=len(blocks),modifier_count=mod.count,pitch_mm=round(norm,5),
                bounds_mm=[bounds(b) for b in blocks],axis=vec(axis),
                net_gaps_mm=[round(b[0]-a[1],5) for a,b in zip(limits,limits[1:])])


def array_break(scene, ctrl, task, state):
    trials = []
    marked = task["negative"]["obj"]
    seeds = sorted(task.get("driven_arrays",[]),key=lambda a:a["name"]!=marked)
    controls = set()
    for seq in seeds:
        key = seq["control"]
        if key in controls or state[key] == values(task,"default")[key]:
            continue
        ob = scene.objects[seq["name"]]
        mod, = [m for m in ob.modifiers if m.type=="ARRAY"]
        path = mod.path_from_id("count")
        curve, = [f for f in ob.animation_data.drivers if f.data_path==path]
        expected = int(state[key]+seq["offset"])
        reset = int(values(task,"default")[key]+seq["offset"])
        good = world_array(scene,update(),ob.name)
        check(not curve.mute and expected==good["mesh_parts"]==good["modifier_count"],"invalid array before trial")
        saved = mod.count
        try:
            curve.mute = True
            mod.count = reset
            ob.update_tag()
            broken = world_array(scene,update(),ob.name)
        finally:
            mod.count = saved
            curve.mute = False
            ob.update_tag()
            ctrl.update_tag()
            restored = world_array(scene,update(),ob.name)
        check(restored==good and broken["mesh_parts"]==reset and reset!=expected, "array trial inconclusive")
        trials.append(dict(object=ob.name, channel=path, control=key, expected=expected,
                           before=good, muted=broken, restored=restored, detected=True))
        controls.add(key)
    return trials


def radial_members(scene, deps):
    # Use actual post-modifier bore vertices and terminal profiles, never the controller reading.
    rows = {}
    for ob in scene.objects:
        if ob.type != "EMPTY" or not ob.animation_data or not any(
                f.data_path=="rotation_euler" and f.array_index==1 for f in ob.animation_data.drivers):
            continue
        children = [x for x in ob.children if x.type=="MESH" and not x.hide_render]
        if not children:
            continue
        guess = np.array(ob.evaluated_get(deps).matrix_world.translation)[[0,2]]*1000
        parts = {x.name:points(x,deps) for x in children}
        holes = []
        for key, p in parts.items():
            if not any(m.type=="BOOLEAN" and m.operation=="DIFFERENCE" for m in scene.objects[key].modifiers):
                continue
            xy = p[:,[0,2]]
            rad = np.linalg.norm(xy-guess,axis=1)
            ring = xy[rad <= rad.min()+.005]
            if len(ring)<12:
                continue
            fit = np.column_stack([2*ring,np.ones(len(ring))])
            sol, _, rank, _ = np.linalg.lstsq(fit,(ring*ring).sum(axis=1),rcond=None)
            c = sol[:2]
            dist = np.linalg.norm(ring-c,axis=1)
            if rank==3 and np.ptp(dist)<.01 and np.linalg.norm(c-guess)<.5:
                holes.append((key, c, float(dist.mean()), len(ring)))
        if not holes:
            continue
        key, c, radius, count = holes[0]
        def maxrad(verts):
            return float(np.linalg.norm(verts[:,[0,2]]-c,axis=1).max())
        blade = max(parts,key=lambda k:maxrad(parts[k]))
        p = parts[blade]
        m = maxrad(p)
        if m < radius*4:
            continue
        ends = p[np.linalg.norm(p[:,[0,2]]-c,axis=1)>=m-.01]
        direction = ends[:,[0,2]].mean(axis=0)-c
        direction /= np.linalg.norm(direction)
        projected = (p[:,[0,2]]-c)@direction
        cap = p[projected>=projected.max()-.002]
        tip = (cap[:,[0,2]].max(axis=0)+cap[:,[0,2]].min(axis=0))/2
        ray = tip-c
        span = np.vstack([v for v in parts.values() if maxrad(v)>radius*4])
        rows[ob.name] = dict(bore_part=key,bore_centre_xz_mm=vec(c),bore_samples=count,
            radius_mm=round(radius,5),axis_runout_mm=round(float(np.linalg.norm(c-guess)),5),
            tip_part=blade,tip_xz_mm=vec(tip),terminal_samples=len(cap),
            length_mm=round(float(np.linalg.norm(ray)),5),
            clockwise_from_z_deg=round(math.degrees(math.atan2(ray[0],ray[1]))%360,6)%360,
            axial_y_mm=vec([span[:,1].min(),span[:,1].max()]),swept_radius_mm=round(maxrad(span),5))
    return rows


def rotation_tests(scene, ctrl, task):
    # Changing a single variable target leaves every other contribution and control untouched.
    pose = task["negative"]["pose"]
    positive = radial_members(scene,update())
    trials = []
    for name, saved in positive.items():
        ob = scene.objects[name]
        for fc in ob.animation_data.drivers:
            if fc.data_path!="rotation_euler" or fc.array_index!=1 or len(fc.driver.variables)<2:
                continue
            for var in fc.driver.variables:
                t = var.targets[0]
                if t.id != ctrl or not ctrl.path_resolve(t.data_path):
                    continue
                old = t.data_path
                zero = "_probe_zero"
                check(zero not in ctrl,"control collision")
                try:
                    ctrl[zero] = 0.
                    t.data_path = '["_probe_zero"]'
                    ctrl.update_tag()
                    ob.update_tag()
                    broken = radial_members(scene,update())[name]
                finally:
                    t.data_path = old
                    del ctrl[zero]
                    ctrl.update_tag()
                    ob.update_tag()
                    restored = radial_members(scene,update())[name]
                check(saved == restored and fc.driver.is_valid, "rotation did not reset")
                a, b = [x["clockwise_from_z_deg"] for x in (saved,broken)]
                delta = abs((b-a+180)%360-180)
                trials.append(dict(object=name,omitted=old,original_deg=a,mutated_deg=b,
                                   delta_deg=round(delta,6),observed_change=delta>1e-4,restored=True))
    require_pose(ctrl,task,pose)
    return trials


def orientation(scene, deps):
    radial = radial_members(scene,deps)
    if not radial:
        return {}
    gaps = []
    keys = sorted(radial,key=lambda n:radial[n]["axial_y_mm"][0])
    for a,b in zip(keys,keys[1:]):
        gaps.append(dict(a=a,b=b,axial_gap_mm=round(radial[b]["axial_y_mm"][0]-radial[a]["axial_y_mm"][1],5)))
    centre = np.array([x["bore_centre_xz_mm"] for x in radial.values()]).mean(axis=0)
    candidates = {}
    for ob in scene.objects:
        if ob.type!="MESH" or ob.hide_render or not re.search("lens|glass|bezel|镜片|表圈|玻璃", ob.name, re.I):
            continue
        p = points(ob,deps)
        radius = np.linalg.norm(p[:,[0,2]]-centre,axis=1)
        # The intervals are conservative. Disjoint projections prove separation.
        y0,y1 = float(p[:,1].min()),float(p[:,1].max())
        candidates[ob.name] = dict(radial_mm=vec([radius.min(),radius.max()]),y_mm=vec([y0,y1]),
            clearances={name:dict(axial_mm=round(max(y0-v["axial_y_mm"][1],v["axial_y_mm"][0]-y1),5),
                      vertex_radial_margin_mm=round(float(radius.min())-v["swept_radius_mm"],5))
                      for name,v in radial.items()})
    return dict(members=radial, adjacent=gaps, envelope_bounds=candidates)


def ring_width(ob):
    raw = np.array([tuple(v.co) for v in ob.data.vertices])*1000
    r = np.linalg.norm(raw[:,:2],axis=1)
    return vec([r.min(),r.max(),np.ptp(r)])


def adjust_ring(scene):
    rings = [o for o in scene.objects if o.type=="MESH" and not o.hide_render
             and re.fullmatch(r"(?:[A-Za-z_]*[_.])?(?:bezel|rim|表圈|金属圈)",o.name,re.I)]
    if len(rings)!=1:
        return {}
    ob = rings[0]
    stats = ring_width(ob)
    if not (stats[0] > 1 and stats[2] > .1) or ob.data.users!=1:
        return {}
    for v in ob.data.vertices:
        r = math.hypot(v.co.x,v.co.y)*1000
        scale = 1 + (r-stats[0])/stats[2]/r
        v.co.x *= scale
        v.co.y *= scale
    ob.data.update()
    update()
    return dict(part=ob.name,raw_before_mm=stats,raw_wider_mm=ring_width(ob))


def array_inventory(scene, task):
    deps=update()
    return {s["name"]:world_array(scene,deps,s["name"]) for s in task.get("driven_arrays",[])}


def solid_sections(scene):
    """Sample opposite evaluated faces along interior normals. Never infer wall from a slider."""
    deps=update()
    result={}
    for ob in sorted(scene.objects,key=lambda x:x.name):
        mods=[m for m in ob.modifiers if m.type=="SOLIDIFY" and m.show_viewport]
        if ob.type!="MESH" or ob.hide_render or not mods:
            continue
        obj=ob.evaluated_get(deps)
        mat=obj.matrix_world
        normals=mat.to_3x3().inverted_safe().transposed()
        hits=[]
        # Large flat faces are less likely to sample bevels. Keep misses explicit.
        faces=sorted(obj.data.polygons,key=lambda f:(-f.area,f.index))[:32]
        for face in faces:
            if face.area<=1e-13 or face.normal.length<.99:continue
            c=face.center.copy()
            n=face.normal.copy().normalized()
            ok,point,other,index=obj.ray_cast(c-n*1e-6,-n)
            if not ok or index==face.index:continue
            opposition=(normals@n).normalized().dot((normals@other).normalized())
            if opposition>-.97:continue
            span=(mat@c-mat@point).length*1000
            if span>.001:hits.append(dict(faces=[face.index,index],from_mm=vec((mat@c)*1000),
                to_mm=vec((mat@point)*1000),distance_mm=round(span,5)))
        result[ob.name]=dict(modifiers=[dict(name=m.name,local_mm=round(m.thickness*1000,5),
                                          offset=round(m.offset,5)) for m in mods],
            faces_considered=len(faces),paired=len(hits),samples=hits,
            median_mm=round(float(np.median([p["distance_mm"] for p in hits])),5) if hits else None)
    return result


def surface_contacts(scene,state):
    """For repeated horizontals, sample contact within each projected overlap on the lower face."""
    deps=update()
    result={}
    def probe(name,origin,sign):
        obj=scene.objects[name].evaluated_get(deps)
        inv=obj.matrix_world.inverted_safe()
        ok,pos,_,_=obj.ray_cast(inv@origin,(inv.to_3x3()@Vector((0,0,sign))).normalized())
        return (obj.matrix_world@pos).z*1000 if ok else None
    for name in state["apertures"]:
        boards=state["arrays"][name]["bounds_mm"]
        rows=[]
        for index,box in enumerate(boards,1):
            pts=[]
            for key,obj in state["objects"].items():
                if key==name or "bounds_mm" not in obj:continue
                s=obj["bounds_mm"]
                left,bottom=max(s[0],box[0]),max(s[1],box[1])
                right,top=min(s[3],box[3]),min(s[4],box[4])
                if (right-left<.25 or top-bottom<.25 or s[5]<box[2]-2 or s[2]>=box[2]-.05
                    or s[5]-s[2]<1 or right-left>(box[3]-box[0])*.45):continue
                x,y=(left+right)/2,(bottom+top)/2
                upper=probe(name,Vector((x,y,box[2]-3))*.001,1)
                lower=probe(key,Vector((x,y,box[2]+3))*.001,-1)
                if upper is not None and lower is not None and abs(upper-box[2])<1.5 and abs(lower-upper)<=2:
                    pts.append(dict(part=key,xy_mm=vec([x,y]),under_mm=round(upper,5),
                                    support_mm=round(lower,5),gap_mm=round(upper-lower,5)))
            rows.append(dict(row=index,contacts=pts))
        result[name]=rows
    return result


def record(scene,ctrl,task):
    result = snapshot(scene,ctrl,task)
    result.update(radial=orientation(scene,update()),arrays=array_inventory(scene,task))
    result["apertures"]=aperture_samples(scene,result["arrays"])
    result["sections"]=solid_sections(scene)
    result["contacts"]=surface_contacts(scene,result)
    return result


def save(path):
    check(not path.exists(),"output exists")
    check("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()),compress=True,
          copy=True,relative_remap=False),"save failed")


def prepare(source,task,work):
    scene,ctrl=opened(source,task)
    require_pose(ctrl,task,"default")
    before=record(scene,ctrl,task)
    target=task["negative"]["pose"]
    set_pose(ctrl,task,target)
    changed=record(scene,ctrl,task)
    check(before["geometry"]!=changed["geometry"],"unchanged task")
    save(work/"edited.blend")
    ring=adjust_ring(scene) if changed["radial"] else {}
    if ring:
        ring["wider_geometry"]=snapshot(scene,ctrl,task)["geometry"]
        save(work/"wider.blend")
        ring["wider_sha256"]=sha(work/"wider.blend")
    return dict(before=before,changed=changed,task_pose=target,materials=materials(),ring=ring,
                edited_sha256=sha(work/"edited.blend"))


def reopened(work,task,prior):
    check(sha(work/"edited.blend")==prior["edited_sha256"],"edited copy changed")
    scene,ctrl=opened(work/"edited.blend",task)
    target=task["negative"]["pose"]
    require_pose(ctrl,task,target)
    # No parameter has been assigned in this process yet.
    first=record(scene,ctrl,task)
    check(first==prior["changed"],"edited file first-read drift")
    check(materials()==prior["materials"],"node graph drift")
    negative=array_break(scene,ctrl,task,first["controls"])
    omitted=rotation_tests(scene,ctrl,task)
    check(snapshot(scene,ctrl,task)["geometry"]==first["geometry"],"negative test leaked")
    radial_checks={}
    if first["radial"]:
        for pose in task["poses"]:
            radial_checks[pose]=radial_members(scene,set_pose(ctrl,task,pose))
    set_pose(ctrl,task,"default")
    check(record(scene,ctrl,task)==prior["before"],"full reset mismatch")
    ring=prior["ring"]
    if ring:
        check(sha(work/"wider.blend")==ring["wider_sha256"],"variation changed")
        scene,ctrl=opened(work/"wider.blend",task)
        require_pose(ctrl,task,target)
        name=ring["part"]
        compare=snapshot(scene,ctrl,task)
        check(compare["geometry"]==ring["wider_geometry"] and
              ring_width(scene.objects[name])==ring["raw_wider_mm"],"changed variant failed reopen")
        altered=[n for n,rec in compare["objects"].items() if rec!=first["objects"][n]]
        check(altered==[name] and abs(ring["raw_wider_mm"][2]-ring["raw_before_mm"][2]-1)<.002,
              "variation did not isolate ring")
        ring.update(reopened_mm=ring_width(scene.objects[name]),changed_parts=altered,
                    radial_unchanged=radial_members(scene,update())==first["radial"]["members"])
        scene,ctrl=opened(work/"edited.blend",task)
        check(snapshot(scene,ctrl,task)=={k:first[k] for k in ("objects","geometry","controls","modifier_references")},
              "original copy not recovered")
        ring["restored_mm"]=ring_width(scene.objects[name])
    return dict(first_read=first,delta=displacement(prior["before"],first),
                array_faults=negative,drive_faults=omitted,pose_vectors=radial_checks,
                first_read_matches=True,default_restored=True,ring_trial=ring)


def aperture_samples(scene, arrays):
    """Independent centre-section rays, with an evaluated mesh interval cross-check."""
    deps=update()
    result={}
    for name, item in arrays.items():
        bars=item["bounds_mm"]
        if not bars or item["axis"][2] < .999:
            continue
        x,y,z,u,v,w=bars[0]
        if min(u-x,v-y)<max(2.,2*(w-z)) or w-z<1.:
            continue
        pitch=item["pitch_mm"]
        samples=[]
        for j in range(len(bars)+1):
            level=(bars[j-1][5]+bars[j][2])/2 if 0<j<len(bars) else (
               (z+w-pitch)/2 if j==0 else (bars[-1][2]+bars[-1][5]+pitch)/2)
            c=Vector(((x+u)/2000,(y+v)/2000,level/1000))
            hits=[]
            for direction in ((-1,0,0),(1,0,0),(0,0,-1),(0,0,1)):
                ok,pt,_,_,obj,_=scene.ray_cast(deps,c,Vector(direction),distance=max(pitch,u-x)*.002)
                hits.append([obj.name,round((pt-c).length*1000,5)] if ok else None)
            def length(a,b):
                return round(hits[a][1]+hits[b][1],5) if hits[a] and hits[b] else None
            samples.append(dict(row=j+1,centre_mm=vec(c*1000),left_right_down_up=hits,
                                width_mm=length(0,1),height_mm=length(2,3)))
        result[name]=dict(section=samples,mesh_gaps_mm=item["net_gaps_mm"])
    return result


def plate(scene,cam,depth,full,labels):
    """Camera-visible sheet behind the two evaluations, with no effect on product lighting."""
    def unlit(name,rgb):
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        tree=mat.node_tree
        tree.nodes.clear()
        emit=tree.nodes.new("ShaderNodeEmission")
        emit.inputs[0].default_value=(*rgb,1.)
        tree.links.new(emit.outputs[0],tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
        return mat
    def link(key,data,loc,material):
        ob=bpy.data.objects.new(key,data)
        scene.collection.objects.link(ob)
        ob.matrix_world=cam.matrix_world.copy()
        ob.location=cam.matrix_world @ Vector(loc)
        ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=False
        ob.visible_transmission=ob.visible_volume_scatter=False
        ob.data.materials.append(material)
        return ob
    for name in ("StudioFloor","StudioCove"):
        if scene.objects.get(name):
            scene.objects[name].visible_camera=False
    mesh=bpy.data.meshes.new("ComparisonBackdrop")
    mesh.from_pydata([(-full,-full,0),(full,-full,0),(full,full,0),(-full,full,0)],[],[(0,1,2,3)])
    link("ComparisonBackdrop",mesh,(0,0,depth-full*.2),unlit("ComparisonPaper",(.82,.80,.76)))
    if labels:
        ink=unlit("DimensionInk",(.032,.056,.068))
        for idx,label in enumerate(labels):
            font=bpy.data.curves.new("Dimensions","FONT")
            font.align_x="CENTER"
            font.align_y="CENTER"
            font.body=label
            font.size=full*.011
            text=link("Dimensions",font,((2*idx-1)*full/4,-full*.28,depth-full*.12),ink)
            update()
            check(text.dimensions.x<full*.47,"dimension label clipped")


def comparison_caption(scene,task):
    apertures=aperture_samples(scene,array_inventory(scene,task))
    if not apertures:
        return ""
    rows=[v["section"] for v in apertures.values()]
    widths=[r["width_mm"] for col in rows for r in col]
    heights=[r["height_mm"] for col in rows for r in col]
    if None in widths+heights or len({len(col) for col in rows})!=1:
        return ""
    if max(widths)-min(widths)>.1 or max(heights)-min(heights)>.1:
        return ""
    return f"{len(rows)} COL    {len(rows[0])} ROWS      CLEAR  {np.mean(widths):.1f} x {np.mean(heights):.1f} mm"


def compare_view(source,task,work,index):
    """Render both evaluated poses in one temporary orthographic scene. Never save it."""
    scene,ctrl=opened(source,task)
    view=task["views"][index-1]
    pose=view["pose"]
    check(view.get("ortho",0)>0 and pose!="default" and values(task,pose)!=values(task,"default"),
          "comparison needs an altered orthographic view")
    cam=scene.objects["View_%02d"%index]
    check(cam.type=="CAMERA" and cam.data.type=="ORTHO" and cam["capture_pose"]==pose,"wrong comparison camera")
    parts=[o for o in scene.objects if o.type in {"MESH","CURVE"} and not o.hide_render and
           o.name not in ("StudioCove","StudioFloor") and not o.get("construction_tool",False)]
    check(parts,"no visible product")
    inv=cam.matrix_world.inverted()
    panels=[]
    captions=[]
    # Snapshot both evaluated meshes before hiding their source objects.
    for label in ("default",pose):
        graph=set_pose(ctrl,task,label)
        captions.append(comparison_caption(scene,task))
        boxes=[]
        copies=[]
        for ob in parts:
            ev=ob.evaluated_get(graph)
            mesh=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=False,depsgraph=graph)
            check(len(mesh.vertices)>0,"empty comparison mesh")
            copies.append((mesh,ev.matrix_world.copy()))
            boxes.extend([inv @ (ev.matrix_world @ Vector(corner)) for corner in ev.bound_box])
        p=np.array(boxes)
        panels.append((copies,p.min(0),p.max(0)))
    for ob in parts:
        ob.hide_render=True
    low=min(x[1][1] for x in panels)
    high=max(x[2][1] for x in panels)
    span=max(x[2][0]-x[1][0] for x in panels)
    height=high-low
    check(span>0 and height>0,"bad projected dimensions")
    full=max(span*2.24,height*1.6*1.22)
    xaxis=cam.matrix_world.to_3x3() @ Vector((1,0,0))
    yaxis=cam.matrix_world.to_3x3() @ Vector((0,1,0))
    for i,(entries,lo,hi) in enumerate(panels):
        offset=xaxis*((2*i-1)*full/4-(lo[0]+hi[0])/2)
        for mesh,mat in entries:
            copy=bpy.data.objects.new("Comparison",mesh)
            scene.collection.objects.link(copy)
            mat.translation+=offset
            copy.matrix_world=mat
    cam.location+=yaxis*((high+low)/2)
    cam.data.ortho_scale=full
    scene.camera=cam
    update()
    labels=captions if all(captions) else []
    plate(scene,cam,min(x[1][2] for x in panels),full,labels)
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=48
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.018
    scene.render.resolution_percentage=100
    scene.render.resolution_x=3200
    scene.render.resolution_y=2000
    scene.render.image_settings.file_format="PNG"
    image=work/("%02d.png"%index)
    check(not image.exists(),"existing image")
    scene.render.filepath=str(image.resolve())
    update()
    check("FINISHED" in bpy.ops.render.render(write_still=True) and image.is_file(),"render failed")
    return dict(index=index,poses=["default",pose],labels=labels,controls=[values(task,k) for k in ("default",pose)],
                objects_per_panel=len(parts),width=3200,height=2000,horizontal_mm=round(full*1000,5),
                common_height_reference=True,sha256=sha(image),samples=48,device="CPU")


def main(argv):
    mode, source, spec, directory = argv[:4]
    source, spec, work = Path(source), Path(spec), Path(directory)
    work.mkdir(exist_ok=True,parents=True)
    check(work.resolve()==work.absolute() and not source.is_symlink() and not spec.is_symlink(),"unsafe input")
    task=json.loads(spec.read_bytes())
    pins=dict(env=env(),source_sha256=sha(source),task_sha256=sha(spec),script_sha256=sha(Path(__file__)))
    if mode=="prepare":
        data=prepare(source,task,work)
    elif mode=="reopen":
        prior=json.loads((work/"prepare.json").read_bytes())
        check(all(prior[k]==v for k,v in pins.items()),"inconsistent probe inputs")
        data=reopened(work,task,prior)
    elif mode=="compare" and len(argv)==5:
        data=compare_view(source,task,work,int(argv[4]))
    else:
        raise ValueError("unknown measurement")
    check(sha(source)==pins["source_sha256"] and sha(spec)==pins["task_sha256"],"source changed")
    with (work/(mode+".json")).open("x",encoding="utf8") as out:
        json.dump(dict(**pins,**data),out,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":"))


if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
