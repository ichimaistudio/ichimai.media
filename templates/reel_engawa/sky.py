light('sun','SUN',(0,0,5),5,(1,.86,.68),math.radians(1.1),'sun')
light('in_up','POINT',(.10,-.42,1.92),14,WARM,.022,'up'); light('in_up2','POINT',(-.35,.45,2.02),6,WARM,.03,'up')
light('in_dn','POINT',(-.40,-.60,.90),9,WARM,.03,'dn'); light('in_dn2','POINT',(.42,.20,1.08),8,WARM,.05,'dn')
# 空：日の出の側が明るい朝もや
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; L=nt.links
tc=nt.nodes.new('ShaderNodeTexCoord'); dt=nt.nodes.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=V((.93,.25,.27)).normalized(); L.new(tc.outputs['Generated'],dt.inputs[0])
cr=nt.nodes.new('ShaderNodeValToRGB'); L.new(dt.outputs['Value'],cr.inputs[0]); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(1.02,1.00,.90,1); e[1].position=1; e[1].color=(2.3,1.95,1.45,1); q=e.new(.72); q.color=(1.18,1.12,.94,1)
L.new(cr.outputs[0],bg.inputs[0]); lp=nt.nodes.new('ShaderNodeLightPath'); mr=nt.nodes.new('ShaderNodeMapRange'); L.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); mr.inputs[3].default_value=.23; mr.inputs[4].default_value=1.22; L.new(mr.outputs[0],bg.inputs[1])
