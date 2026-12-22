"""Distance attenuation for the visible edge of the physical particle domain."""
def mask_particles():
    s.cycles.transparent_max_bounces=64
    for obj in ['Spray | prototype','Foam | prototype','Spray | optical density']:
        m=b.data.objects[obj].data.materials[0]
        t=m.node_tree
        pos=geo(t)[0]
        dist=perimeter(t,pos)
        if obj=='Spray | optical density':
            out=t.nodes.get('Material Output')
            prev=out.inputs['Volume'].links[0].from_socket
            weight=mapv(t,dist,11.5,14.05,1.,0.,400,-780)
            fade=node(t,'MixShader',541,-195)
            wire(t,fade,0,weight);wire(t,fade,2,prev)
            out.location=(880,20);wire(t,out,'Volume',fade.outputs[0])
        else:
            out=t.nodes.get('Material Output')
            prev=out.inputs['Surface'].links[0].from_socket
            weight=mapv(t,dist,11.5,14.05,0.,1.,200,-560)
            fade=node(t,'MixShader',517,273)
            wire(t,fade,0,weight);wire(t,fade,1,prev)
            wire(t,fade,2,node(t,'BsdfTransparent',219,-93).outputs[0])
            out.location=(813,286);wire(t,out,'Surface',fade.outputs[0])
