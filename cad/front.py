"""h0neyb0t 1U faceplate. Run alongside rackpi5.py, facets.json and JetBrainsMono-Regular.ttf.
Additional Python dependency: fonttools. Coordinates are mm, XY is the front, +Z toward you.
"""
from rackpi5 import *
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
F=json.loads((HERE/'facets.json').read_text())
THICK=3.2
RELIEF=.6
class Letter(BasePen):
    def __init__(self,s):
        super().__init__(s);self.paths=[]
    def _moveTo(self,q):self.paths.append([np.array(q,dtype=float)])
    def _lineTo(self,q):self.paths[-1].append(np.array(q,dtype=float))
    def _qCurveToOne(self,c,p):
        start=self.paths[-1][-1]
        for t in np.arange(1,8)/7:
            self.paths[-1].append((1-t)**2*start+2*t*(1-t)*np.array(c)+t*t*np.array(p))
    def _curveToOne(self,b,c,p):
        a=self.paths[-1][-1]
        for t in np.arange(1,9)/8:
            self.paths[-1].append((1-t)**3*a+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(p))
    def _closePath(self): pass
def wordmark(center=-45.8):
    font=TTFont(HERE/'JetBrainsMono-Regular.ttf')
    s=font.getGlyphSet(); cmap=font.getBestCmap(); offset=0; contours=[]
    for ch in "h0neyb0t":
        glyph=s[cmap[ord(ch)]]
        pen=Letter(s);glyph.draw(pen)
        contours.extend([np.array(q)+[offset,0] for q in pen.paths])
        offset+=glyph.width
    sc=9.78/font['head'].unitsPerEm
    shape=C()
    for v in contours:
        region=poly(v*sc)
        shape=(shape-region)+(region-shape)
    x,y,X,Y=shape.bounds()
    return shape.translate([center-(x+X)/2,21.5-(y+Y)/2]).simplify(.012)
def union2(paths):
    return C.batch_boolean([poly(p) for p in paths],Op.Add)
def layers():
    raw=F
    body=poly(raw["panel"])-union2(raw["open"])
    logo=union2(raw['raised'])-union2(raw['eyes'])
    ink=logo+wordmark(-45.8)
    assert (ink-body).area()<1e-5
    return body,ink
