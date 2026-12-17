"""Import only the bay horse. Run as a UE 5.9 Python commandlet."""
from pathlib import Path
import json
import math
import os
import unreal as u

root = Path(__file__).resolve().parents[2]
source = root/'Saved/Dev/Workshop/ValeHorse'
folder = '/Game/Figures'
assets = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
mesh_tools = u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
rebuild = os.getenv('BAY_STAGE','all')
hair_cutoff = .38
if rebuild not in ('material','wind','hair'):
    data = json.loads(source.with_suffix('.motion').read_text())


def save(obj):
    if not assets.save_loaded_asset(obj,only_if_is_dirty=False):
        raise RuntimeError('Could not save '+obj.get_path_name())


def coat_map(label):
    name = 'T_Bay'+label
    file = source.parent/(name+'.png')
    assert file.is_file(), 'Bake the V9 coat with GreywaterCoat.py first'
    task = u.AssetImportTask()
    task.filename = str(file)
    task.destination_path = '/Game/Surfaces'
    task.automated = True
    task.replace_existing = True
    task.save = False
    tools.import_asset_tasks([task])
    assert task.imported_object_paths, name
    image = assets.load_asset('/Game/Surfaces/'+name)
    compression = u.TextureCompressionSettings
    mode = {'Nap':compression.TC_NORMALMAP,'Hair':compression.TC_BC7,'Coat':compression.TC_BC7}[label]
    size = {'Hair':2048,'Coat':8192,'Nap':4096}[label]
    image.set_editor_property('compression_settings',mode)
    image.set_editor_property('srgb',label=='Coat')
    # The coarse levels of this small atlas cannot resolve the cutouts.
    # Keep its whole 5.33 MiB mip chain while the horse is loaded. The
    # much larger coat and nap still stream with distance.
    image.set_editor_property('never_stream',label=='Hair')
    # Keep sharpening off the card edges. Preserve the masked area through
    # the mip chain at the same threshold used by the depth and colour passes.
    mips = u.TextureMipGenSettings
    mode = {'Coat':mips.TMGS_SHARPEN4,'Hair':mips.TMGS_SIMPLE_AVERAGE,'Nap':mips.TMGS_FROM_TEXTURE_GROUP}
    image.set_editor_property('mip_gen_settings',mode[label])
    if label=='Hair':
        image.set_editor_property('do_scale_mips_for_alpha_coverage',True)
        image.set_editor_property('alpha_coverage_thresholds',u.Vector4(0.,0.,0.,hair_cutoff))
    image.set_editor_property('max_texture_size',size)
    if label!='Nap':
        image.set_editor_property('compression_no_alpha',False)
    assert image.blueprint_get_size_x()==image.blueprint_get_size_y()==size
    assert image.get_editor_property('never_stream')==(label=='Hair')
    save(image)
    u.log('BAY_MAP '+image.get_path_name()+' '+str(size)+' '+str(image.get_editor_property('compression_settings')))
    return image


def hair_movement(mat):
    # Offset only the masked locks. Previous offsets give temporal AA a
    # matching velocity instead of leaving streaks across the neck.
    edit = u.MaterialEditingLibrary
    def node(kind,x,y):
        return edit.create_material_expression(mat,kind,x,y)
    wave = node(u.MaterialExpressionCustom,-515,-1130)
    wave.set_editor_property('description','Bay wind and inertia')
    wave.set_editor_property('code',(root/'Tools/BayWind.hlsl').read_text())
    wave.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs = {
        'Coord':node(u.MaterialExpressionTextureCoordinate,-950,-2260),
        'Finish':node(u.MaterialExpressionTextureCoordinate,-950,-2110),
        'Sculpt':node(u.MaterialExpressionPreSkinnedPosition,-950,-1960),
        'TimeSec':node(u.MaterialExpressionTime,-950,-1810),
        'LiveFlow':node(u.MaterialExpressionScalarParameter,-950,-1660)
    }
    inputs['Finish'].set_editor_property('coordinate_index',1)
    inputs['LiveFlow'].set_editor_property('parameter_name','LiveFlow')
    for i,key in enumerate(('Brow','Crest','Ridge','Withers','Switch')):
        y = -1470+i*295
        history = node(u.MaterialExpressionPreviousFrameSwitch,-920,y)
        for prev,pin in enumerate(('Current Frame','Previous Frame')):
            param = node(u.MaterialExpressionVectorParameter,-1270,y+prev*136)
            param.set_editor_property('parameter_name',('Prev' if prev else '')+key)
            assert edit.connect_material_expressions(param,'',history,pin)
        inputs[key if key!='Switch' else 'Brush'] = history
    pins = []
    for name in inputs:
        pin = u.CustomInput()
        pin.set_editor_property('input_name',name)
        pins.append(pin)
    wave.set_editor_property('inputs',pins)
    for name,source_node in inputs.items():
        assert edit.connect_material_expressions(source_node,'',wave,name)
    world = node(u.MaterialExpressionTransform,-240,-1120)
    world.set_editor_property('transform_source_type',u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
    world.set_editor_property('transform_type',u.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    assert edit.connect_material_expressions(wave,'',world,'')
    assert edit.connect_material_property(world,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)


def material(hair=False):
    # Only the hair needs the masked depth pass. Keep all the coat and
    # eye work out of the overlapping layers of the mane and tail.
    if hair:
        atlas = assets.load_asset('/Game/Surfaces/T_BayHair') if rebuild=='wind' else coat_map('Hair')
        assert atlas
        maps = {'Strand':atlas}
    elif rebuild=='groom':
        # Both shaders change, but only the 2K hair atlas was rebaked.
        maps = {label:assets.load_asset('/Game/Surfaces/T_Bay'+label) for label in ('Coat','Nap')}
        assert all(maps.values()), 'A groom pass needs the existing coat and normal maps'
    else:
        maps = {'Coat':coat_map('Coat'),'Nap':coat_map('Nap')}
    name = 'M_BayHair' if hair else 'M_Bay'
    path = '/Game/Materials/'+name
    edit = u.MaterialEditingLibrary
    if assets.does_asset_exist(path):
        mat = assets.load_asset(path)
        edit.delete_all_material_expressions(mat)
    else:
        mat = tools.create_asset(name,'/Game/Materials',u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('two_sided',True)
    if hair:
        mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        mat.set_editor_property('opacity_mask_clip_value',hair_cutoff)
    mat.set_editor_property('tangent_space_normal',True)
    edit.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    edit.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    custom = edit.create_material_expression(mat,u.MaterialExpressionCustom,-420,0)
    custom.set_editor_property('description',name)
    custom.set_editor_property('code',(root/'Tools'/(name+'.hlsl')).read_text())
    kind = u.CustomMaterialOutputType
    prop = u.MaterialProperty
    custom.set_editor_property('output_type',kind.CMOT_FLOAT3)
    inputs = {'Coord':u.MaterialExpressionTextureCoordinate,'Finish':u.MaterialExpressionTextureCoordinate,
              'Sculpt':u.MaterialExpressionPreSkinnedPosition,'Paint':u.MaterialExpressionVertexColor}
    if hair:
        del inputs['Sculpt']
        inputs['LookTS'] = u.MaterialExpressionCameraVectorWS
    pins = []
    for label in [*inputs,*maps]+([] if hair else ['SurfaceRoughness']):
        item = u.CustomInput()
        item.set_editor_property('input_name',label)
        pins.append(item)
    custom.set_editor_property('inputs',pins)
    outputs = {'Bump':prop.MP_NORMAL,'AO':prop.MP_AMBIENT_OCCLUSION,'Rough':prop.MP_ROUGHNESS,'Spec':prop.MP_SPECULAR}
    if hair:
        outputs['Scatter'] = prop.MP_EMISSIVE_COLOR
    pins = []
    for label in outputs:
        item = u.CustomOutput()
        item.set_editor_property('output_name',label)
        item.set_editor_property('output_type',kind.CMOT_FLOAT3 if label in ('Bump','Scatter') else kind.CMOT_FLOAT1)
        pins.append(item)
    custom.set_editor_property('additional_outputs',pins)
    for i,(key,node_type) in enumerate(inputs.items()):
        node = edit.create_material_expression(mat,node_type,-1050,i*175)
        if key=='Coord':
            uv = node
        if key=='Finish':
            node.set_editor_property('coordinate_index',1)
        if key=='LookTS':
            basis = edit.create_material_expression(mat,u.MaterialExpressionTransform,-750,i*175)
            basis.set_editor_property('transform_source_type',u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD)
            basis.set_editor_property('transform_type',u.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
            assert edit.connect_material_expressions(node,'',basis,'')
            node = basis
        if key=='Sculpt':
            interp = edit.create_material_expression(mat,u.MaterialExpressionVertexInterpolator,-750,i*175)
            assert edit.connect_material_expressions(node,'',interp,'')
            node = interp
        assert edit.connect_material_expressions(node,'',custom,key)
    for i,(label,texture) in enumerate(maps.items()):
        node = edit.create_material_expression(mat,u.MaterialExpressionTextureSample,-950,760+i*380)
        node.set_editor_property('texture',texture)
        sample = u.MaterialSamplerType
        mode = {'Coat':sample.SAMPLERTYPE_COLOR,'Nap':sample.SAMPLERTYPE_NORMAL,'Strand':sample.SAMPLERTYPE_LINEAR_COLOR}
        node.set_editor_property('sampler_type',mode[label])
        assert edit.connect_material_expressions(node,'RGB',custom,label)
        if label=='Coat':
            assert edit.connect_material_expressions(node,'A',custom,'SurfaceRoughness')
        if label=='Strand':
            node.set_editor_property('automatic_view_mip_bias',False)
            # One sample even in the masked depth pass. Resolve separate
            # hairs near the camera and use their shared footprint farther out.
            coverage = edit.create_material_expression(mat,u.MaterialExpressionCustom,-422,773)
            coverage.set_editor_property('description','Bay strand coverage')
            coverage.set_editor_property('output_type',kind.CMOT_FLOAT1)
            coverage.set_editor_property('code',
                'float span = 2048. * max(abs(ddx(UV.x)), abs(ddy(UV.x)));\n'
                # Retain a shadow under the dense lanes. Reserve cutouts for
                # the resolved edges and raised veil, with no temporal noise.
                'float core = .49 * Bed * (UV.x < .625 ? 1. : 0.);\n'
                'return lerp(max(Fibres, core), Bed, smoothstep(1.65, 6.25, span));')
            pins = []
            for key in ('UV','Fibres','Bed'):
                item = u.CustomInput()
                item.set_editor_property('input_name',key)
                pins.append(item)
            coverage.set_editor_property('inputs',pins)
            assert edit.connect_material_expressions(uv,'',coverage,'UV')
            assert edit.connect_material_expressions(node,'B',coverage,'Fibres')
            assert edit.connect_material_expressions(node,'A',coverage,'Bed')
            assert edit.connect_material_property(coverage,'',prop.MP_OPACITY_MASK)
    assert edit.connect_material_property(custom,'',prop.MP_BASE_COLOR)
    for label,pin in outputs.items():
        assert edit.connect_material_property(custom,label,pin)
    if hair:
        hair_movement(mat)
    # The headless import saves the graph. The render pass compiles it for SM6.
    save(mat)


def lods(body):
    assert mesh_tools.regenerate_lod(body,3,False,False)
    u.log('BAY_LOD '+str([mesh_tools.get_num_verts(body,i) for i in range(3)]))
    save(body)


def make_clip(name,frames):
    label = 'ValeHorse_'+name
    if assets.does_asset_exist(folder+'/'+label):
        clip = assets.load_asset(folder+'/'+label)
        assert clip.get_skeleton()==skeleton
    else:
        factory = u.AnimSequenceFactory()
        factory.set_editor_property('target_skeleton',skeleton)
        factory.set_editor_property('preview_skeletal_mesh',body)
        clip = tools.create_asset(label,folder,u.AnimSequence,factory)
    assert clip
    ctrl = clip.controller
    ctrl.open_bracket('Bake '+label,False)
    try:
        ctrl.remove_all_bone_tracks(False)
        ctrl.set_frame_rate(u.FrameRate(data['fps'][name],1),False)
        ctrl.set_number_of_frames(u.FrameNumber(len(frames)-1),False)
        scales = [u.Vector(1,1,1)]*len(frames)
        for i,bone in enumerate(data['bones']):
            samples = [frame[i] for frame in frames]
            pos = [u.Vector(100*x,100*y,100*z) for x,y,z,*_ in samples]
            rot = [u.Quat(*sample[3:]) for sample in samples]
            assert ctrl.add_bone_curve(bone,False),bone
            assert ctrl.set_bone_track_keys(bone,pos,rot,scales,False),bone
        u.BlackthornForge.finish_figure_tracks(clip)
    finally:
        ctrl.close_bracket(False)
    clip.set_editor_property('enable_root_motion',name.endswith('Travel'))
    clip.set_preview_skeletal_mesh(body)
    save(clip)
    u.log('BAY_BAKED '+label+' duration='+str(clip.get_play_length()))


def check_compressed(clip,name,frames):
    """Reopen the saved clips in a fresh commandlet with BAY_STAGE=verify."""
    evaluate = u.AnimPoseExtensions
    opts = u.AnimPoseEvaluationOptions()
    opts.set_editor_property('optional_skeletal_mesh',body)
    opts.set_editor_property('evaluation_type',u.AnimDataEvalType.COMPRESSED)
    tips = ['Forelock','PollFall','ManeHigh','ManeMid','ManeLow','WithersFall','TailTip']
    tracks = {bone:[] for bone in tips}
    error = 0.
    for f,frame in enumerate(frames):
        pose = evaluate.get_anim_pose_at_time(clip,f/data['fps'][name],opts)
        assert evaluate.is_valid(pose),name
        for bone,track in tracks.items():
            t = evaluate.get_bone_pose(pose,bone,u.AnimPoseSpaces.LOCAL).translation
            point = (t.x,t.y,t.z)
            target = frame[data['bones'].index(bone)]
            error = max(error,math.dist(point,[100*x for x in target[:3]]))
            track.append(point)
    spans = [math.hypot(*(max(a)-min(a) for a in zip(*track))) for track in tracks.values()]
    u.log('BAY_FLOW '+name+' compressed tip motion (mm) '+str([round(10*v,2) for v in spans])+
          ' max error (mm) '+str(round(10*error,3)))
    assert min(spans)>.10 and error<.2,name


if rebuild in ('all','material','groom'):
    material()
if rebuild in ('all','material','wind','hair','groom'):
    material(hair=True)
if rebuild in ('all','skin','groom'):
    assert u.BlackthornForge.bake_model(str(source.with_suffix('.btk')))
    assert u.BlackthornForge.bake_figure(str(source.with_suffix('.btr')))
body = assets.load_asset(folder+'/ValeHorse_Body')
skeleton = assets.load_asset(folder+'/ValeHorse_Skeleton')
assert body and skeleton
if rebuild in ('all','skin','lods','groom'):
    lods(body)
if rebuild in ('all','clips','skin','lods'):
    for name,frames in data['frames'].items():
        make_clip(name,frames)
    save(skeleton)
if rebuild not in ('material','wind','hair'):
    assert mesh_tools.get_lod_count(body)==3
    counts = [mesh_tools.get_num_verts(body,i) for i in range(3)]
    assert counts[0]>counts[1]>counts[2]>0,counts
    assert all(mesh_tools.get_num_sections(body,i)==2 for i in range(3))
    assert [m.material_interface.get_name() for m in body.materials]==['M_Bay','M_BayHair']
    for name,frames in data['frames'].items():
        clip = assets.load_asset(folder+'/ValeHorse_'+name)
        assert clip and clip.get_skeleton()==skeleton
        assert abs(clip.get_play_length()*data['fps'][name]+1-len(frames))<.001
        assert clip.get_editor_property('enable_root_motion')==name.endswith('Travel')
        if rebuild=='verify':
            check_compressed(clip,name,frames)
    u.log('BAY_READY vertices='+str(counts)+' sequences='+str(len(data['frames'])))
