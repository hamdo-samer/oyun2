"""Original low-resolution scenery and sprites, drawn at runtime."""
import math
import random
import pygame as pg

from arena import WIDTH, HEIGHT, Boss

C = pg.Color
WHITE = '#f2efe3'
MINT = '#62fce1'
AMBER = '#ffd083'
INK = '#0c1229'


def rect(s, color, x, y, w, h):
    pg.draw.rect(s, color, (int(x), int(y), int(w), int(h)))


def line(s, color, x, y, a, b, width=1):
    pg.draw.line(s, color, (int(x), int(y)), (int(a), int(b)), width)


def halo(s, x, y, color, radius):
    layer = pg.Surface((radius * 2, radius * 2), pg.SRCALPHA)
    for r in range(radius, 0, -2):
        tint = C(color)
        tint.a = int(102*(1-r/radius)**2)
        pg.draw.circle(layer, tint, (radius, radius), r)
    s.blit(layer, (int(x)-radius, int(y)-radius))


def background():
    rng = random.Random(84)
    s = pg.Surface((WIDTH, HEIGHT))
    for y in range(124):
        rect(s, C('#161b48').lerp(C('#ef827b'), (y/124)**1.7), 0, y, WIDTH, 1)
    for i in range(89):
        x, y = rng.randrange(WIDTH), rng.randrange(82)
        rect(s, rng.choice(['#897cad','#efe2bc','#cf87a5']), x,y,1,1)
    halo(s, 335, 71, '#ffab75', 75)
    for y in range(-42, 43):
        if y>10 and y%6==1:
            continue
        half = int(math.sqrt(42**2-y*y))
        rect(s,C('#ffefb0').lerp(C('#fd7267'),(y+42)/85),335-half,71+y,half*2+1,1)
    for x,y in [(10,62),(60,81),(298,58),(370,78),(392,44),(158,92)]:
        for k in range(5):
            rect(s, '#be6c91' if y>65 else '#856193',x+rng.randint(-20,36),y+k*2,rng.randint(12,58),2)
    for level,col in enumerate(('#653e73','#372d5d','#1d2145')):
        for x in range(-10,WIDTH,31):
            y=rng.randint(74,110)+level*6
            pg.draw.polygon(s,col,[(x-52,125),(x,y),(x+38,125)])
    rect(s,'#29294f',0,114,WIDTH,24)
    for _ in range(152):
        x,y = rng.randrange(WIDTH),rng.randrange(115,136)
        rect(s,'#f59287' if abs(x-335)<rng.randint(9,41) else '#654781',x,y,rng.randrange(3,18),1)
    for x,h in [(8,74),(38,44),(423,55),(453,92)]:
        rect(s,INK,x,130-h,19,h)
        rect(s,INK,x+3,124-h,12,6)
        rect(s,INK,x+9,112-h,2,14)
        for i in range(5):
            rect(s,'#51456d',x+3,137-h+i*6,8,2)
            rect(s,AMBER,x+13,137-h+i*6,3,2)
        rect(s,'#fe8a7d',x+9,112-h,2,3)
    rect(s,INK,0,135,WIDTH,165)
    rect(s,'#886085',0,135,WIDTH,2)
    for row,y in enumerate(range(140,298,19)):
        for x in range(-32 if row%2 else 0,WIDTH,64):
            rect(s,rng.choice(['#1a2140','#1f2847','#202947']),x+1,y,62,18)
            rect(s,'#303856',x+1,y,62,1)
            for dx in (4,58):
                rect(s,'#434565',x+dx,y+3,1,1)
    for y in [142,285]:
        rect(s,'#131933',0,y,WIDTH,8)
        for x in range(0,WIDTH,16):
            line(s,'#66515f',x,y+6,x+4,y+2,3)
    for x in (26,146,235,334,454):
        rect(s,INK,x-4,118,8,19)
        rect(s,'#475073',x-3,119,6,13)
        rect(s,AMBER,x-1,119,2,10)
        halo(s,x,123,AMBER,16)
    for x in [6,470]:
        rect(s,INK,x,145,5,140)
        for y in range(159,277,29):
            rect(s,MINT,x+1,y,2,12)
    return s


def draw_hero(s, player, t):
    x,y,f=int(player.x),int(player.y),player.facing
    pg.draw.ellipse(s,INK,(x-13,y+9,26,7))
    if player.grace and int(t*14)%2:
        return
    halo(s,x,y,MINT,25)
    stride = int(math.sin(player.stride)*3)
    for sign in (-1,1):
        rect(s,INK,x+sign*(4+stride)-2,y+4,5,8)
        rect(s,'#a2d5e5',x+sign*(4+stride)-2,y+9,5,2)
    for i in range(7):
        rect(s,'#c5504e',x-f*(8+i*2)-1,y-4+int(math.sin(t*5+i*.8)*2),3,3)
    rect(s,INK,x-7,y-5,15,13)
    rect(s,'#4195ad',x-5,y-4,11,9)
    rect(s,'#9af9ee',x-4,y-4,8,3)
    rect(s,INK,x-9,y-15,18,12)
    rect(s,'#dcecf6',x-7,y-15,14,9)
    rect(s,'#6786ab',x-7,y-10,14,5)
    rect(s,INK,x+2*f-6,y-12,12,6)
    rect(s,MINT,x+2*f-4,y-11,8,3)
    rect(s,'#fa8863',x-7,y-5,14,3)
    rect(s,'#ffce8f',x-6,y-5,7,1)
    rect(s,INK,x+f*10-6,y-2,13,6)
    rect(s,MINT,x+f*10-5,y-1,11,2)


def draw_enemy(s, e, t):
    boss=isinstance(e,Boss)
    x=int(e.x)
    y=int(e.y+math.sin(t*4+e.phase)*2)
    accent='#db93ff' if boss else '#ff745f'
    pg.draw.ellipse(s,INK,(x-14,y+11,28,7))
    halo(s,x,y,accent,27 if boss else 18)
    for sign in [-1,1]:
        for i in range(4):
            h=7-i+int(math.sin(t*7)*2)
            rect(s,INK,x+sign*(10+i*3)-2,y-6-i*2,5,h+6)
            rect(s,accent,x+sign*(10+i*3)-1,y-6-i*2,3,h)
    if boss:
        rect(s,INK,x-15,y-15,30,28)
        rect(s,'#6a5496',x-13,y-12,26,23)
        for i in (-1,0,1):
            rect(s,AMBER,x+i*9-2,y-21,4,7)
            rect(s,AMBER if e.health>=i+2 else INK,x+i*8-3,y-28,6,2)
        rect(s,AMBER,x-11,y-16,22,4)
    rect(s,INK,x-10,y-9,20,18)
    rect(s,WHITE if e.hit else accent,x-8,y-9,16,15)
    rect(s,INK,x-7,y-6,14,8)
    rect(s,AMBER,x-3,y-5,6,5)
    rect(s,WHITE,x-1,y-5,2,2)
    rect(s,accent,x-5,y+7,10,2)
