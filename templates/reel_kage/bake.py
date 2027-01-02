# レンズの板の木目（hinoki.osl）を、1枚の絵にしておく
exec(open('/root/kage/parts.py').read())
m=M['cherry']; nt=m.node_tree; s=[q for q in nt.nodes if q.type=='SCRIPT'][0]; e=nt.nodes.new('ShaderNodeEmission'); o=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0]
v=np.array([(-.30,0,-.42),(.30,0,-.42),(.30,0,.42),(-.30,0,.42)]); W=np.stack([v[:,0]/.046+.2,v[:,2]/.046+3.,v[:,1]/.046-1.5],-1); meshW('b',v,[(0,1,2,3)],'cherry','x',None,W)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.type='ORTHO';c.data.ortho_scale=.84;c.location=(0,-1,0);c.rotation_euler=(math.pi/2,0,0)
r=S.render;r.resolution_x,r.resolution_y=2000,2800;C.samples=8;C.use_denoising=False;S.view_settings.view_transform='Raw';r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
nt.links.new(e.outputs[0],o.inputs[0])
for k in('Col','H'): nt.links.new(s.outputs[k],e.inputs[0]);r.filepath=D+f'tex/board_{k}.png';bpy.ops.render.render(write_still=True)
