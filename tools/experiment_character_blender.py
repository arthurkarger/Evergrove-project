import bpy, math, os
from mathutils import Vector
from pathlib import Path
OUT=Path("character-preview"); OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,c,r=.78):
 m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True
 b=m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r
 return m
skin=mat("Peach",(.83,.43,.23)); hair=mat("Chestnut",(.22,.068,.025)); hair2=mat("Chestnut highlights",(.30,.105,.045)); cream=mat("Oat knit",(.78,.64,.42)); green=mat("Moss fabric",(.19,.24,.075)); cuff=mat("Olive hem",(.29,.31,.10)); boot=mat("Leather",(.20,.075,.028)); sole=mat("Sole",(.45,.26,.105)); gold=mat("Brass",(.83,.43,.08),.45); white=mat("Ivory eyes",(.96,.89,.76)); iris=mat("Espresso",(.083,.029,.012)); glint=mat("Eye light",(1,1,1)); blush=mat("Freckles",(.53,.19,.074)); nose=mat("Terracotta",(.79,.28,.09)); stitch=mat("Golden stitch",(.68,.44,.14))
def ell(name,p,s,m,rot=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=p); o=bpy.context.object; o.name=name; o.scale=s
 if rot:o.rotation_euler=rot
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def segment(name,a,b,w,d,m):
 a,b=Vector(a),Vector(b); v=b-a
 o=ell(name,(a+b)/2,(w,d,v.length/2+w*.55),m)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler(); return o
def union(name,objs,m,voxel=.035):
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=bpy.context.object;o.name=name
 mod=o.modifiers.new("Continuous sculpt","REMESH");mod.mode='VOXEL';mod.voxel_size=voxel;mod.use_smooth_shade=True
 bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=o.modifiers.new("Soft sculpt","SMOOTH");mod.factor=.65;mod.iterations=5;bpy.ops.object.modifier_apply(modifier=mod.name)
 o.data.materials.clear();o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def line(name,pts,r,m):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;cu.resolution_u=16
 s=cu.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for k,p in zip(s.bezier_points,pts):k.co=p;k.handle_left_type='AUTO';k.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
# Body under clothing: head, neck, trunk, both arms and legs are welded as one.
parts=[ell("head",(0,0,2.69),(.74,.59,.68),skin),ell("cheeks",(0,-.07,2.48),(.70,.57,.43),skin),ell("neck",(0,0,1.99),(.20,.19,.28),skin),ell("torso",(0,0,1.48),(.39,.28,.54),skin)]
for s in [-1,1]:
 parts+=[ell("ear",(s*.70,0,2.55),(.20,.14,.22),skin),segment("arm",(s*.29,0,1.77),(s*.65,-.015,1.18),.13,.14,skin),ell("hand",(s*.68,-.02,1.09),(.16,.145,.18),skin),segment("leg",(s*.18,0,1.14),(s*.23,0,.40),.145,.15,skin)]
body=union("BODY_continuous",parts,skin,.023)
# layered clothes with rounded shoulders and sleeves
shirt=[ell("shirt",(0,0,1.51),(.415,.30,.48),cream)]
for s in [-1,1]:
 shirt.append(segment("sleeve",(s*.29,0,1.76),(s*.57,0,1.38),.185,.19,cream))
union("Knit shirt",shirt,cream)
ell("Collar",(0,0,1.97),(.23,.22,.09),cream)
for s in [-1,1]:
 ell("Sleeve cuff",(s*.60,0,1.34),(.19,.17,.095),cream,(0,s*.45,0))
# overalls
shorts=[ell("waist",(0,0,1.23),(.43,.32,.28),green)]
for s in [-1,1]:
 shorts.append(ell("short leg",(s*.21,0,1.03),(.21,.29,.30),green))
union("Overalls shorts",shorts,green)
ell("Bib",(0,-.265,1.52),(.29,.075,.32),green)
for s in [-1,1]:
 line("Suspender",[(s*.22,-.32,1.49),(s*.25,-.29,1.76),(s*.22,0,1.90),(s*.22,.25,1.65)],.045,green)
 ell("Button",(s*.23,-.36,1.67),(.045,.022,.045),gold)
 ell("Shorts hem",(s*.21,0,.83),(.22,.292,.083),cuff)
 ell("Sock",(s*.23,0,.48),(.15,.15,.15),cream)
 ell("Boot ankle",(s*.23,0,.31),(.19,.19,.24),boot)
 ell("Boot toe",(s*.23,-.12,.15),(.205,.29,.15),boot)
 ell("Boot sole",(s*.23,-.11,.065),(.22,.30,.065),sole)
 for i in range(3):
  z=.25+i*.045; line("Lace",[(s*.23-.075,-.225,z),(s*.23,-.253,z+.02),(s*.23+.075,-.225,z)],.012,cream)
ell("Front pocket",(0,-.339,1.44),(.15,.035,.12),cuff)
line("Pocket seam",[(-.13,-.37,1.52),(-.13,-.37,1.36),(0,-.378,1.33),(.13,-.37,1.36),(.13,-.37,1.52)],.008,stitch)
line("Leaf stem",[(-.05,-.381,1.40),(.02,-.382,1.49),(.07,-.38,1.51)],.012,gold)
ell("Leaf badge",(0,-.38,1.46),(.067,.012,.038),gold,(0,-.6,0))
ell("Backpack",(0,.34,1.48),(.32,.23,.41),boot)
ell("Backpack flap",(0,.53,1.63),(.30,.10,.18),sole)
# face on front (-Y)
for s in [-1,1]:
 ell("Eye white",(s*.275,-.516,2.66),(.195,.082,.224),white,(0,s*.12,0))
 ell("Iris",(s*.275+.025,-.586,2.655),(.125,.035,.181),iris)
 ell("Catchlight",(s*.275+.060,-.618,2.736),(.032,.013,.041),glint)
 line("Brow",[(s*.275-.13,-.503,2.91),(s*.275,-.544,2.975),(s*.275+.12,-.503,2.94)],.025,hair)
 for j,(x,z) in enumerate([(0,0),(.075,.025),(.125,-.025)]):
  ell("Freckle",(s*(.39+x),-.52+x*.23,2.43+z),(.018,.009,.018),blush)
ell("Nose",(0,-.635,2.48),(.078,.09,.073),nose)
line("Smile",[(-.115,-.59,2.36),(-.06,-.614,2.32),(0,-.62,2.31),(.06,-.614,2.32),(.115,-.59,2.36)],.023,iris)
# hair cap plus sculpted tapered swept locks
ell("Hair cap",(0,.12,2.99),(.77,.61,.55),hair)
ell("Back hair",(0,.30,2.73),(.74,.44,.63),hair)
def lock(name,points,widths,m):
 pts=[Vector(p) for p in points];verts=[];faces=[];N=16
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  d=Vector((0,1,0)); u=t.cross(d).normalized();v=u.cross(t).normalized()
  for j in range(N):
   a=math.tau*j/N;verts.append(p+u*math.cos(a)*widths[i]+v*math.sin(a)*widths[i]*.64)
 for i in range(len(pts)-1):
  for j in range(N):faces.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
 faces.extend([tuple(reversed(range(N))),tuple((len(pts)-1)*N+j for j in range(N))])
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 mod=o.modifiers.new("Sculpt smoothing","SUBSURF");mod.levels=2;mod.render_levels=2
 return o
for i,(p,w) in enumerate([
 ([(.12,-.17,3.45),(-.15,-.40,3.40),(-.38,-.54,3.22),(-.61,-.48,3.08),(-.77,-.33,3.19)],[.11,.24,.25,.17,.008]),
 ([(.36,-.12,3.40),(.12,-.40,3.29),(-.05,-.59,3.05),(-.31,-.55,2.92)],[.12,.22,.20,.006]),
 ([(.47,.02,3.34),(.51,-.37,3.20),(.44,-.50,2.95),(.25,-.50,2.87)],[.11,.22,.18,.006]),
 ([(.52,.10,3.30),(.72,-.16,3.13),(.77,-.21,2.93),(.87,-.06,2.98)],[.08,.20,.15,.006]),
 ([(-.42,.08,3.33),(-.67,-.16,3.12),(-.67,-.34,2.85),(-.54,-.37,2.62)],[.12,.20,.16,.006]),
 ([(.65,.17,3.14),(.75,-.08,2.92),(.73,-.19,2.71),(.61,-.22,2.62)],[.10,.15,.13,.006]),
 ([(.02,.22,3.40),(.27,.14,3.56),(.31,.02,3.66),(.18,-.03,3.69)],[.13,.16,.09,.006])
 ]):lock("Swept lock %02d"%i,p,w,hair2 if i%3==0 else hair)
# Convert curves for GLB compatibility; export character only before studio.
bpy.ops.object.select_all(action='SELECT')
for o in list(bpy.context.selected_objects):
 if o.type=='CURVE':
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT.resolve()/"evergrove_character.blend"))
bpy.ops.export_scene.gltf(filepath=str(OUT.resolve()/"evergrove_character.glb"),export_format='GLB')
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=24
scene.render.resolution_x=700;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new("Studio world");scene.world.use_nodes=True;scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.65,.53,.43,1);scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.45
bpy.ops.mesh.primitive_plane_add(size=200);bpy.context.object.data.materials.append(mat("Studio sand",(.66,.51,.37)))
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(p,power,size,color):
 bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,1.8))
light((-4,-5,6),500,5,(1,.86,.70));light((4,-3,4),250,5,(.80,.90,1));light((1,4,6),600,4,(1,.75,.51))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4.25;scene.camera=cam
for name,pos in [('front',(0,-8,2.3)),('three_quarter',(4,-7,2.8)),('side',(8,0,2.2)),('back',(0,8,2.2))]:
 cam.location=pos;aim(cam,(0,0,1.83));scene.render.filepath=str(OUT.resolve()/(name+".png"));bpy.ops.render.render(write_still=True)
