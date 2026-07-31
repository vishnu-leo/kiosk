import cv2
import mediapipe as mp
import time

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils


import math

def count_fingers(hand_landmarks):
    tip_ids = [4, 8, 12, 16, 20]
    fingers = []

    # Thumb
    if hand_landmarks.landmark[4].x > hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    for i in range(1, 5):
        if hand_landmarks.landmark[tip_ids[i]].y < hand_landmarks.landmark[tip_ids[i] - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return sum(fingers)


def detect_gesture_action():
    """
    FINAL GESTURE MAP:
    1 Finger  -> SELECT
    2 Fingers -> ADD
    3 Fingers -> REMOVE
    4+ Fingers -> CHECKOUT
    """

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return {"action": "none"}

    start_time = time.time()
    gesture_buffer = []
    last_action_time = 0
    cooldown = 2  # seconds
    frame_count = 0

    try:
        while True:
            if time.time() - start_time > 3:
                return {"action": "timeout"}

            success, image = cap.read()
            if not success:
                continue

            frame_count += 1
            if frame_count % 2 != 0:
                continue

            image = cv2.flip(image, 1)
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_image)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_draw.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    finger_count = count_fingers(hand_landmarks)

                # 🔥 DEBUG (IMPORTANT)
                print("Detected Fingers:", finger_count)

                cv2.putText(image, f"Fingers: {finger_count}", (10, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                gesture_buffer.append(finger_count)
                if len(gesture_buffer) > 5:
                    gesture_buffer.pop(0)

                if len(gesture_buffer) == 5:
                    most_common = max(set(gesture_buffer), key=gesture_buffer.count)
                    confidence = gesture_buffer.count(most_common) / len(gesture_buffer)
                    
                    cv2.putText(image, f"Stable: {most_common} ({int(confidence*100)}%)",
                                (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                    if confidence >= 0.6 and (time.time() - last_action_time > cooldown):
                        last_action_time = time.time()

                        if most_common == 1:
                            return {"action": "select"}
                        elif most_common == 2:
                            return {"action": "add"}
                        elif most_common == 3:
                            return {"action": "remove"}
                        elif most_common >= 4:
                            return {"action": "checkout"}

            cv2.imshow("Gesture", image)
            cv2.waitKey(1)

    finally:
        cap.release()
        cv2.destroyAllWindows()