"""Follow eight fixed window centres, comparing adjacent UHD frames in camera space.
Usage: python3 window_check.py reference/Flight-OneTake-Cameras.json frames [other_frames]
Each folder must include 00290.jpg to 00353.jpg by default. Dependencies: numpy, Pillow.
Optional --sheet FILE.png shows the first 24 samples of each window, in folder order.
"""
from pathlib import Path
import argparse, json
import numpy as np
from PIL import Image

# Primitive name and first source vertex, followed by the centre in Z-up metres.
WINDOWS = {
    'C02-0': (-76.23358, -42.058937, 18.189753),
    'C06-0': (-53.449318, -23.297005, 45.34008),
    'C06-9': (-52.550682, -23.297005, 45.34008),
    'C06-18': (-50.194305, -22.292557, 36.53016),
    'C08-18': (-61.6568, -21.678867, 37.0956),
    'C10-0': (-19.64, -45.829, 7.2349997),
    'C19-65': (27.34, -13.49698, 23.755001),
    'C19-103': (16.941, -9.254601, 9.065001)
}

def project(f):
    p = np.asarray(f['p'])
    off = np.array(list(WINDOWS.values()), dtype=np.float32) - p
    look = np.asarray(f['at']) - p
    look /= np.linalg.norm(look)
    right = np.cross(look, [0., 0., 1.])
    right /= np.linalg.norm(right)
    up = np.cross(right, look)
    r = np.deg2rad(f['roll'])
    cs, ss = np.cos(r), np.sin(r)
    h = off @ (right * cs + up * ss)
    v = off @ (up * cs - right * ss)
    z = off @ look
    scale = 3840. * f['lens'] / 36. / z
    return np.column_stack([1920. + h * scale, 1080. - v * scale, z])

def evaluate(options):
    frames = json.loads(options.track.read_text())['frames']
    count = len(options.folders)
    thumb = Image.new('RGB', (20*24, count * len(WINDOWS) * 36))
    for j, folder in enumerate(options.folders):
        samples = []
        for i, f in enumerate(frames[options.start:options.start+64],options.start):
            xy = project(f)
            values = []
            with Image.open(folder / f'{i:05}.jpg') as im:
                if im.size != (3840,2160) or f['i'] != i:
                    raise ValueError(f'Check numbered UHD frame {i}')
                for k, (x,y,z) in enumerate(xy):
                    crop = im.crop((int(x)-10, int(y)-18, int(x)+10, int(y)+18))
                    a = np.asarray(crop.convert('L')).astype(float)
                    # The two adjacent C06 lights need a narrower sampling kernel.
                    d = 1 if k>1 else .65
                    dx = (np.arange(20.) + .5 - 10. + int(x) - x) * z/360.
                    dy = (np.arange(36.) + .5 - 18. + int(y) - y) * z/360.
                    weight = np.exp(-.5*((dx[None,:]/(2.15*d))**2 + (dy[:,None]/5.5)**2))
                    values.append((a*weight).sum() / weight.sum())
                    if i-options.start<24:
                        thumb.paste(crop, ((i-options.start)*20, (k*count+j)*36))
            samples.append(values)
        step = np.abs(np.diff(samples, axis=0))
        print(folder)
        print('Mean absolute luminance change by window (8-bit)')
        for name, m in zip(WINDOWS, np.mean(step, axis=0)):
            print(name, round(m,3))
        print('Mean', round(step.mean(),3),'peak',round(step.max(),3),
              'jumps >20',int((step>20).sum()),'of',step.size)
    if options.sheet:
        thumb.resize((960,thumb.height*2),Image.Resampling.NEAREST).save(options.sheet)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('track',type=Path)
    parser.add_argument('folders',type=Path,nargs='+')
    parser.add_argument('--sheet',type=Path)
    parser.add_argument('--start',type=int,default=290)
    evaluate(parser.parse_args())
