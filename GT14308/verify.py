"""Independent native GT evaluator for Blender 5.0. Run in factory, offline, auto-execution disabled."""
import bpy
import sys
import json
import hashlib
import math
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter


def check(value,message):
    if not value:raise ValueError(message)


def read(p):
    return json.loads(p.read_bytes())


def write(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2),"utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def env():
    check(bpy.app.version==(5,0,0) and not bpy.app.online_access and
          not bpy.context.preferences.filepaths.use_scripts_auto_execute,"require offline Blender 5.0.0, no autoexec")
    return dict(version=bpy.app.version_string,build=bpy.app.build_hash.decode(),
                offline=True,autoexec=False,device="CPU")


def open_native(path):
    global S,ctrl
    env()
    check(not path.is_symlink() and path.is_file(),"input")
    check("FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False),
          "native project did not open")
    env()
    check(Path(bpy.data.filepath).resolve()==path.resolve(),"wrong file")
    S=bpy.context.scene
    ctrl=S.objects[task.get("controller","CONTROL")]
    check(ctrl.type=="EMPTY" and not ctrl.hide_select and ctrl.visible_get(),"controller not editable")
    check(S.unit_settings.system=="METRIC" and S.unit_settings.length_unit=="MILLIMETERS"
          and S.unit_settings.scale_length==1,"physical scale")
    check(len(bpy.data.scenes)==1 and not bpy.data.libraries and not bpy.data.actions
          and not bpy.data.texts and not bpy.data.sounds and not bpy.data.movieclips and not bpy.data.fonts.get("External"),
          "unexpected external or executable resource")
    check(not any(bpy.utils.blend_paths(absolute=True,packed=False)) and
          not any(i.source=="FILE" and not i.packed_file for i in bpy.data.images),"unpacked resources")
    bpy.context.preferences.filepaths.save_version=0
    S.cycles.device="CPU"
    bpy.context.view_layer.update()


def architecture():
    all_drivers=[];constraints=[];mods=[];mats=set()
    inspected={"material_slots":[],"constraints":[],"driver_targets":[]}
    for ob in S.objects:
        check(not (ob.library or ob.override_library),"linked object "+ob.name)
        for c in ob.constraints:
            check(c.is_valid and not c.mute and c.influence>0,"inactive constraint "+ob.name)
            constraints.append((ob.name,c.type))
            inspected["constraints"].append([ob.name,c.name,c.type])
        for m in ob.modifiers:
            check(m.show_render and m.show_viewport,"disabled modifier "+ob.name)
            if m.type in ("BOOLEAN","HOOK"):check(m.object and m.object.name in S.objects,"missing modifier target")
            mods.append((ob.name,m.type))
        if ob.animation_data:
            for fc in ob.animation_data.drivers:
                d=fc.driver
                check(fc.is_valid and not fc.mute and d.is_valid and d.is_simple_expression and
                      len(d.variables)>0,"invalid driver "+ob.name)
                for v in d.variables:
                    check(v.type=="SINGLE_PROP" and len(v.targets)==1 and v.targets[0].id==ctrl,"wrong driver target")
                    ctrl.path_resolve(v.targets[0].data_path)
                    inspected["driver_targets"].append([ob.name,fc.data_path,fc.array_index,v.name,
                                                         ctrl.name,v.targets[0].data_path])
                all_drivers.append((ob.name,fc.data_path,fc.array_index,d.expression))
        if ob.type not in ("MESH","CURVE"):continue
        check(len(ob.material_slots)>0,"missing material "+ob.name)
        for index,slot in enumerate(ob.material_slots):
            mat=slot.material
            check(mat and mat.node_tree and any(n.type=="OUTPUT_MATERIAL" and n.is_active_output
                  and n.inputs["Surface"].is_linked for n in mat.node_tree.nodes),"missing surface "+ob.name)
            mats.add(mat.name)
            inspected["material_slots"].append([ob.name,index,mat.name])
        check(not ob.hide_render or ob.get("construction_tool",False),"hidden geometry "+ob.name)
    check(all_drivers and mats and len(S.objects)>5,"uneditable geometry")
    # Each entry is appended only after its check succeeded. Any failure above
    # aborts this evaluation with the actual object name. Reopen compares the full logs.
    audit={k:dict(checked=len(v),verified=sorted(v),exceptions=[]) for k,v in inspected.items()}
    return dict(objects=len(S.objects),types=dict(Counter(o.type for o in S.objects)),audit=audit,
                collections=sorted(c.name for c in bpy.data.collections if len(c.objects)),
                materials=sorted(mats),drivers=sorted(all_drivers),constraints=sorted(constraints),
                modifiers=sorted(mods),unpacked=0,actions=0,
                **({"controller":ctrl.name} if "controller" in task else {}))


def values(pose):
    return {**{x["name"]:x["initial"] for x in task["controls"]},**task["poses"][pose]}


def assign(name,value):
    if any(b["control"]==name for b in task.get("driven_arrays",())):
        check(type(ctrl[name]) is int and type(value) in (int,float) and float(value).is_integer(),
              "integer count control required "+name)
        ctrl[name]=int(value)
    else:
        ctrl[name]=float(value)


def apply(pose):
    target=values(pose)
    for spec in task["controls"]:
        name=spec["name"]
        meta=ctrl.id_properties_ui(name).as_dict()
        check(name in ctrl and abs(spec["low"]-meta["min"])<1e-5 and abs(spec["high"]-meta["max"])<1e-5
              and spec["low"]<=target[name]<=spec["high"],"control bounds "+name)
        assign(name,target[name])
    ctrl.update_tag()
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()


def evaluated(name,deps):
    return S.objects[name].evaluated_get(deps)


def points(name,deps):
    ob=evaluated(name,deps)
    check(ob.type in ("MESH","CURVE"),"mesh or curve required "+name)
    geo=ob.to_mesh()
    try:
        check(len(geo.vertices) and len(geo.polygons),"empty evaluated mesh "+name)
        pos=[ob.matrix_world@v.co for v in geo.vertices]
        check(all(math.isfinite(a) for v in pos for a in v),"invalid vertex")
        return pos,[tuple(p.vertices) for p in geo.polygons]
    finally:ob.to_mesh_clear()


def inventory(deps):
    signatures={}
    for ob in sorted(S.objects,key=lambda x:x.name):
        if ob.type not in ("MESH","CURVE") or ob.hide_render or ob.name=="StudioFloor":continue
        pts,faces=points(ob.name,deps)
        h=hashlib.sha256()
        for v in pts:h.update(("%.7f,%.7f,%.7f;"%tuple(v)).encode())
        signatures[ob.name]=(len(pts),len(faces),h.hexdigest())
    check(len(signatures)>=3,"too few distinct editable components")
    return signatures


def axis(ob):
    return (ob.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()


def measure(deps,t):
    k=t["metric"];a=evaluated(t["a"],deps)
    b=evaluated(t["b"],deps) if t["b"] else None
    origin=a.matrix_world.translation
    if k in ("x","y","z"):return origin["xyz".index(k)]*1000
    if k in ("dx","dy","dz","distance"):
        d=b.matrix_world.translation-origin
        return 1000*(d.length if k=="distance" else d["xyz".index(k[1])])
    if k=="axis_down":return math.degrees(axis(a).angle(Vector((0,0,-1))))
    if k=="parallel":
        v=math.degrees(axis(a).angle(axis(b)))
        return min(v,180-v)
    if k in ("recess_top","recess_bottom"):
        pts,faces=points(a.name,deps)
        inverse=a.matrix_world.inverted()
        local=[inverse@p for p in pts]
        sign=1 if k=="recess_top" else -1
        face=max(v.z*sign for v in local)
        tree=BVHTree.FromPolygons(local,faces,all_triangles=False)
        hit,_,_,_=tree.ray_cast(Vector((0,0,sign*(face+.01))),Vector((0,0,-sign)))
        check(hit is not None,"through hole has no recessed bottom "+a.name)
        # BVH tests are in object space. The actual axial depth includes
        # every transformation in the evaluated parent hierarchy.
        axis_length=(a.matrix_world.to_3x3()@Vector((0,0,1))).length
        check(math.isfinite(axis_length) and axis_length>0,"degenerate depth axis")
        return (face-hit.z*sign)*1000*axis_length
    if k in ("min_z","max_z","size_x","size_y","size_z"):
        pts,_=points(a.name,deps)
        coords=[p["xyz".index(k[-1])]*1000 for p in pts]
        if k=="min_z":return min(coords)
        if k=="max_z":return max(coords)
        return max(coords)-min(coords)
    raise ValueError("unsupported metric "+k)


def separation(deps,a,b):
    def mesh(key):
        ob=S.objects[key]
        check(ob.type in ("MESH","CURVE") and not ob.hide_render,"invalid clearance pair")
        vertices,faces=points(key,deps)
        return BVHTree.FromPolygons(vertices,faces,all_triangles=False),vertices
    (A,va),(B,vb)=mesh(a),mesh(b)
    conflicts=len(A.overlap(B))
    if conflicts:return dict(surface_intersections=conflicts,enclosed=False,passed=False)
    # A closed component wholly inside another can have zero intersecting faces.
    def enclosed(tree,point):
        count=0
        for delta in ((.372,.499,.712),(-.517,.914,-.623),(.725,-.821,-.196)):
            d=Vector(delta).normalized();origin=point;hits=0
            for _ in range(60):
                location,normal,_,_=tree.ray_cast(origin,d)
                if location is None:break
                hits+=1;origin=location+d*1e-7
            count+=hits%2
        return count==3
    contained=enclosed(A,vb[0]) or enclosed(B,va[0])
    # The distance between enclosing boxes is a lower bound; the nearest vertex-to-face
    # observation is an upper bound. Neither is misreported as exact edge-to-edge clearance.
    gaps=[]
    for k in range(3):
        x=[v[k] for v in va];y=[v[k] for v in vb]
        gaps.append(max(0,min(x)-max(y),min(y)-max(x)))
    lower=math.sqrt(sum(v*v for v in gaps))
    upper=min(min(tree.find_nearest(v)[3] for v in verts[::max(1,len(verts)//240)])
              for tree,verts in ((A,vb),(B,va)))
    return dict(surface_intersections=0,enclosed=contained,passed=not contained,
         bbox_lower_mm=round(max(0,lower*1000-.0001),6),sample_upper_mm=round(upper*1000+.0001,6))


def fit(deps,spec):
    outer,inner=spec["outer"],spec["inner"]
    holder=evaluated(outer,deps)
    check(outer!=inner and not holder.hide_render and not S.objects[inner].hide_render
          and 0<=spec["gap"]<=1000,"fit definition")
    frame=holder.matrix_world
    a,fa=points(outer,deps)
    b,fb=points(inner,deps)
    A=BVHTree.FromPolygons(a,fa,all_triangles=False)
    B=BVHTree.FromPolygons(b,fb,all_triangles=False)
    conflicts=len(A.overlap(B))
    inv=frame.inverted()
    z=[(inv@p).z for p in a]
    low,high=min(z),max(z)
    minimum=spec.get("engagement_mm",0)
    check(type(minimum) in (int,float) and math.isfinite(minimum) and 0<=minimum<=1e6,
          "invalid engagement threshold")
    axial_mm=(frame.to_3x3()@Vector((0,0,1))).length*1000
    check(math.isfinite(axial_mm) and axial_mm>0 and high>low,"degenerate bearing")
    other=[(inv@p).z for p in b]
    start=max(low,min(other));end=min(high,max(other))
    overlap=max(0,end-start)*axial_mm
    evidence=dict(measured_engagement_mm=round(overlap,6),sampling="through")
    if minimum:
        # Telescoping parts must have continuous axial coverage. Two
        # disconnected collars with an empty interval cannot count as a pin.
        def continuous(values,faces):
            limit=start
            spans=sorted((min(values[i] for i in f),max(values[i] for i in f)) for f in faces)
            for first,last in spans:
                if last<limit:continue
                if (first-limit)*axial_mm>1e-4:return False
                limit=max(limit,last)
                if (end-limit)*axial_mm<=1e-4:return True
            return False
        evidence.update(sampling="engaged",axial_range_mm=[round(start*axial_mm,6),round(end*axial_mm,6)],
                        continuous=bool(end>start and continuous(z,fa) and continuous(other,fb)))
        if not evidence["continuous"] or overlap+1e-4<minimum:
            return dict(spec,**evidence,surface_intersections=conflicts,sections=[],passed=False)
        low,high=start,end
    sections=[]
    for fraction in (.025,.15,.50,.85,.975):
        origin=frame@Vector((0,0,low+fraction*(high-low)))
        margins=[];centred=True;inner_radius=[];hole_radius=[];annulus=0;walls=[]
        for j in range(48):
            angle=j*math.tau/48
            ray=(frame.to_3x3()@Vector((math.cos(angle),math.sin(angle),0))).normalized()
            wall,wn,_,da=A.ray_cast(origin,ray)
            core,cn,_,db=B.ray_cast(origin,ray)
            if wall is None or core is None:
                centred=False;continue
            # For a solid pin we first exit its material. For a nested annular
            # bushing we first *enter* the bore and then exit the outside wall.
            # It must enclose the axis on every ray, not just be a nearby object.
            if cn.dot(ray)<-.01:
                entry=db
                end,n,_,_=B.ray_cast(core+ray*1e-7,ray)
                if end is None or n.dot(ray)<.01:
                    centred=False;continue
                db=(end-origin).dot(ray)
                if db<=entry+1e-7:
                    centred=False;continue
                annulus+=1;walls.append((db-entry)*1000)
            elif cn.dot(ray)<.01:centred=False
            if wn.dot(ray)>=-.01:centred=False
            margins.append((da-db)*1000)
            inner_radius.append(db*1000);hole_radius.append(da*1000)
        # Diametrically opposed chords estimate the centre offset in this cross section.
        # Keep the sampling resolution explicit for faceted and non-circular contours.
        def offset(values):
            return [(values[j]-values[j+24])*.5 for j in (0,12)]
        eccentricity=None
        if len(margins)==48:
            eccentricity=round(math.dist(offset(inner_radius),offset(hole_radius)),6)
        sections.append(dict(position=fraction,axial_mm=round((low+fraction*(high-low))*axial_mm,6),
             exits_inner=centred and annulus in (0,48),rays=len(margins),
             annular_rays=annulus,minimum_wall_mm=round(min(walls),6) if walls else None,
             chord_offset_mm=eccentricity,
             min_gap_mm=round(min(margins),6) if margins else None,
             inner_radius_max_mm=round(max(inner_radius),6) if inner_radius else None,
             bore_radius_min_mm=round(min(hole_radius),6) if hole_radius else None))
    ok=not conflicts and len({v["annular_rays"] for v in sections})==1 and all(v["rays"]==48 and v["exits_inner"] and
            v["min_gap_mm"]+1e-4>=spec["gap"] for v in sections)
    return dict(spec,**evidence,surface_intersections=conflicts,sections=sections,passed=ok)


def checks(pose,deps,only_numeric=False):
    results=[]
    for spec in task["checks"]:
        if spec["pose"] not in (pose,"*"):continue
        if spec["op"]=="test":
            actual=measure(deps,spec)
            tolerance=spec["tolerance"]
            check(math.isfinite(actual) and 0<=tolerance<1e6,"invalid tolerance")
            diff=abs(actual-spec["expected"])
            # Floats from the dependency graph have single precision coordinates.
            ok=diff<=tolerance+1e-4
            results.append(dict(spec,actual=round(actual,7),error=round(diff,7),passed=ok))
        elif spec["op"]=="separate" and not only_numeric:
            results.append(dict(spec,**separation(deps,spec["a"],spec["b"])))
        elif spec["op"]=="fit" and not only_numeric:
            results.append(fit(deps,spec))
    return results


def islands(mesh):
    # Connected components in the evaluated mesh, independent of modifier settings.
    n=len(mesh.vertices)
    check(0<n<=1500000 and len(mesh.edges)>0,"invalid array geometry")
    parent=list(range(n))
    def root(v):
        while v!=parent[v]:
            parent[v]=parent[parent[v]]
            v=parent[v]
        return v
    for e in mesh.edges:
        i,j=map(root,e.vertices)
        if i!=j:parent[i]=j
    sums={};sizes=Counter()
    for v in mesh.vertices:
        i=root(v.index)
        if i not in sums:sums[i]=Vector((0.,0.,0.))
        sums[i]+=v.co
        sizes[i]+=1
    check(len(set(sizes.values()))==1 and min(sizes.values())>=3,"nonuniform array elements")
    return [sums[k]/sizes[k]for k in sums]


def array_report(deps):
    """Every pose and the edited-file reopen must match both the native graph and real copies."""
    summary={};groups={}
    for tag,mode in (("radial_arrays","radial"),("driven_arrays","linear")):
        for rec in task.get(tag,[]):
            name=rec["name"];ob=S.objects[name];ev=ob.evaluated_get(deps)
            mods=[m for m in ev.modifiers if m.type=="ARRAY"]
            check(name not in summary and ob.type=="MESH" and not ob.hide_render and len(mods)==1
                  and all(v.type in ("BEVEL","WEIGHTED_NORMAL")for v in
                      list(ev.modifiers)[ev.modifiers.find(mods[0].name)+1:]) and not mods[0].use_merge_vertices
                  and mods[0].show_render and mods[0].show_viewport,"invalid array seed "+name)
            m=mods[0]
            mesh=ev.to_mesh()
            try:points=islands(mesh)
            finally:ev.to_mesh_clear()
            expected=rec["count"] if mode=="radial" else ctrl[rec["control"]]+rec["offset"]
            check(float(expected).is_integer() and len(points)==m.count==expected,
                  "array evaluated count mismatch "+name)
            result=dict(mode=mode,components=len(points),count=m.count)
            if mode=="linear":
                check(not m.use_object_offset and not m.use_relative_offset and m.use_constant_offset and
                      ob.animation_data is not None,"missing count driver "+name)
                data_path=ob.modifiers[m.name].path_from_id("count")
                curves=[f for f in ob.animation_data.drivers if f.data_path==data_path]
                check(len(curves)==1 and curves[0].driver.is_valid and
                      len(curves[0].driver.variables)==1 and curves[0].driver.variables[0].targets[0].id==ctrl
                      and curves[0].driver.variables[0].targets[0].data_path=='["'+rec["control"]+'"]',
                      "count driver target mismatch "+name)
                step=ev.matrix_world.to_3x3()@m.constant_offset_displace
                check(step.length>1.e-7,"zero array pitch "+name)
                world=[ev.matrix_world@p for p in points]
                world.sort(key=lambda p:p.dot(step))
                errors=[(world[i]-world[i-1]-step).length*1000 for i in range(1,len(points))]
                check(max(errors,default=0)<.02,"array actual pitch mismatch "+name)
                result.update(control=rec["control"],offset=rec["offset"],pitch_mm=round(step.length*1000,5),
                              max_error_mm=round(max(errors,default=0),6))
            else:
                off=m.offset_object
                check(m.use_object_offset and not m.use_constant_offset and not m.use_relative_offset and
                      off and off.type=="EMPTY" and off.parent==ev.parent and not off.animation_data and
                      not off.constraints and not ob.animation_data,"invalid radial linkage "+name)
                axis="xyz".index(rec["axis"][-1]);x,y=(axis+1)%3,(axis+2)%3
                centre=Vector(rec["center"])*.001
                frame=ev.parent.matrix_world.inverted() if ev.parent else Matrix.Identity(4)
                radial=[(frame@ev.matrix_world@p-centre)*1000 for p in points]
                radii=[math.hypot(p[x],p[y])for p in radial]
                z=[p[axis]for p in radial]
                angles=sorted(math.degrees(math.atan2(p[y],p[x]))%360 for p in radial)
                steps=[(p-angles[i-1])%360 for i,p in enumerate(angles)]
                err=max(abs(a-360/len(points))for a in steps)
                check(min(radii)>.01 and max(radii)-min(radii)<.02 and
                      max(z)-min(z)<.02 and err<.05,"invalid radial positions "+name)
                delta=frame@off.matrix_world@(frame@ev.matrix_world).inverted()
                rotation=Matrix.Rotation((-1 if rec["axis"].startswith("-") else 1)*math.tau/m.count,4,
                                         rec["axis"][-1].upper())
                proper=Matrix.Translation(centre)@rotation@Matrix.Translation(-centre)
                check(max(abs(delta[i][j]-proper[i][j]) for i in range(4)for j in range(4))<.00005,
                      "wrong centre or direction "+name)
                result.update(center=rec["center"],axis=rec["axis"],helper=off.name,
                              radius_mm=round(sum(radii)/len(radii),5),max_step_error_deg=round(err,6),
                              angles_deg=[round(a,5)for a in angles])
                key=(ev.parent.name if ev.parent else "",tuple(rec["center"]),axis)
                groups.setdefault(key,[]).extend(angles)
            summary[name]=result
    rings=[]
    for (parent,centre,axis),angles in groups.items():
        angles.sort()
        unique=sum((a-angles[i-1])%360>.01 for i,a in enumerate(angles))
        rings.append(dict(parent=parent,center=list(centre),axis="xyz"[axis],components=len(angles),
                          distinct_directions=unique))
    return dict(arrays=summary,angular_groups=rings)


def verify_pose(pose):
    deps=apply(pose)
    sig=inventory(deps)
    extra={}
    if task.get("radial_arrays") or task.get("driven_arrays"):extra["array_geometry"]=array_report(deps)
    return dict(properties=values(pose),geometry=hashlib.sha256(json.dumps(sig,sort_keys=True).encode()).hexdigest(),**extra,
                components=len(sig),vertices=sum(v[0] for v in sig.values()),tests=checks(pose,deps)),sig


def compare_origin(expected):
    check(all(abs(ctrl[k]-v)<1e-5 for k,v in expected.items()),"saved control changed")


def first(path,out,edited):
    open_native(path)
    compare_origin(values("default"))
    data=dict(env=env(),architecture=architecture(),poses={},source_sha256=sha(path))
    baseline=None;per_pose={}
    for pose in ["default"]+[n for n in task["poses"] if n!="default"]:
        rec,sig=verify_pose(pose)
        if baseline is None:baseline=sig
        rec["changed_components"]=[k for k,v in sig.items() if v!=baseline.get(k)]
        data["poses"][pose]=rec
        per_pose[pose]=sig
    failures=[dict(pose=k,check=v) for k,r in data["poses"].items() for v in r["tests"] if not v["passed"]]
    data["failures"]=failures
    write(out,data)
    check(not failures,"numeric or physical mismatch")
    neg=task["negative"]
    target=neg["pose"]
    check(target!="default" and data["poses"][target]["changed_components"] and
          len({r["geometry"] for r in data["poses"].values()})>=3,"no independent shape changes")
    # Every declared control must move actual model geometry, not just change stored properties.
    response={}
    for prop in task["controls"]:
        key=prop["name"]
        apply("default")
        val=prop["low"] if abs(prop["initial"]-prop["low"])>.01 else prop["high"]
        assign(key,val);ctrl.update_tag();bpy.context.view_layer.update()
        sig=inventory(bpy.context.evaluated_depsgraph_get())
        moved=[k for k,v in sig.items() if baseline[k]!=v]
        check(moved,"inactive parameter "+key)
        response[key]=dict(value=val,moved=moved)
    data["control_trials"]=response
    again,_=verify_pose("default")
    check(again["geometry"]==data["poses"]["default"]["geometry"],"reset mismatch")
    apply(target)
    check("FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(edited),compress=True),"edit save failed")
    data["edited_sha256"]=sha(edited)
    data["edit_pose"]=target
    data["reset_verified"]=True
    write(out,data)


def reopen(edited,report,out):
    prior=read(report)
    check(prior["edited_sha256"]==sha(edited),"wrong edited file")
    open_native(edited)
    compare_origin(values(prior["edit_pose"]))
    check(json.dumps(architecture(),sort_keys=True)==json.dumps(prior["architecture"],sort_keys=True),
          "native structure changed after saving")
    pose=prior["edit_pose"]
    # Inspect the loaded dependency graph BEFORE rewriting any property.
    deps=bpy.context.evaluated_depsgraph_get()
    sig=inventory(deps)
    if "array_geometry" in prior["poses"][pose]:
        observed=array_report(deps)
        check(observed==prior["poses"][pose]["array_geometry"],"reopened array positions changed")
    check(hashlib.sha256(json.dumps(sig,sort_keys=True).encode()).hexdigest()==prior["poses"][pose]["geometry"]
          and all(x["passed"] for x in checks(pose,deps)),"saved deformation mismatch")
    snap,_=verify_pose("default")
    check(snap["geometry"]==prior["poses"]["default"]["geometry"],"restore mismatch")
    deps=apply(pose)
    name=task["negative"]["obj"]
    child=S.objects[name];parent=child.parent
    check(parent and child!=ctrl,"negative control requires an actual parent")
    # Mutate one real degree of freedom at a time. Always restore and re-evaluate
    # before the next experiment. No mutation is ever saved into the source file.
    trials=[]
    def probe(ob,prop,axis_id,changed,unit,scale):
        coords=getattr(ob,prop)
        before=coords[axis_id]
        try:
            coords[axis_id]=changed;bpy.context.view_layer.update()
            graph=bpy.context.evaluated_depsgraph_get()
            failed=[x for x in checks(pose,graph,True) if not x["passed"]]
            trials.append(dict(object=ob.name,channel=prop,axis="XYZ"[axis_id],unit=unit,
                  before=round(before*scale,5),changed=round(coords[axis_id]*scale,5),
                  failures=failed,detected=bool(failed)))
        finally:
            coords[axis_id]=before;bpy.context.view_layer.update()
        check(all(x["passed"] for x in checks(pose,bpy.context.evaluated_depsgraph_get(),True)),
              "mutation did not reset")
    j=max(range(3),key=lambda i:abs(child.location[i]))
    probe(child,"location",j,child.location[j]-(.005 if child.location[j]>=0 else -.005),"mm",1000)
    for key in sorted({t["light"] for t in task["illumination"] if t["pose"]==pose}):
        lamp=S.objects[key]
        probe(lamp,"rotation_euler",1,lamp.rotation_euler[1]+math.radians(5),"deg",180/math.pi)
    child.parent=None
    bpy.context.view_layer.update()
    broken=[x for x in checks(pose,bpy.context.evaluated_depsgraph_get(),True) if not x["passed"]]
    check(broken,"negative test did not detect disconnected parent")
    write(out,dict(env=env(),pose=pose,edited_sha256=sha(edited),reopened=True,default_restored=True,perturbations=trials,
                   matching_audit={k:dict(checked=r["checked"],exceptions=r["exceptions"])
                                   for k,r in prior["architecture"]["audit"].items()},
                   negative=dict(object=name,parent=parent.name,failed=broken,detected=True)))


def picture(path,index,out,*,samples=48):
    open_native(path)
    k=task["views"][index-1]
    cam=S.objects[f"View_{index:02d}"]
    check(cam.type=="CAMERA" and cam["capture_pose"]==k["pose"],"view binding")
    deps=apply(k["pose"])
    check(all(x["passed"] for x in checks(k["pose"],deps,True)),"view pose")
    S.camera=cam
    S.render.engine="CYCLES";S.cycles.device="CPU";S.cycles.samples=samples
    S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.018
    S.render.resolution_percentage=100
    S.render.filepath=str(out)
    check("FINISHED" in bpy.ops.render.render(write_still=True) and out.is_file(),"render failed")
    write(out.with_suffix(".json"),dict(env=env(),view=index,label=k["name"],pose=k["pose"],
        width=S.render.resolution_x,height=S.render.resolution_y,samples=samples,sha256=sha(out),
        source_sha256=sha(path)))


def enclosure(deps,lamp,emitter):
    # Diagnose potential direct rear leakage separately from front illumination.
    # This is line-of-sight testing of the evaluated model, not a photometric certification.
    M=lamp.matrix_world
    hits=Counter()
    missed=0
    for polar in (0,15,30,45,60,75):
        a=math.radians(polar)
        for j in range(36 if polar else 1):
            b=math.tau*j/36
            ray=(M.to_3x3()@Vector((math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a)))).normalized()
            origin=M.translation.copy()
            for hop in range(24):
                hit,point,_,face,ob,_=S.ray_cast(deps,origin,ray,distance=5)
                if not hit:break
                origin=point+ray*.00002
                if ob.hide_render or ob.name in (emitter.name,"StudioFloor") or ob.type!="MESH":continue
                ev=ob.evaluated_get(deps)
                if face<0 or face>=len(ev.data.polygons):continue
                mat=ev.material_slots[ev.data.polygons[face].material_index].material
                node=next((n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None) if mat else None
                if node and all(not node.inputs[k].is_linked for k in ("Transmission Weight","Alpha")) and (
                     node.inputs["Transmission Weight"].default_value<.001 and node.inputs["Alpha"].default_value>.999):
                    hits[ob.name]+=1
                    break
            else:
                missed+=1
                continue
            if not hit:missed+=1
    return dict(rear_rays=181,opaque_hits=dict(hits),open_directions=missed,
                source="centre, 0 to 75 degrees from rear axis; ignores emitter and ground")


def illumination(path,out):
    open_native(path)
    records=[]
    for index,t in enumerate(task["illumination"]):
        if index:open_native(path)
        deps=apply(t["pose"])
        lamp=S.objects[t["light"]];emitter=S.objects[t["emitter"]];target=S.objects[t["receiver"]]
        check(lamp.type=="LIGHT" and lamp.data.energy>0 and not lamp.hide_render and not emitter.hide_render,
              "light or emitter hidden")
        power=lamp.data.energy;normal=axis(lamp)
        rear=enclosure(deps,lamp,emitter)
        check(normal.dot(axis(emitter))>.999,"light and emitting surface diverge")
        origin=lamp.matrix_world.translation
        # Trace from the lamp aperture. Ignore only the emitter, never an opaque obstruction.
        start=origin+normal*.00015
        hit=False
        for step in range(6):
            hit,point,face,_,ob,_=S.ray_cast(deps,start,normal,distance=50)
            if not hit or ob.name!=emitter.name:break
            start=point+normal*.00025
        check(hit and ob.name==target.name,"light path blocked by "+(ob.name if hit else "no surface"))
        for o in S.objects:
            if o.type=="LIGHT" and o!=lamp:o.hide_render=True
        S.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0
        data=bpy.data.cameras.new("Diagnostic sensor")
        cam=bpy.data.objects.new("Diagnostic sensor",data);S.collection.objects.link(cam)
        cam.location=start+normal*.0003;cam.rotation_euler=normal.to_track_quat("-Z","Y").to_euler()
        data.lens=75;data.clip_start=.00001
        S.camera=cam;S.render.resolution_x=S.render.resolution_y=96;S.cycles.samples=8
        S.cycles.use_denoising=False;S.render.resolution_percentage=100
        def sample(label):
            p=out.parent/("light%02d_%s.png"%(index,label))
            S.render.filepath=str(p)
            check("FINISHED" in bpy.ops.render.render(write_still=True),"illumination test")
            image=bpy.data.images.load(str(p),check_existing=False)
            values=image.pixels[:]
            lum=[.2126*values[k]+.7152*values[k+1]+.0722*values[k+2] for k in range(0,len(values),4)]
            bpy.data.images.remove(image)
            return sum(lum)/len(lum),sha(p)
        on,onsha=sample("on")
        lamp.data.energy=0
        for m in emitter.material_slots:
            for n in m.material.node_tree.nodes:
                if n.type=="BSDF_PRINCIPLED":n.inputs["Emission Strength"].default_value=0
        off,offsha=sample("off")
        check(on>off+.003 and onsha!=offsha,"no measurable light contribution")
        records.append(dict(controls=t,watts=power,light_axis=list(normal),receiver_world_mm=list(point*1000),
          studio_disabled=True,isolated_on=on,isolated_off=off,on_sha256=onsha,off_sha256=offsha,enclosure=rear))
    write(out,dict(env=env(),checks=records,source_sha256=sha(path)))


def main(args):
    global task
    mode,plan,*rest=args
    task=read(Path(plan))
    check(task["format"]=="native-verification/1","plan format")
    if mode=="measure":first(*map(Path,rest))
    elif mode=="reload":reopen(*map(Path,rest))
    elif mode=="light":illumination(*map(Path,rest))
    elif mode=="view":picture(Path(rest[0]),int(rest[1]),Path(rest[2]))
    else:raise ValueError("unknown mode")

if __name__=="__main__":main(sys.argv[sys.argv.index("--")+1:])
