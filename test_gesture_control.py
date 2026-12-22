import unittest
from types import SimpleNamespace

from gesture_control import (
    count_raised_fingers,
    count_raised_fingers_for_hands,
    get_led_action,
    get_led_command,
)


def make_landmarks(raised_fingers, thumb_raised=False):
    landmarks = [SimpleNamespace(x=0.5, y=0.8) for _ in range(21)]
    for tip, pip in zip((8, 12, 16, 20), (6, 10, 14, 18)):
        landmarks[pip].y = 0.5
        landmarks[tip].y = 0.3 if tip in raised_fingers else 0.7

    landmarks[3].x = 0.5
    landmarks[4].x = 0.3 if thumb_raised else 0.7
    return landmarks


class GestureControlTests(unittest.TestCase):
    def test_counts_raised_fingers_and_thumb_for_right_hand(self):
        landmarks = make_landmarks((8, 12), thumb_raised=True)
        self.assertEqual(count_raised_fingers(landmarks, "Right"), 3)

    def test_counts_raised_thumb_for_left_hand(self):
        landmarks = make_landmarks((), thumb_raised=True)
        landmarks[4].x = 0.7
        self.assertEqual(count_raised_fingers(landmarks, "Left"), 1)

    def test_sums_fingers_from_two_hands_to_detect_six(self):
        first_hand = make_landmarks((8, 12, 16))
        second_hand = make_landmarks((8, 12, 16))
        second_hand[4].x = 0.3
        self.assertEqual(
            count_raised_fingers_for_hands(
                [first_hand, second_hand], ["Right", "Left"]
            ),
            6,
        )

    def test_led_actions_match_all_configured_counts(self):
        self.assertEqual(get_led_action(0), "LED D8 OFF - LED D9 OFF")
        self.assertEqual(get_led_action(1), "LED D8 ON - LED D9 OFF")
        self.assertEqual(get_led_action(2), "LED D8 OFF - LED D9 ON")
        self.assertEqual(
            get_led_action(3), "Servo D10 a 90 degres (maintien)"
        )
        self.assertEqual(get_led_action(4), "LED D8 ON - LED D9 ON")
        self.assertEqual(get_led_action(5), "LED D8 OFF - LED D9 OFF")
        self.assertEqual(get_led_action(6), "Servo D10 retour a 0 degre")

    def test_serial_commands_match_the_configured_gestures(self):
        for finger_count in range(7):
            self.assertEqual(get_led_command(finger_count), str(finger_count))
        self.assertEqual(get_led_command(7), "0")


if __name__ == "__main__":
    unittest.main()
