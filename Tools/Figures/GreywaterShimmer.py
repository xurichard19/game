"""Measure one-frame flashes in uncompressed 900p HorseWind captures in Blender.

Run after Play.cmd horsecheck 900p wind. An optional -- <folder> reads an
earlier set of captures. The camera and pose are fixed for the first shot.
"""
from pathlib import Path
import sys

import bpy as b
import numpy as np


# Pixel bounds in the first HorseWind shot, measured from the upper left.
LOCKS = {
    'forelock':(442,145,612,349),
    'crest':(766,132,1004,267),
    'mane':(853,268,1078,474),
    'ends':(1008,467,1252,724),
}
REGIONS = dict(LOCKS,eye=(594,296,699,381))
# Exclude the impulses at 17 and 104 and never difference across a cut.
WINDOWS = {'sheltered':[(3,16),(79,102)],'gust':[(18,56)],'breeze':[(109,172)]}


def luma(folder,frame):
    image = b.data.images.load(str(folder/f'Wind{frame:03d}.png'),check_existing=False)
    try:
        image.colorspace_settings.name = 'Non-Color'
        width,height = image.size
        assert (width,height)==(1600,900), 'Expected the 900p wind review'
        pixels = np.empty(height*width*4,'f')
        image.pixels.foreach_get(pixels)
    finally:
        b.data.images.remove(image)
    view = pixels.reshape(height,width,4)[::-1]
    weights = np.array([.2126,.7152,.0722],'f')
    return {name:255*(view[y:v,x:u,:3]@weights) for name,(x,y,u,v) in REGIONS.items()}


def count_flashes(folder,windows):
    counts = {name:np.zeros(3,dtype=np.int64) for name in REGIONS}
    for start,end in windows:
        previous = luma(folder,start)
        current = luma(folder,start+1)
        for frame in range(start+2,end+1):
            following = luma(folder,frame)
            for key,pixels in current.items():
                # Both neighbours must be brighter, or both darker. A single
                # passing edge can also flash, so report moving shots separately.
                before = pixels-previous[key]
                after = pixels-following[key]
                height = np.maximum(np.minimum(before,after),np.minimum(-before,-after))
                counts[key] += (pixels.size,np.count_nonzero(height>8),np.count_nonzero(height>20))
            previous,current = current,following
    counts['hair'] = sum(counts[key] for key in LOCKS)
    return counts


if __name__=='__main__':
    folder = Path('Saved/Dev/Valehorsewind/Saved/Screenshots/WindowsEditor')
    if '--' in sys.argv:
        folder = Path(sys.argv[sys.argv.index('--')+1])
    print('Window     Region       Pixels   Flashes >8   Flashes >20')
    for label,windows in WINDOWS.items():
        for key,(samples,low,high) in count_flashes(folder.resolve(),windows).items():
            print(f'{label:10} {key:9} {samples:9} {low/samples:11.4%} {high/samples:12.4%}')
