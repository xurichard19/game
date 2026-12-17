"""Studio gait study for V7, --v8 or --v9. Use --bridge or --wind for Unreal.
Pass a previous capture folder to --compare for strides or --compare-hair for wind."""
from pathlib import Path
from mathutils import Vector
from math import pi, cos, sin, radians
import sys
import bpy as b

sys.path.insert(0,str(Path(__file__).resolve().parent))
from GreywaterStride import GAITS, FPS

ROOT = Path.cwd()
ART = ROOT/'docs/design/characters'
version = 9 if '--v9' in sys.argv else 8 if '--v8' in sys.argv else 7
TEMP = ROOT/'Saved'/('GreywaterGaits'+(str(version) if version>7 else ''))
TEMP.mkdir(exist_ok=True)
STEM = f'ValeHorse-v{version}'
W,H = 1280,800


def frame_path(i, f):
    return TEMP/f'{i}_{f:03d}.png'


def floor_ticks():
    # Low bronze inlays immediately in front of the hoof track. In the
    # tracking shot, a planted hoof and its nearest inlay move together.
    vertices,faces = [],[]
    for i in range(-16,14):
        for j in range(4):
            x = i+j/4
            dx = .012 if not j else .006
            dy = .207 if not j else .092
            faces.append(tuple(range(len(vertices),len(vertices)+4)))
            vertices.extend([(x-dx,-1.15,.0004),(x+dx,-1.15,.0004),
                             (x+dx,-1.15+dy,.0004),(x-dx,-1.15+dy,.0004)])
    data = b.data.meshes.new('Track marks')
    data.from_pydata(vertices,[],faces)
    marks = b.data.objects.new(data.name,data)
    b.context.scene.collection.objects.link(marks)
    mat = b.data.materials.new('Inlaid brass')
    mat.diffuse_color = (.228,.145,.065,1)
    mat.metallic = .42
    mat.roughness = .52
    marks.data.materials.append(mat)
    return marks


def render():
    source = ROOT/'Saved' if '--draft' in sys.argv else ART
    b.ops.wm.open_mainfile(filepath=str(source/(STEM+'.blend')))
    scene = b.context.scene
    rig = b.data.objects['Horse | Rig']
    scene.camera = cam = b.data.objects['06 | Conformation']
    r = scene.render
    r.resolution_x,r.resolution_y = W,H
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    r.use_persistent_data = True
    r.engine = 'CYCLES'
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.cycles.use_animated_seed = False
    scene.cycles.device = 'CPU'
    test = '--samples' in sys.argv
    if test:
        r.resolution_percentage = 60
        scene.cycles.samples = 4
    ticks = floor_ticks()
    for i,gait in enumerate(GAITS):
        if '--shot' in sys.argv and i!=int(sys.argv[sys.argv.index('--shot')+1]):
            continue
        rig.animation_data.action = b.data.actions['Bay | '+gait.name+' | In place']
        theta = radians([12,2,6,36][i])
        target = Vector((-.12,0,1.143))
        cam.location = target+Vector((-11*sin(theta),-11*cos(theta),1.38 if i==3 else 1.02))
        cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale = [4.39,4.46,4.53,4.42][i]
        ticks.scale.x = gait.length/[4,5,6,6][i]
        frames = [[6],[6],[11],[3]][i] if test else range(gait.frames)
        for f in frames:
            dest = TEMP/f'test{i}.png' if test else frame_path(i,f)
            if '--resume' in sys.argv and dest.is_file():
                continue
            scene.frame_set(1+f)
            ticks.location.x = gait.length*f/gait.frames
            r.filepath = str(dest)
            b.ops.render.render(write_still=True)


def movie(scene,output):
    r = scene.render
    r.image_settings.media_type = 'VIDEO'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'
    r.filepath = str(ART/output)
    r.use_file_extension = False
    b.ops.render.render(animation=True)


def bridge(wind=False):
    b.ops.wm.read_factory_settings(use_empty=True)
    scene = b.context.scene
    scene.view_settings.view_transform = 'Standard'
    source = 'Valehorsewind' if wind else 'Valehorsecheck'
    folder = ROOT/'Saved/Dev'/source/'Saved/Screenshots/WindowsEditor'
    count = 3*174 if wind else 120+sum(gait.frames*(3 if i==0 else 4) for i,gait in enumerate(GAITS))
    prefix = 'Wind' if wind else 'Bay'
    mode = 'wind' if wind else 'film'
    shots = [folder/f'{prefix}{i:03d}.png' for i in range(count)]
    for shot in shots:
        if not shot.is_file():
            raise FileNotFoundError(str(shot)+f' is missing. Run Play.cmd horsecheck 900p {mode}.')
    strip = scene.sequence_editor_create().strips.new_image('Market Bridge',str(shots[0]),1,1)
    for shot in shots[1:]:
        strip.elements.append(shot.name)
    strip.duration = count
    scene.frame_start,scene.frame_end = 1,count
    r = scene.render
    r.fps = FPS
    r.resolution_percentage = 100
    r.resolution_x,r.resolution_y = strip.elements[0].orig_width,strip.elements[0].orig_height
    movie(scene,'ValeHorse-Wind.mp4' if wind else 'ValeHorse-Bridge.mp4')


def compare(previous,hair=False):
    """Play matching views at full and half speed without rescaling the pixels."""
    b.ops.wm.read_factory_settings(use_empty=True)
    scene = b.context.scene
    scene.view_settings.view_transform = 'Standard'
    strips = scene.sequence_editor_create().strips
    r = scene.render
    r.resolution_x,r.resolution_y = 1920,1080
    r.resolution_percentage = 100
    r.fps = FPS
    review = 'Valehorsewind' if hair else 'Valehorsecheck'
    current = ROOT/'Saved/Dev'/review/'Saved/Screenshots/WindowsEditor'
    if hair:
        # HorseReview holds the pose for 174 frames before the cut to profile.
        shots = [('Gust and recovery','Wind',0,104),('Breeze','Wind',104,70)]
    else:
        shots = []
        at = 120
        for i,gait in enumerate(GAITS):
            title = ('Walk','Trot','Canter, left lead','Canter, right lead')[i]
            shots.append((title,'Bay',at,gait.frames*2))
            at += gait.frames*(3 if not i else 4)
    def caption(text,channel,start,length,x,y,font,size,color):
        strip = strips.new_effect(text,type='TEXT',channel=channel,
                                  frame_start=start,length=length)
        strip.text = text
        strip.font_size = size
        strip.color = (*color,1.)
        strip.location = (x,y)
        path = Path('C:/Windows/Fonts')/font
        if path.is_file():
            strip.font = b.data.fonts.load(str(path),check_existing=True)
    start = 1
    for repeats in (1,2):
        for title,prefix,at,count in shots:
            frames = [f'{prefix}{n:03d}.png' for n in range(at,at+count)
                      for _ in range(repeats)]
            for channel,folder in enumerate((previous,current),1):
                assert all((folder/name).is_file() for name in frames)
                cut = strips.new_image(title,str(folder/frames[0]),channel,start)
                for name in frames[1:]:
                    cut.elements.append(name)
                cut.duration = len(frames)
                assert (cut.elements[0].orig_width,cut.elements[0].orig_height)==(1600,900)
                cut.crop.min_x = cut.crop.max_x = 322
                cut.transform.offset_x = -480 if channel==1 else 480
            rate = 'REAL TIME' if repeats==1 else 'HALF SPEED'
            caption(title+'      /      '+rate,3,start,len(frames),.5,.042,
                    'segoeui.ttf',33,(.88,.78,.61))
            start += len(frames)
    for channel,label,x in [(4,'Previous',.25),(5,'Updated',.75)]:
        caption(label,channel,1,start-1,x,.959,'georgia.ttf',43,(.97,.935,.87))
    scene.frame_start,scene.frame_end = 1,start-1
    if '--proof' in sys.argv:
        scene.frame_set(9)
        r.filepath = str(TEMP/('Hair.png' if hair else 'Stride.png'))
        b.ops.render.render(write_still=True)
        return
    movie(scene,'ValeHorse-Hair.mp4' if hair else 'ValeHorse-Stride.mp4')


def assemble():
    """Cut real-time strides together, omitting the duplicated loop keys."""
    b.ops.wm.read_factory_settings(use_empty=True)
    scene = b.context.scene
    strips = scene.sequence_editor_create().strips
    scene.view_settings.view_transform = 'Standard'
    r = scene.render
    r.fps = FPS
    r.resolution_percentage = 100
    r.resolution_x,r.resolution_y = W,H
    start = 1
    for i,gait in enumerate(GAITS):
        files = [frame_path(i,f) for f in range(gait.frames)] * (3 if i==0 else 4)
        assert all(f.is_file() for f in files)
        cut = strips.new_image(gait.name,str(files[0]),1,start)
        for path in files[1:]:
            cut.elements.append(path.name)
        cut.duration = len(files)
        title = 'Canter' if gait.lead else gait.name
        beat = ('FOUR BEATS','TWO BEATS','LEFT LEAD','RIGHT LEAD')[i]
        for channel,content,size,y,font,color in [
            (2,title,57,.884,'georgia.ttf',(.98,.945,.865,1)),
            (3,f'{beat}    /    {gait.speed:.2f} m/s',22,.813,'segoeui.ttf',(.844,.682,.443,1))]:
            caption = strips.new_effect(gait.name+str(channel),type='TEXT',channel=channel,
                                        frame_start=start,length=len(files))
            caption.text = content
            caption.font_size = size
            path = Path('C:/Windows/Fonts')/font
            if path.is_file():
                caption.font = b.data.fonts.load(str(path))
            caption.location = (.947,y)
            caption.anchor_x = 'RIGHT'
            caption.alignment_x = 'RIGHT'
            caption.color = color
        start += len(files)
    scene.frame_start,scene.frame_end = 1,start-1
    if '--proof' in sys.argv:
        for i,frame in enumerate((7,103,195,269)):
            scene.frame_set(frame)
            r.filepath = str(TEMP/f'Proof{i}.png')
            b.ops.render.render(write_still=True)
        return
    movie(scene,STEM+'-Gaits.mp4')


if __name__=='__main__' and ('--bridge' in sys.argv or '--wind' in sys.argv):
    bridge('--wind' in sys.argv)
elif __name__=='__main__' and '--compare' in sys.argv:
    compare(Path(sys.argv[sys.argv.index('--compare')+1]).resolve())
elif __name__=='__main__' and '--compare-hair' in sys.argv:
    compare(Path(sys.argv[sys.argv.index('--compare-hair')+1]).resolve(),hair=True)
elif __name__=='__main__':
    if '--encode' not in sys.argv:
        render()
    if '--samples' not in sys.argv and '--shot' not in sys.argv:
        assemble()
