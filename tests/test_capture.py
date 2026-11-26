from dataclasses import replace

from src.gesture_assistant.gestures.capture import SampleDetector
from src.gesture_assistant.gestures.definitions import Gesture
from tests.gesture_samples import sample


def shifted(hand, dx=0.0, dy=0.0):
    points = tuple(replace(point, x=point.x + dx, y=point.y + dy) for point in hand.landmarks)
    return replace(hand, landmarks=points)


def test_pose_candidate_appears_after_stable_hold_and_survives_release():
    detector = SampleDetector("FIST")
    hand = sample(Gesture.FIST)
    states = [detector.update((hand,), i * 50, 640, 480) for i in range(14)]
    assert states[0] == "hold"
    assert states[-1] == "ready"
    row, area = detector.candidate
    assert len(row) == 42 and len(area) == 2
    assert detector.update((), 800, 640, 480) == "ready"
    detector.reset()
    assert detector.candidate is None and detector.state == "idle"


def test_changing_hand_shape_is_not_a_pose_candidate():
    detector = SampleDetector("FIST")
    for i in range(20):
        gesture = Gesture.FIST if i % 2 else Gesture.OPEN_PALM
        detector.update((sample(gesture),), i * 50, 640, 480)
    assert detector.candidate is None


def test_pair_needs_two_hands():
    detector = SampleDetector("DOUBLE_FIST")
    left, right = sample(Gesture.FIST, "Left", dx=-0.2), sample(Gesture.FIST, "Right", dx=0.2)
    assert detector.update((left,), 0, 640, 480) == "idle"
    for i in range(14):
        detector.update((left, right), 100 + i * 50, 640, 480)
    assert detector.candidate is not None and len(detector.candidate[0]) == 86


def test_swipe_candidate_waits_for_user_decision_and_rejects_jitter():
    detector = SampleDetector("SWIPE_RIGHT")
    for i in range(8):
        detector.update((shifted(sample(Gesture.OPEN_PALM), dx=0.05 * i),), i * 60, 640, 480)
    assert detector.candidate is not None
    row, area = detector.candidate
    assert area is None and row[0] >= 0.25
    assert detector.update((), 700, 640, 480) == "ready"
    wrong = SampleDetector("SWIPE_LEFT")
    for i in range(8):
        wrong.update((shifted(sample(Gesture.OPEN_PALM), dx=0.05 * i),), i * 60, 640, 480)
    assert wrong.candidate is None
