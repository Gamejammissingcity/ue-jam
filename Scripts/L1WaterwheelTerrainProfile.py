"""Centimetre height field shared by generated terrain and its surface dressing."""
import math

BOUNDS = (430, -2120, 2900, 130)
ORIGIN = (1665, -995)

def smooth(a, b, value):
    t = max(0.0, min(1.0, (value-a)/(b-a)))
    return t*t*(3-2*t)

def bump(x, y, cx, cy, rx, ry, amplitude):
    q=((x-cx)/rx)**2+((y-cy)/ry)**2
    return amplitude*max(0,1-q)**2

def height(x, y):
    # Keep the whole approach, gate, wheel and canal flush with original collision.
    path_x=1700+.15*(y+150)
    route=smooth(230,440,abs(x-path_x))
    canal=max(580-x,x-1780,-1640-y,y-80)
    clearance=smooth(0,180,canal)
    edge=min(x-BOUNDS[0],BOUNDS[2]-x,y-BOUNDS[1],BOUNDS[3]-y)
    fade=smooth(0,160,edge)
    broad=(bump(x,y,2510,-1150,590,1050,65)
           +bump(x,y,2310,-1770,450,390,38)
           +bump(x,y,2670,-450,320,510,43)
           +bump(x,y,650,-1820,250,340,27))
    # Connected wavy shelf alongside the path, with small shoulder lobes.
    shoulder=2050+65*math.sin(y*.004)+24*math.sin(y*.012)
    shelf=22*math.exp(-((x-shoulder)/170)**2)*smooth(-2050,-1750,y)*(1-smooth(-200,100,y))
    roots=bump(x,y,2660,-1510,190,240,16)+bump(x,y,2460,-2020,220,220,14)
    detail=(3.2*math.sin(x*.019+y*.009)+2.0*math.cos(y*.027-x*.012))
    return .6+max(0,broad+shelf+roots+detail)*route*clearance*fade

def slope(x,y):
    return ((height(x+5,y)-height(x-5,y))/10,(height(x,y+5)-height(x,y-5))/10)

def old_height(x,y):
    result=0
    for cx,cy,rx,ry,h in [(2440,-1480,340,430,25),(2610,-640,320,410,33),(2240,-1920,340,200,18),(610,-1850,180,230,12)]:
        q=((x-cx)/rx)**2+((y-cy)/ry)**2
        if q<1:result=max(result,-h+2*h*math.sqrt(1-q))
    return result
