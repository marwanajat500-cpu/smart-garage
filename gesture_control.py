def count_raised_fingers(landmarks, handedness):
    """Return the number of raised fingers for one MediaPipe hand."""
    finger_tips = (8, 12, 16, 20)
    finger_pips = (6, 10, 14, 18)
    raised_fingers = sum(
        landmarks[tip].y < landmarks[pip].y
        for tip, pip in zip(finger_tips, finger_pips)
    )

    thumb_tip = landmarks[4]
    thumb_ip = landmarks[3]
    if handedness == "Right":
        thumb_is_raised = thumb_tip.x < thumb_ip.x
    elif handedness == "Left":
        thumb_is_raised = thumb_tip.x > thumb_ip.x
    else:
        thumb_is_raised = False

    return raised_fingers + int(thumb_is_raised)


def count_raised_fingers_for_hands(hands_landmarks, handednesses):
    """Return the total raised-finger count across all detected hands."""
    return sum(
        count_raised_fingers(
            landmarks,
            handednesses[index] if index < len(handednesses) else "Unknown",
        )
        for index, landmarks in enumerate(hands_landmarks)
    )


def get_led_action(finger_count):
    """Describe the configured LED action for a finger count."""
    if finger_count == 0:
        return "LED D8 OFF - LED D9 OFF"
    if finger_count == 1:
        return "LED D8 ON - LED D9 OFF"
    if finger_count == 2:
        return "LED D8 OFF - LED D9 ON"
    if finger_count == 3:
        return "Servo D10 a 90 degres (maintien)"
    if finger_count == 4:
        return "LED D8 ON - LED D9 ON"
    if finger_count == 5:
        return "LED D8 OFF - LED D9 OFF"
    if finger_count == 6:
        return "Servo D10 retour a 0 degre"
    return "LED D8 OFF - LED D9 OFF"


def get_led_command(finger_count):
    """Return the serial command associated with a finger count."""
    commands = {
        0: "0",
        1: "1",
        2: "2",
        3: "3",
        4: "4",
        5: "5",
        6: "6",
    }
    return commands.get(finger_count, "0")
