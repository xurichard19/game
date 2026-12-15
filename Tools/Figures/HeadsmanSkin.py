"""Skin of the Greywater executioner. Object-space coordinates are in metres."""
import bpy


def skin():
    """Make the body complexion, matching HeadsmanVisage's face.

    The optional point attribute Capillaries is the strength of a vein beneath
    the skin, in [0,1]. A mesh without it uses only the finer vascular tint.
    """
    material = bpy.data.materials.new('Headsman | Arm and shoulder complexion')
    material.diffuse_color = (.306,.147,.087,1.)
    material.use_nodes = True
    graph = material.node_tree
    graph.nodes.clear()
    wire = graph.links.new

    def node(kind, x, y, label):
        n = graph.nodes.new('ShaderNode'+kind)
        n.label = label
        n.location = (x,y)
        return n

    def plug(socket, value):
        if isinstance(value,(float,int,tuple)):
            socket.default_value = value
        else:
            wire(value,socket)

    def vector(kind, a, b, x, y, label):
        n = node('VectorMath', x,y,label)
        n.operation = kind
        plug(n.inputs[0],a)
        if b is not None:
            plug(n.inputs[1],b)
        return n.outputs['Value' if kind in ('DISTANCE','DOT_PRODUCT') else 'Vector']

    def calc(kind, a, b, x,y,label):
        n = node('Math',x,y,label)
        n.operation = kind
        plug(n.inputs[0],a)
        if b is not None:
            plug(n.inputs[1],b)
        return n.outputs[0]

    def grade(source, low, high, start, end, x,y,label):
        n = node('MapRange',x,y,label)
        n.interpolation_type='SMOOTHSTEP'
        n.clamp=True
        for i,v in enumerate((source,low,high,start,end)):
            plug(n.inputs[i],v)
        return n.outputs[0]

    def wash(base, tint, weight, x,y,label):
        n = node('MixRGB',x,y,label)
        for i,v in enumerate((weight,base,tint)):
            plug(n.inputs[i],v)
        return n.outputs[0]

    local=node('TexCoord',-2040,221,'Skin in metres').outputs['Object']

    def grain(scale, detail, x,y,label, coord=local, distortion=0.):
        n=node('TexNoise',x,y,label)
        wire(coord,n.inputs['Vector'])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.62
        n.inputs['Distortion'].default_value=distortion
        return n.outputs[0]

    # Sun exposure warms the outside of the arm. Blood near the surface
    # is more visible over the elbow than over the body of the muscle.
    mirror=vector('ABSOLUTE',local,None,-1770,1490,'Paired landmarks')
    elbow=vector('MULTIPLY',mirror,(.78,.39,1.23),-1550,1630,'Elbow falloff')
    elbow=vector('DISTANCE',elbow,(.296*.78,.045*.39,1.24*1.23),-1340,1630,'Around elbow at 1.24 m')
    flush=grade(elbow,.012,.107,.56,0.,-1135,1630,'Pressure and warmth')
    shoulder=vector('DISTANCE',mirror,(.256,.026,1.536),-1550,1300,'Exposed shoulder')
    sun=grade(shoulder,.035,.252,.51,0.,-1305,1300,'Weathered shoulder')
    split=node('SeparateXYZ',-1590,989,'Outside of the arm')
    wire(mirror,split.inputs[0])
    outer=grade(split.outputs['X'],.133,.274,0.,1.,-1350,1010,'Keep trunk quiet')

    # Closely related tones avoid a large, speckled colour pattern. The finer
    # grain holds the visible contrast in the skin instead.
    circulation=grain(25.,3.,-1750,592,'Dermal warmth')
    warmth=grade(circulation,.272,.744,.08,.94,-1450,648,'Translucent colour')
    color=wash((.209,.086,.053,1.),(.335,.169,.103,1.),warmth,-1065,691,'Natural complexion')
    color=wash(color,(.304,.134,.077,1.),sun,-848,725,'Sun on shoulders')
    color=wash(color,(.243,.071,.043,1.),flush,-635,733,'Rosy elbow')
    pigment=grain(102.,4.,-1730,152,'Fine pigmentation')
    pigment_weight=grade(pigment,.342,.705,.0,.318,-1450,219,'Uneven tan')
    color=wash(color,(.185,.066,.035,1.),pigment_weight,-432,745,'Pale and warm flecks')

    # A small, softened shift toward a cooler hue along long shallow paths.
    # The optional sculpt mask is the dominant cue over actual raised veins.
    direction=vector('MULTIPLY',local,(1.,1.,.24),-1740,-271,'Along the forearm')
    vein=grain(41.,1.45,-1520,-241,'Vascular wash',direction,.33)
    thin=grade(vein,.58,.741,0.,.159,-1281,-212,'Buried colour')
    thin=calc('MULTIPLY',thin,outer,-1044,-117,'Outward facing skin')
    vein_field=node('Attribute',-853,282,'Sculpted vein field (optional)')
    vein_field.attribute_name='Capillaries'
    vessels=calc('MULTIPLY',vein_field.outputs['Fac'],.499,-619,230,'Subcutaneous veins')
    vessels=calc('ADD',vessels,thin,-390,286,'Vein tint')
    color=wash(color,(.125,.101,.076,1.),vessels,-204,719,'Cool reflected hue')

    # Only a fraction of cells intersect the surface as distinct freckles.
    # The cell colour controls visibility so no regular grid survives.
    flecks=node('TexVoronoi',-1205,-472,'Scattered freckles')
    flecks.inputs['Scale'].default_value=128.
    wire(local,flecks.inputs['Vector'])
    radius=grade(flecks.outputs['Distance'],.031,.168,1.,0.,-923,-405,'Soft pigment boundary')
    sparse=grade(flecks.outputs['Color'],.528,.783,0.,.834,-920,-700,'Individual strength')
    spot=calc('MULTIPLY',radius,sparse,-648,-483,'Sparse freckles')
    color=wash(color,(.082,.028,.012,1.),spot,21,722,'Weathering')

    # A short, old, healed scratch crosses the outer upper arm. Bound it on
    # all sides, allowing a fine break and a slight wave along the edges.
    origin=vector('SUBTRACT',local,(.271,-.074,1.433),-645,1723,'Healed mark')
    dist=vector('DOT_PRODUCT',origin,(-.504,.028,.863),-388,1853,'Scratch angle')
    extent=vector('MULTIPLY',origin,(1.,.426,1.),-389,1509,'Length and wrap')
    extent=vector('DISTANCE',extent,(0.,0.,0.),-171,1509,'Local distance')
    end=grade(extent,.014,.052,1.,0.,52,1509,'Fade to normal skin')
    wander=grade(pigment,.31,.7,-.00154,.00154,-340,1145,'Irregular edges')
    cut=calc('ADD',dist,wander,68,1845,'Meandering line')
    cut=calc('ABSOLUTE',cut,None,276,1845,'Across ridge')
    pale=grade(cut,.0003,.0022,.604,0.,499,1855,'Pale tissue')
    pale=calc('MULTIPLY',pale,end,743,1771,'Short healed line')
    pink=grade(cut,.0014,.005,.30,0.,497,1452,'Fading remnant')
    pink=calc('MULTIPLY',pink,end,743,1403,'Warm edge')
    color=wash(color,(.328,.077,.046,1.),pink,853,793,'Healing skin')
    color=wash(color,(.401,.206,.141,1.),pale,1065,742,'Raised edge')

    # Microrelief is in metres. Keep the surface alive at grazing angles
    # without imprinting strong pores into the broad colour variation.
    texture=grain(297.,3.3,-617,-1011,'Skin grain',distortion=.117)
    pores=grain(1167.,2.1,-619,-1430,'Pore distribution',distortion=.158)
    openings=grade(pores,.398,.708,.83,.136,-340,-1390,'Pore depressions')
    keratin=grade(texture,.348,.686,.0,.315,303,-1453,'Fine tan flecks')
    color=wash(color,(.18,.073,.044,1.),keratin,1063,362,'Surface pigmentation')
    surface=wash(texture,openings,.57,-66,-1178,'Dermal grain')
    bump=node('Bump',223,-1038,'Microrelief')
    bump.inputs['Strength'].default_value=.558
    bump.inputs['Distance'].default_value=.000405
    wire(surface,bump.inputs['Height'])
    ridge=node('Bump',1023,-193,'Very slight scar relief')
    ridge.inputs['Strength'].default_value=.756
    ridge.inputs['Distance'].default_value=.00064
    wire(pale,ridge.inputs['Height'])
    wire(bump.outputs[0],ridge.inputs['Normal'])
    gloss=wash(texture,circulation,.32,-66,-643,'Sweat and sebum')
    rough=grade(gloss,.285,.713,.345,.597,216,-584,'Local roughness')

    # A few very old scratches and the moving folds over the elbow use
    # attributes from the same deformation field as the muscle relief.
    pressure=node('Attribute',1039,-697,'Elbow and friction')
    pressure.attribute_name='Pressure'
    scars=node('Attribute',1280,-765,'Silvered scars')
    scars.attribute_name='Healed scratches'
    skin=wash(color,(.193,.057,.033,1.),pressure.outputs['Fac'],1332,808,'Warm friction')
    skin=wash(skin,(.376,.204,.117,1.),scars.outputs['Fac'],1564,803,'Old scar tissue')
    # Dirt lodges at the glove line and in lower arm hair. Use two sharply
    # separated grain sizes for road dust and dark deposits.
    level=split.outputs['Z']
    edge=grade(level,1.057,1.272,.55,.02,-1529,2266,'Cuff staining')
    dirt=grain(63.,4.3,-1842,2791,'Soil and sweat',distortion=.307)
    deposit=grade(dirt,.469,.685,.03,1.32,-1218,2709,'Interrupted dusting')
    grime=calc('MULTIPLY',outer,edge,-948,2382,'Exposed forearm')
    grime=calc('MULTIPLY',grime,deposit,-654,2486,'Ground into pores')
    dust=grade(texture,.435,.674,.28,1.,-322,2503,'Hair follicles')
    grime=calc('MULTIPLY',grime,dust,263,2606,'Grain deposits')
    skin=wash(skin,(.029,.012,.007,1.),grime,1773,815,'Peat in the skin')
    # Speckles from the apron are confined to the inside of the forearms.
    cap=grade(level,1.101,1.293,.95,0.,-1276,3207,'Below elbow')
    spots=grade(flecks.outputs['Distance'],.076,.242,1.,0.,-1002,3315,'Surface flecks')
    strength=grade(flecks.outputs['Color'],.16,.24,.935,0.,-702,3299,'Rare dark flecks')
    occlude=calc('MULTIPLY',spots,strength,-445,3365,'Distribute')
    occlude=calc('MULTIPLY',occlude,cap,-91,3361,'Wrist flecks')
    occlude=calc('MULTIPLY',occlude,outer,181,3356,'Avoid sides')
    skin=wash(skin,(.044,.0037,.0027,1.),occlude,2020,773,'Blood flecks')
    bsdf=node('BsdfPrincipled',2296,740,'Weathered skin')
    bsdf.inputs['Subsurface Weight'].default_value=.174
    bsdf.inputs['Subsurface Scale'].default_value=.0024
    bsdf.inputs['Subsurface Radius'].default_value=(1.,.46,.247)
    bsdf.inputs['IOR'].default_value=1.417
    bsdf.inputs['Specular IOR Level'].default_value=.452
    wire(skin,bsdf.inputs['Base Color'])
    wire(rough,bsdf.inputs['Roughness'])
    wire(ridge.outputs[0],bsdf.inputs['Normal'])
    out=node('OutputMaterial',2566,740,'Skin')
    wire(bsdf.outputs[0],out.inputs['Surface'])
    return material
