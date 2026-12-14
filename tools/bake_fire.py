"""Bake looping pixel flames offline. No numpy dependency in the game."""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / 'assets/vfx/elemental'
S = 128
Y,X = np.mgrid[:S,:S]/64-1
PI=np.pi
sin,cos=np.sin,np.cos
palette=np.array([(0,0,0,0),(107,15,40,215),(193,22,19,255),(255,63,9,255),
                  (255,130,8,255),(255,204,26,255),(255,246,132,255),(255,255,226,255)],np.uint8)


def bake(kind,t):
    x,y=X,Y
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    if kind in ('nova','sun','vortex'):
        u=x*cos(t)+y*sin(t)
        v=y*cos(t)-x*sin(t)
    else:
        u=x
        v=y+t*.35
    # Advect smaller folds through the outer silhouette and fracture its rim.
    f=sin(9*u+2*sin(6*y+2*t)+t)*sin(9*y+2*t+sin(5*x-t))
    g=sin(19*u+3*sin(7*y+3*t)-t)*cos(14*y+4*t+2*sin(8*u+t))
    n=.53*f+.31*g+.16*sin(38*x+6*t)*sin(39*y+5*t+sin(21*x))
    if kind=='flame':
        z=(.85-y)/1.8
        q=x+.18*z*sin(8*z-2*t)+.09*sin(11*z-3*t+4*x)
        h=.5-z*.63+.12*cos(9*x+3*z-t)
        fire=np.minimum(h-abs(q)+.30*n,.88-y+.1*f)
    elif kind=='wave':
        # Curl the lip inwards, with a pocket of air below it.
        b=np.arctan2(y+.08,x-.18)
        d=np.hypot(x-.18,y+.08)
        ring=.155-abs(d-(.43-.095*b))
        crest=np.minimum(ring,.44-b*.23)
        foot=.35-abs(x+.42-.3*y)-.25*abs(y-.46)
        fire=np.maximum(crest,foot)+.145*n
        fire=np.minimum(fire,.89-r+.07*f)
    elif kind=='nova':
        fire=.5-r+.08*sin(7*a-4*r+t)+.06*cos(12*a+2*t)+.065*sin(19*a-3*t)+.34*n
        fire+=.12*np.maximum(0,sin(9*a+1.4*sin(6*a)+t))**8
    elif kind=='sun':
        fire=.54-r+.15*n+.16*np.maximum(0,sin(9*a-9*r+3*t))**4
        fire=np.maximum(fire,.05-abs(r-.71+.1*sin(5*a+2*t))+.09*g)
    elif kind=='vortex':
        fire=.135-abs(r-.57-.19*sin(2*a+5*r+2*t))+.19*n
    else:
        fire=.34-np.hypot(x-.36,y)+.12*n
        fire=np.maximum(fire,.21+.18*x-abs(y+.12*sin(6*x+2*t))+.21*n-.7*np.maximum(x-.4,0))
    fire=np.minimum(fire,1.6*(.94-r)+.055*g)
    idx=np.digitize(fire,[-.034,0,.04,.085,.135,.19,.27])
    return palette[idx]


for kind in ('flame','wave','nova','sun','vortex','comet'):
    tiles=[bake(kind,i*2*PI/24) for i in range(24)]
    sheet=np.vstack([np.hstack(tiles[i:i+6]) for i in range(0,24,6)])
    Image.fromarray(sheet).save(ROOT/f'pyre_{kind}.png')
