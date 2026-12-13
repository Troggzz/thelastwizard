"""Prepare the eight summons from the player's 1536x1024 reference illustration.
Run with the source PNG path and optionally a school name such as wind.
Only this offline tool needs OpenCV and NumPy.
Each atlas uses 4 columns, 3 rows of 144 px cells. No mipmaps or colorkey.
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'assets'/'familiars'
# Frame, mirror to face right, articulated regions (x,y,radius,back-swing x/y).
# Pivots are measured within each original, unmirrored crop.
PARTS = {
 'fire': ((0,0,377,511), False, [(73,75,145,55,70),(330,153,97,-26,60),(282,414,160,-87,-35),(221,158,53,-13,-20),(151,279,67,-16,-35)]),
 'ice': ((377,0,756,494), False, [(85,85,107,-32,64),(263,386,109,-67,-58),(281,255,100,-17,-41),(56,245,92,50,22)]),
 'storm': ((756,0,1134,498), False, [(218,59,138,-60,40),(167,385,136,-78,-65),(231,249,90,-32,-38),(308,315,60,-36,-20)]),
 'water': ((1134,0,1536,498), True, [(329,82,124,-65,-30),(80,206,85,3,53),(275,335,103,51,-57),(71,381,92,48,16)]),
 'wind': ((0,511,376,1008), False, []),  # Separate feather and talon rig below.
 'earth': ((377,517,752,991), False, [(277,266,99,-42,-60),(186,351,88,-68,-52),(60,247,90,29,6),(155,103,93,-18,31)]),
 'light': ((754,514,1154,1018), False, [(299,269,120,-24,-66),(245,100,151,-57,-4),(73,208,89,14,63),(92,349,80,47,-17),(295,367,73,-61,-57)]),
 'dark': ((1154,510,1536,1006), True, [(293,95,155,-48,99),(82,166,109,53,49),(264,388,133,36,-79),(115,278,76,37,-21)])}


def extract(image, key, rect):
    rgb = np.array(image.crop(rect)).astype(np.float32)
    # Warm grey paper varies across the scan. Measure chroma separately from
    # brightness to retain very pale blue ice, snow, white fur and golden sparks.
    d = rgb - [212,202,197]
    difference = np.maximum(np.abs(d.mean(axis=2)),np.ptp(d,axis=2)*1.52)
    alpha = np.clip((difference-9)/23,0,1)
    count,ids,stats,_=cv2.connectedComponentsWithStats((alpha>.15).astype('uint8'))
    keep = stats[:,4] >= 18
    keep[0]=False
    alpha *= keep[ids]
    # Remove spray and debris that belong at the point of contact, not in midair.
    limits = {'ice':[(0,306),(105,332),(156,350),(212,393),(230,411),(290,429),(311,399),(378,355)],
              'storm':[(0,347),(83,362),(143,451),(190,469),(256,424),(378,326)],
              'earth':[(0,314),(64,322),(112,359),(168,400),(218,399),(251,363),(297,357),(375,291)],
              'light':[(0,384),(90,389),(187,369),(250,397),(305,366),(379,381),(400,381)]}
    yy,xx=np.indices(alpha.shape)
    if key=='fire':
        alpha *= np.clip((rgb[:,:,0]-rgb[:,:,2]-21)/45,0,1)
    if key=='dark':
        alpha *= np.clip((rgb[:,:,2]-rgb[:,:,1]+6)/16,0,1)
        alpha[(xx<27)&(yy>330)]=0
    if key in limits:
        u,v=zip(*limits[key]); edge=np.interp(xx,u,v)
        alpha *= np.clip((edge-yy)/9,0,1)
    if key=='wind':
        alpha *= np.clip((417-yy+.09*xx)/15,0,1)
    # Unmix the paper at fractional edges before resampling with premultiplied alpha.
    rgb = np.clip([212,202,197]+d/np.maximum(.33,alpha[:,:,None]),0,255)
    return np.dstack((rgb*alpha[:,:,None],255*alpha)).astype('float32')


def animate(body, parts, mirror):
    h,w=body.shape[:2]
    y,x=np.indices((h,w),dtype='float32'); dx=np.zeros_like(x);dy=dx.copy()
    for u,v,r,ex,ey in parts:
        weight=np.exp(-((x-u)**2+(y-v)**2)/(r*r*.78))
        dx+=weight*ex;dy+=weight*ey
    sheet=Image.new('RGBA',(576,432))
    for i,amount in enumerate((.2,.44,.67,.87,1.,.79,.40,.12,0.,-.14,.08,.32)):
        # Forepaws extend, wings fold and tails catch up at different speeds.
        mx,my=x-dx*amount,y-dy*amount
        # Use a second inverse estimate to prevent a long sweep clipping a paw.
        mx,my=(x-cv2.remap(dx,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*amount,
               y-cv2.remap(dy,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*amount)
        source=cv2.remap(body,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        shrunk=cv2.resize(source,(round(131*w/h),131),interpolation=cv2.INTER_AREA)
        alpha=shrunk[:,:,3:4]; color=shrunk[:,:,:3]*255/np.maximum(alpha,1)
        color += .52*(color-cv2.GaussianBlur(color,(3,3),.72))
        frame=Image.fromarray(np.clip(np.dstack((color, (alpha-10)*1.10)),0,255).astype('uint8'))
        if mirror:frame=ImageOps.mirror(frame)
        sheet.paste(frame,((i%4)*144+(144-frame.width)//2,(i//4)*144+6))
    return sheet


# Near/far wing angles, wing foreshortening, body pitch, near/far claw
# angles, tail fan. Frame 8 is the contact pose used by the game.
EAGLE_KEYS = (
    ( 10,  5, .93,   4, -22, -17,  8),
    (  0,  0, 1.0,   7, -31, -22,  3),
    ( -6,  9, .99,   3, -39, -29, -4),
    ( 12, 34, .78,  -6, -46, -38, -9),
    ( 31, 67, .52, -14, -54, -43,-15),
    ( 43, 86, .37, -19, -48, -41,-17),
    ( 36, 70, .53, -13, -24, -29, -8),
    ( 19, 38, .79,  -5,   4, -12,  3),
    ( -2,  2, 1.0,   0,  17,  -4, 11),
    ( 14, -7, .95,   5,   7,   8, 14),
    ( 45,-19, .86,  10, -13,   0, 10),
    ( 69,-37, .78,  14, -32, -19,  4),
)


def eagle_atlas(body):
    # The reference includes green wind ribbons. Leave those to the arena
    # effects so they don't flap with the feathers or follow a moving claw.
    body = body.copy()
    red, green, blue, _ = cv2.split(body)
    body[(green > red) | ((green > blue+4) & (red < green+6))] = 0
    _, labels, stats, _ = cv2.connectedComponentsWithStats((body[:,:,3]>35).astype('uint8'))
    body[labels != np.argmax(stats[1:,4])+1] = 0

    def cut(points):
        mask = np.zeros(body.shape[:2],np.uint8)
        cv2.fillPoly(mask,[np.array(points,np.int32)],1)
        return mask

    # Trace the overlaps in the unscaled scan, extending the roots slightly
    # under the breast so gaps cannot open around a rotating joint.
    near = cut([(0,0),(215,0),(216,197),(221,219),(239,250),(213,258),
                (195,257),(161,264),(118,259),(0,241)])
    far = cut([(216,94),(375,94),(375,233),(313,249),(303,242),
               (291,226),(261,217),(242,212),(223,216),(216,196)])
    fan = cut([(0,252),(87,252),(150,265),(181,261),(154,302),(138,380),(0,380)])
    foot = cut([(146,305),(176,280),(202,280),(216,312),(229,330),
                (255,315),(275,334),(267,375),(242,397),(137,396)])
    back = cut([(234,308),(253,292),(284,302),(369,316),(369,393),
                (269,386),(275,334),(255,315)])
    core = 1 - (near | far | fan | foot | back)
    core |= cut([(151,259),(207,240),(254,215),(288,219),(302,259),
                 (265,311),(189,303),(158,291)])
    pieces = [body*m[:,:,None] for m in (far,fan,back,foot,core,near)]
    sheet = Image.new('RGBA',(576,432))
    for i,(front,rear,spread,pitch,claw,talon,tail) in enumerate(EAGLE_KEYS):
        # All layers share the same shoulder anchor. Composite in premultiplied
        # colour at source resolution, with one filtered downsample per pose.
        canvas = np.zeros((544,544,4),np.float32)
        torso = cv2.getRotationMatrix2D((215,251), pitch, 1.)
        torso[:,2] += (70,20)
        rig = (((265,214),rear,spread), ((155,277),tail,.5+spread*.5),
               ((251,302),talon,1.), ((193,297),claw,1.),
               ((215,251),0,1.), ((210,247),front,spread))
        for layer,(pivot,angle,depth) in zip(pieces,rig):
            joint = cv2.getRotationMatrix2D(pivot,angle,1.)
            joint[:,:2] *= (.68+.32*depth,depth)
            joint[:,2] = pivot - joint[:,:2] @ pivot
            transform = torso @ np.vstack((joint,(0.,0.,1.)))
            rgba = cv2.warpAffine(layer,transform,(544,544))
            canvas *= 1. - rgba[:,:,3:4]/255.
            canvas += rgba
        small = cv2.resize(canvas,(144,144),interpolation=cv2.INTER_AREA)
        alpha = small[:,:,3:4]
        color = small[:,:,:3]*255/np.maximum(alpha,1)
        color += .44*(color-cv2.GaussianBlur(color,(3,3),.72))
        pixels = np.clip(np.dstack((color,(alpha-9)*1.09)),0,255).astype('uint8')
        # Reject tiny detached fragments from the overlaps between both feet.
        _, groups, sizes, _ = cv2.connectedComponentsWithStats((pixels[:,:,3]>40).astype('uint8'))
        keep = (groups == np.argmax(sizes[1:,4])+1).astype('uint8')
        pixels[cv2.dilate(keep,np.ones((3,3),np.uint8))==0] = 0
        sheet.paste(Image.fromarray(pixels),((i%4)*144,(i//4)*144))
    return sheet


def build(path, only=None):
    source=Image.open(path).convert('RGB')
    assert source.size==(1536,1024)
    if only and only not in PARTS:
        raise ValueError('Unknown school: '+only)
    OUT.mkdir(exist_ok=True)
    preview=Image.new('RGB',(1152,576),(19,27,52))
    for i,(key,(rect,mirror,parts)) in enumerate(PARTS.items()):
        if only and key != only:
            continue
        body=extract(source,key,rect)
        sheet=eagle_atlas(body) if key=='wind' else animate(body,parts,mirror)
        sheet.save(OUT/(key+'.png'))
        if key=='wind':
            chart=Image.new('RGB',sheet.size,(19,27,52))
            chart.paste(sheet,mask=sheet)
            chart.resize((1152,864),0).save(ROOT/'review'/'eagle-poses.png')
        frame=sheet.crop((0,288,144,432)).resize((288,288),0)
        preview.paste(frame,((i%4)*288,(i//4)*288),frame)
    if not only:
        preview.save(ROOT/'review'/'familiar-cutouts.png')


if __name__=='__main__':
    build(*sys.argv[1:])
