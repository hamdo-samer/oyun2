"""Oyun2 • Night Pier. Run python oyun2.py to play."""
from array import array
from functools import lru_cache
from math import sin, tau
import random
import pygame as pg
from arena import Arena, WIDTH, HEIGHT, STEP
from art import WHITE, MINT, INK, AMBER, rect, line, halo, draw_hero, draw_enemy, background

START = pg.Rect(151, 177, 178, 31)
SOUND = pg.Rect(151, 214, 85, 24)
EXIT = pg.Rect(244, 214, 85, 24)


@lru_cache(maxsize=16)
def font(size):
    return pg.font.Font(None, size)


def text(s, words, x, y, size=16, color=WHITE, center=False):
    image = font(size).render(words, True, color)
    s.blit(image, image.get_rect(center=(x,y)) if center else (x,y))


def effects():
    # Short non-musical clicks and impact noise. Audio is optional.
    if not pg.mixer.get_init():
        return {}
    rng = random.Random(1)
    sounds = {}
    for name, length, pitch in [('shoot', .065, 920), ('hit', .11, 170), ('hurt', .15, 70)]:
        data = array('h')
        for i in range(int(22050*length)):
            t = i / 22050
            noise = rng.uniform(-1,1)
            wave = sin(tau*pitch*t*(1-.42*t/length))
            sample = wave*.60+noise*.4 if name=='shoot' else noise*.85+wave*.15
            data.append(int(sample*4300*(1-t/length)**2))
        sounds[name] = pg.mixer.Sound(buffer=data)
    return sounds


class Game:
    def __init__(self):
        font.cache_clear()
        self.world = Arena()
        self.frame = pg.Surface((WIDTH, HEIGHT))
        self.landscape = background()
        self.sounds = effects()
        self.volume = bool(self.sounds)
        self.sparkles = []
        self.playing = True
        self.timer = 0

    def event(self, event, zoom):
        world = self.world
        if event.type == pg.QUIT:
            self.playing=False
        if event.type == pg.WINDOWFOCUSLOST and world.state == 'game':
            world.pause()
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_m:
                self.volume=not self.volume and bool(self.sounds)
            elif event.key in (pg.K_p,pg.K_ESCAPE):
                if world.state in ('game','paused'):
                    world.pause()
                elif world.state == 'menu':
                    self.playing=False
                else:
                    world.state='menu'
            elif event.key == pg.K_RETURN and world.state!='game':
                if world.state=='paused':
                    world.pause()
                else:
                    world.new_game()
                    self.sparkles.clear()
            elif event.key == pg.K_r and world.state in ('won','lost'):
                world.new_game()
                self.sparkles.clear()
        if event.type == pg.MOUSEBUTTONUP and event.button == 1 and world.state!='game':
            point=(event.pos[0]//zoom,event.pos[1]//zoom)
            if START.collidepoint(point):
                if world.state=='paused':
                    world.pause()
                else:
                    world.new_game()
                    self.sparkles.clear()
            elif SOUND.collidepoint(point):
                self.volume = not self.volume and bool(self.sounds)
            elif EXIT.collidepoint(point):
                self.playing=False

    def update(self, dx, dy, attack):
        if self.world.state=='paused':
            return
        self.timer+=STEP
        for code,x,y in self.world.step(dx,dy,attack):
            if self.volume:
                self.sounds[code].play()
            if code!='shoot':
                for _ in range(14):
                    self.sparkles.append([x,y,random.uniform(-65,65),random.uniform(-80,20),
                                          random.uniform(.12,.38),AMBER if code=='hit' else MINT])
        for part in self.sparkles:
            part[0]+=part[2]*STEP
            part[1]+=part[3]*STEP
            part[3]+=140*STEP
            part[4]-=STEP
        self.sparkles=[p for p in self.sparkles if p[4]>0]

    def overlay(self):
        surface=self.frame
        state=self.world.state
        shade=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA)
        shade.fill((6,12,36,105))
        surface.blit(shade,(0,0))
        rect(surface,INK,108,52,264,199)
        rect(surface,'#26284a',111,55,258,193)
        rect(surface,INK,115,59,250,185)
        for x in (117,359):
            for y in (61,238):
                rect(surface,AMBER,x,y,4,4)
        title={'menu':'NIGHT PIER','won':'PIER SECURED','lost':'SIGNAL LOST','paused':'PAUSED'}[state]
        text(surface,'O Y U N   2    /    0 1',240,80,16,MINT,True)
        size=43 if state=='menu' else 35
        text(surface,title,242,114,size,'#a84362',True)
        text(surface,title,240,111,size,WHITE,True)
        text(surface,'Defeat the two scouts and their captain.',240,143,15,AMBER,True)
        text(surface,'Aim left or right. Dodge the violet bolts.',240,157,14,'#c8c6e3',True)
        for zone, words, fill, color in [
            (START,'RESUME   /   ENTER' if state=='paused' else 'PLAY   /   ENTER',MINT,INK),
            (SOUND, 'SFX ON' if self.volume else 'SFX OFF','#2d3c5b',WHITE),
            (EXIT,'EXIT','#2d3c5b',WHITE)]:
            pg.draw.rect(surface,fill,zone,border_radius=3)
            text(surface,words,*zone.center,16,color,True)

    def draw(self):
        s=self.frame
        s.blit(self.landscape,(0,0))
        w=self.world
        for e in w.monsters:
            draw_enemy(s,e,self.timer)
        draw_hero(s,w.hero,self.timer)
        for shot in w.bolts:
            glow=MINT if shot.friendly else '#eb85ff'
            halo(s,shot.x,shot.y,glow,16)
            rect(s,glow,shot.x-4,shot.y-2,9,5)
            rect(s,WHITE,shot.x-2,shot.y-1,5,3)
        for x,y,_,_,_,color in self.sparkles:
            rect(s,color,x,y,2,2)
        rect(s,INK,0,0,WIDTH,25)
        text(s,'HP',10,8,15,MINT)
        for i in range(5):
            rect(s,MINT if w.hero.health>i*20 else '#393659',31+i*14,8,12,8)
        text(s,'NIGHT PIER',240,13,17,WHITE,True)
        text(s,'HOSTILES   '+str(len(w.monsters)),386,8,15,AMBER)
        rect(s,INK,0,285,WIDTH,15)
        text(s,'WASD / ARROWS    MOVE       SPACE    FIRE       P    PAUSE       M    SOUND',240,293,13,WHITE,True)
        if w.state!='game':
            self.overlay()
        return s


def play():
    pg.mixer.pre_init(22050,-16,1,512,allowedchanges=0)
    pg.init()
    try:
        zoom=2
        window=pg.display.set_mode((WIDTH*zoom, HEIGHT*zoom))
        pg.display.set_caption('Oyun2 | Night Pier')
        game=Game()
        clock=pg.time.Clock()
        accumulator=0.
        while game.playing:
            accumulator+=min(.09,clock.tick(90)/1000)
            for event in pg.event.get():
                game.event(event,zoom)
            keys=pg.key.get_pressed()
            dx=(keys[pg.K_RIGHT] or keys[pg.K_d])-(keys[pg.K_LEFT] or keys[pg.K_a])
            dy=(keys[pg.K_DOWN] or keys[pg.K_s])-(keys[pg.K_UP] or keys[pg.K_w])
            while accumulator>=STEP:
                game.update(dx,dy,keys[pg.K_SPACE])
                accumulator-=STEP
            pg.transform.scale(game.draw(),window.get_size(),window)
            pg.display.flip()
    finally:
        pg.quit()


if __name__=='__main__':
    play()
