"""Replay two wins, quit a bout and lose a rematch using in-memory cartridges."""
from io import BytesIO
import json
from pathlib import Path
import sys

from pyboy import PyBoy

HERE = Path(__file__).resolve().parent
ROM = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent.parent / 'ring-riot.gbc'
TAPE = json.loads((HERE / 'first_two.json').read_text())


def boot(memory=bytes(32768)):
    game = PyBoy(BytesIO(ROM.read_bytes()), ram_file=BytesIO(memory), window='null',
                 cgb=True, log_level='ERROR')
    game.set_emulation_speed(0)
    return game


def power_off(game):
    battery = BytesIO()
    game.stop(save=True, ram_file=battery)
    return battery.getvalue()


def press(game, *keys, duration=8):
    for key in keys:
        game.button_press(key)
    game.tick(duration, True, False)
    for key in keys:
        game.button_release(key)


def play(game, *keys):
    for key in keys:
        press(game, key)
        game.tick(52, True, False)


def replay(wins):
    game = boot()
    end = TAPE['win_frames'][wins - 1]
    for frame, duration, *keys in TAPE['presses']:
        if frame >= end:
            break
        if frame > game.frame_count:
            game.tick(frame - game.frame_count, True, False)
        press(game, *keys, duration=duration)
    game.tick(end - game.frame_count, True, False)
    return power_off(game)


def story(memory=bytes(32768)):
    game = boot(memory)
    game.tick(180, True, False)
    play(game, 'start')
    return game


def screen(game):
    return bytes(game.screen.raw_buffer)


if __name__ == '__main__':
    game = story()
    prologue = screen(game)
    play(game, 'a', 'a', 'a')
    game.tick(750, True, False)
    play(game, 'start', 'select')
    assert power_off(game) == bytes(32768), 'Saved before the first win'

    first, second = replay(1), replay(2)
    assert first[0x6100:0x6108] == b'\xa7RIOT\x02\x01\x01'
    assert second[0x6000:0x6008] == b'\xa7RIOT\x02\x02\x02'
    assert second[0x6100:] == first[0x6100:]
    game = story(second)
    jet = screen(game)
    assert jet != prologue
    play(game, 'a', 'a', 'a')
    game.tick(850, True, False)
    play(game, 'start', 'select')
    assert power_off(game) == second, 'Quit changed the checkpoint'

    game = story(second)
    assert screen(game) == jet
    play(game, 'a', 'a', 'a')
    game.tick(3700, True, False)  # Let Jet knock Ace out and wait for the verdict.
    lost = power_off(game)
    assert lost[0x6000] == lost[0x6100] == 0
    game = story(lost)
    assert screen(game) == prologue, 'Lost run returned after a cold boot'
    assert power_off(game) == lost
    print('PASS Two wins, battery-only boots, mid-bout quit, KO and fresh Story')
