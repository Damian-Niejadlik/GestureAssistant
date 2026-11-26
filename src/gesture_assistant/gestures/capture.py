import math
from collections import deque

from src.gesture_assistant.gestures.definitions import GestureConfig, Motion, Quality
from src.gesture_assistant.gestures.personal import (
    MOVES,
    PAIR,
    features,
    motion_sample,
    pair_features,
    palm_center,
)
from src.gesture_assistant.gestures.quality import inspect_hand

STABLE_MS = 500
STABLE_FRAMES = 6
STABLE_SPREAD = 0.05
MAX_GAP_MS = 250
TRAIL_MS = 3000
NEW_MOVE_GAP_MS = 400
MOVE_VALUES = {move.value for move in MOVES}
PAIR_VALUES = {gesture.value for gesture in PAIR}


class SampleDetector:
    '''Wykrywa wykonany gest lub ruch i trzyma kandydata na próbkę do decyzji użytkownika.'''

    def __init__(self, signal):
        self.signal = signal
        self.is_motion = signal in MOVE_VALUES
        self.hands_needed = 2 if signal in PAIR_VALUES else 1
        self.config = GestureConfig()
        self.candidate = None
        self.state = "idle"
        self._frames = deque()
        self._stable = False
        self._candidate_end = None

    def reset(self):
        self.candidate = None
        self.state = "idle"
        self._frames.clear()
        self._stable = False
        self._candidate_end = None

    def update(self, hands, timestamp_ms, width, height):
        usable = len(hands) == self.hands_needed and all(
            inspect_hand(hand, width, height, self.config)[0] == Quality.VALID for hand in hands
        )
        if not usable:
            self._frames.clear()
            self._stable = False
        elif self.is_motion:
            self._update_motion(hands[0], timestamp_ms)
        else:
            self._update_pose(hands, timestamp_ms, width, height)
        if self.candidate is not None:
            self.state = "ready"
        else:
            self.state = "hold" if usable else "idle"
        return self.state

    def _push(self, timestamp_ms, value):
        if self._frames and timestamp_ms - self._frames[-1][0] > MAX_GAP_MS:
            self._frames.clear()
            self._stable = False
        if self._frames and timestamp_ms <= self._frames[-1][0]:
            return False
        self._frames.append((timestamp_ms, value))
        limit = TRAIL_MS if self.is_motion else 2 * STABLE_MS
        while self._frames and timestamp_ms - self._frames[0][0] > limit:
            self._frames.popleft()
        return True

    def _update_pose(self, hands, timestamp_ms, width, height):
        vector = (features(hands[0], width, height) if self.hands_needed == 1
                  else pair_features(hands, width, height))
        if vector is None:
            self._frames.clear()
            self._stable = False
            return
        if not self._push(timestamp_ms, vector):
            return
        recent = [value for stamp, value in self._frames if stamp >= timestamp_ms - STABLE_MS]
        covers = self._frames[0][0] <= timestamp_ms - STABLE_MS + 80
        stable = False
        if len(recent) >= STABLE_FRAMES and covers:
            size = len(recent[0])
            mean = [sum(row[i] for row in recent) / len(recent) for i in range(size)]
            spread = max(math.dist(row, mean) / math.sqrt(size) for row in recent)
            stable = spread <= STABLE_SPREAD
        if stable and not self._stable:
            wrists = [hand.landmarks[0] for hand in hands]
            area = tuple(
                min(2, max(0, int(3 * sum(getattr(w, axis) for w in wrists) / len(wrists))))
                for axis in ("x", "y")
            )
            self.candidate = (list(vector), area)
        self._stable = stable

    def _update_motion(self, hand, timestamp_ms):
        if not self._push(timestamp_ms, palm_center(hand)):
            return
        trail = list(self._frames)
        for start in range(max(0, len(trail) - 3)):
            row = motion_sample(Motion(self.signal), trail[start:])
            if row is not None:
                break
        else:
            return
        fresh = self._candidate_end is None or timestamp_ms - self._candidate_end > NEW_MOVE_GAP_MS
        if self.candidate is None or fresh or row[0] >= self.candidate[0][0]:
            self.candidate = (row, None)
        self._candidate_end = timestamp_ms
