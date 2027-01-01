import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from arena import Arena, Monster, Boss, Bolt, STEP
from oyun2 import Game, pg, play


class Tests(unittest.TestCase):
    def setUp(self):
        self.world=Arena()
        self.world.new_game()

    def test_bounds_and_speed(self):
        w=self.world
        for _ in range(500):
            w.hero.walk(-1,-1,STEP)
        self.assertEqual((w.hero.x,w.hero.y),(16,138))
        w.hero.walk(1,1,STEP)
        self.assertAlmostEqual((w.hero.x-16)**2+(w.hero.y-138)**2,(108*STEP)**2)

    def test_one_hit_only(self):
        w=self.world
        w.monsters=[Monster(250,211),Monster(250,211)]
        w.step(attack=True)
        self.assertEqual(len(w.monsters),1)
        self.assertFalse(w.bolts)

    def test_victory_freezes_and_resets(self):
        w=self.world
        w.monsters=[Boss(330,211)]
        for _ in range(180):
            w.step(attack=True)
        self.assertEqual(w.state,'won')
        w.new_game()
        self.assertEqual(len(w.monsters),3)
        self.assertEqual(w.hero.health,100)

    def test_loss_and_invulnerability(self):
        w=self.world
        w.monsters=[Monster(240,211)]
        for _ in range(80):
            w.step()
        self.assertEqual(w.hero.health,80)
        for _ in range(500):
            w.step()
        self.assertEqual(w.state,'lost')

    def test_pause(self):
        w=self.world
        w.pause()
        w.step(1,1,True)
        self.assertEqual(w.clock,0)
        self.assertEqual(w.bolts,[])

    def test_render_and_controls(self):
        pg.init()
        try:
            game=Game()
            self.assertEqual(game.draw().get_size(),(480,300))
            game.event(pg.event.Event(pg.MOUSEBUTTONUP,button=1,pos=(480,390)),2)
            self.assertEqual(game.world.state,'game')
            game.update(-1,0,True)
            self.assertLess(game.world.bolts[0].vx,0)
            game.event(pg.event.Event(pg.KEYDOWN,key=pg.K_p),2)
            self.assertEqual(game.world.state,'paused')
            for phase in ['menu','won','lost','game','paused']:
                game.world.state=phase
                game.draw()
        finally:
            pg.quit()

    def test_game_loop_exit(self):
        pg.init()
        pg.event.post(pg.event.Event(pg.QUIT))
        play()
        self.assertFalse(pg.get_init())


if __name__=='__main__':
    unittest.main()
