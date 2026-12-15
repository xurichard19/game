"""Import the Blender bind weights and local animation samples next to the street meshes."""
import os
from pathlib import Path
import unreal

folder = Path(__file__).resolve().parents[2] / 'Saved/Dev/Workshop'
if not unreal.FigurePaving.bake_paving():
    raise RuntimeError('Could not sample High Wynd paving')
models = os.getenv('BLACKTHORN_MODELS', 'ValeKnight,ValeSorcerer,ValeWatchman,ValeWatcher,ValeBenediction,ValeLament')
for name in filter(None, models.split(',')):
    if not unreal.BlackthornForge.bake_figure(str(folder / (name + '.btr'))):
        raise RuntimeError('Could not bind ' + name)
    unreal.log('FIGURE_BOUND ' + name)
