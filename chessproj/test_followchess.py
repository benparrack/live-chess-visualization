"""Checks for followchess.py against Lichess's delayed game stream, on the simulator.
Run from chessproj/: python3 -B -m unittest -v test_followchess.py"""

import json
import os
import sys
import time
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("SENSE_SIM_FD", str(os.open(os.devnull, os.O_WRONLY)))
sys.path.insert(0, os.path.join(HERE, "sim"))

import followchess  # noqa: E402  (needs the simulator set up first)
import panel  # noqa: E402

INFO = {"id": "c44J5qdf", "variant": {"key": "standard"}, "speed": "classical",
        "players": {"white": {"user": {"id": "bboy6720"}}, "black": {"user": {"id": "datavis"}}}}
E4 = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"
E5 = "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2"


class DelayedStream:
    """Replays (seconds to wait, message) pairs like a urllib response."""

    def __init__(self, timed):
        self.timed = timed

    def __iter__(self):
        for pause, message in self.timed:
            time.sleep(pause)
            yield (json.dumps(message) + "\n").encode()

    def close(self):
        pass


def shown():
    return [tuple(p) for p in panel.sense.get_pixels()]


@patch.object(panel.sound, "play", lambda name: None)
@patch.object(panel, "END_HOLD_SECONDS", 0)
class FollowTest(unittest.TestCase):
    def setUp(self):
        panel.should_quit = panel.restart_stream = False

    def tearDown(self):
        panel.clear()

    def test_info_line_alone_shows_the_start_position(self):
        # The first 3 moves are held back, so this is all the stream has at first.
        panel.show_status("connecting")
        followchess.handle_line(INFO, state := {"board": None}, live=False)
        self.assertIsNone(panel.last_status)
        start = panel.expand_fen(followchess.START_FEN)
        self.assertEqual(state["board"], start)
        self.assertEqual(shown(), panel.scaled_board(start))

    def test_other_variants_wait_for_a_real_position(self):
        state = {"board": None}
        followchess.handle_line(dict(INFO, variant={"key": "chess960"}), state, live=False)
        self.assertIsNone(state["board"])

    def test_follows_the_delayed_stream_to_the_end(self):
        stream = DelayedStream([
            (0, INFO),
            (0.6, {"fen": followchess.START_FEN}),        # released once move 4 is played
            (0, {"fen": E4, "lm": "e2e4"}),
            (0.6, {"fen": E5, "lm": "e7e5"}),
            (0.6, dict(INFO, fen=E5, status={"id": 31, "name": "resign"}, winner="black")),
        ])
        with patch.object(panel.urllib.request, "urlopen", lambda request, timeout: stream):
            self.assertTrue(followchess.follow_game("c44J5qdf", watch_users=False))
        self.assertEqual(shown(), panel.defeated(panel.expand_fen(E5), True))


if __name__ == "__main__":
    unittest.main()
