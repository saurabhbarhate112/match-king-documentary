import bpy,math,random,sys,time,os
a=sys.argv[sys.argv.index("--")+1:]; W,spp,eng=int(a[0]),int(a[1]),a[2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(name,rough=.6,col=(.6,.5,.35,1),emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; b=n["Principled BSDF"]; b.inputs["Roughness"].default_value=rough
    t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=8; t.inputs["Detail"].default_value=8
    r=n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color=[c*.3 for c in col[:3]]+[1]; r.color_ramp.elements[1].color=col
    l=m.node_tree.links; l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs["Base Color"])
    bp=n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.3; l.new(t.outputs[0],bp.inputs["Height"]); l.new(bp.outputs[0],b.inputs["Normal"]); return m
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(mat("desk",.35,(.25,.12,.05,1)))
random.seed(1)
for i in range(60):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=30,y_subdivisions=30,size=1.4,location=(random.uniform(-5,5),random.uniform(-3,6),.02+i*.01),rotation=(0,0,random.uniform(-1,1)))
    o=bpy.context.object; o.data.materials.append(mat(f"p{i}",.8,(.8,.75,.6,1)))
    for v in o.data.vertices: v.co.z=.08*math.sin(v.co.x*3+i)*v.co.y
for i in range(8):
    bpy.ops.mesh.primitive_plane_add(size=3,location=(random.uniform(-3,3),1+i,1.2),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(mat(f"c{i}"))
def area(loc,rot,e,s,c):
    d=bpy.data.lights.new("a","AREA"); d.energy=e; d.size=s; d.color=c; o=bpy.data.objects.new("a",d); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o)
area((-4,-2,5),(.6,-.5,0),600,1,(1,.6,.3)); area((5,6,4),(-.8,.6,0),300,2,(.4,.6,1))
c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("c",c); sc.collection.objects.link(o); sc.camera=o; c.lens=35; c.dof.use_dof=True; c.dof.focus_distance=6; c.dof.aperture_fstop=1.4
o.rotation_euler=(1.2,0,0)
for f,x in((1,-.2),(10,.4)): o.location=(x,-6,2.6); o.keyframe_insert("location",frame=f)
sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.image_settings.file_format="PNG"
sc.render.use_persistent_data=True
if eng=="CYCLES":
    sc.render.engine="CYCLES"; cy=sc.cycles; cy.samples=spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser="OPENIMAGEDENOISE"; cy.denoising_prefilter="FAST"; cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transparent_max_bounces=16; cy.caustics_reflective=False; cy.caustics_refractive=False
else:
    sc.render.engine="BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples=spp
for f in (4,5,6):
    t=time.time(); sc.frame_set(f); sc.render.filepath=os.path.abspath(f"bench_out/{eng}_{W}_{spp}_{f}.png"); bpy.ops.render.render(write_still=True); print("BENCH",eng,W,spp,f,round(time.time()-t,1),flush=True)
