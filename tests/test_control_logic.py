from eyetrax.app.control_logic import DwellDetector, clamp


def test_dwell_fires_once_until_gaze_moves():
    detector = DwellDetector(seconds=1.0, radius=10)
    assert detector.update((100, 100), 0.0) is False
    assert detector.update((103, 101), 0.5) is False
    assert detector.update((104, 101), 1.1) is True
    assert detector.update((104, 101), 1.5) is False
    assert detector.update((150, 150), 1.6) is False


def test_dwell_restarts_when_gaze_leaves_target():
    detector = DwellDetector(seconds=1.0, radius=10)
    detector.update((100, 100), 0.0)
    assert detector.update((150, 150), 0.4) is False
    assert detector.update((151, 150), 1.0) is False
    assert detector.update((151, 150), 1.5) is True


def test_clamp_to_screen():
    assert clamp((-10, 2000), 1920, 1080) == (0, 1079)
