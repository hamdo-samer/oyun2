# Oyun2 · Night Pier

A small Python arcade game set on a harbor deck at sunset. Keep the pier clear of two scouts and a three-hit captain. Move on both axes, line up a shot and dodge the captain’s return fire.

![Night Pier gameplay](docs/gameplay.png)

## Play

Use Python 3.12 and a fresh virtual environment.

    python -m pip install -r requirements.txt
    python oyun2.py

| Control | Action |
| --- | --- |
| Enter or Play | Start or resume |
| Arrows or WASD | Move |
| Space | Fire in the last horizontal direction |
| P or Escape | Pause during play |
| M | Toggle sound effects |
| R | Restart after victory or defeat |

## How it works

The arena runs at a fixed simulation step. Each projectile hits one target and disappears. A short grace period caps contact damage. The artwork is drawn from code, and brief sound effects are synthesized locally. No external sprites, music or downloads are needed during play.

Run the headless game and rendering tests with python -m unittest -v.

## Türkçe

İki gözcüyü ve liman kaptanını yen. Yön tuşlarıyla hareket et, sağa veya sola dön ve boşluk tuşuyla ateş et. Oyun bittiğinde R ile yeniden başla.
