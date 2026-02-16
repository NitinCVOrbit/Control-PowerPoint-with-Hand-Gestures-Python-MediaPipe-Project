# ============================================================
# HAND GESTURE CONTROLLED POWERPOINT USING MEDIAPIPE
# ============================================================
# STEP 1  : Import required libraries
# STEP 2  : Initialize MediaPipe hand detection model
# STEP 3  : Open webcam for live video capture
# STEP 4  : Define cooldown time to avoid multiple triggers
# STEP 5  : Read webcam frames continuously
# STEP 6  : Convert frame to RGB for MediaPipe processing
# STEP 7  : Detect hand landmarks using MediaPipe
# STEP 8  : Count number of raised fingers
# STEP 9 : Perform PowerPoint actions based on finger count
# STEP 10 : Display gesture status and finger count on screen
# STEP 11 : Show output window  
# STEP 12 : Exit on ESC key and release resources
# ============================================================


# ---------------- STEP 1: Import Libraries ----------------
import cv2                    
import mediapipe as mp        
import pyautogui             
import time                   


# ---------------- STEP 2: MediaPipe Setup ----------------
mp_hands = mp.solutions.hands                 # Hand solution
hands = mp_hands.Hands(
    max_num_hands=1,                          # Detect only one hand
    min_detection_confidence=0.7              # Detection confidence
)
mp_draw = mp.solutions.drawing_utils          # Draw landmarks


# # ---------------- STEP 3: Open Webcam ----------------
cap = cv2.VideoCapture(0)                     # Start webcam


# # ---------------- STEP 4: Cooldown Setup ----------------
prev_action_time = 0                          # Store last action time
cooldown = 1.0                                # 1 second delay between actions
status_text = "Waiting for gesture..."        # UI text


# ---------------- STEP 5: Finger Counting Function ----------------
def count_fingers(hand_landmarks):

    tips = [8, 12, 16, 20]     # Tip landmark IDs of index, middle, ring, and pinky
    fingers = 0               # Variable to count raised fingers

    # Loop through all finger tips except thumb
    for tip in tips:
        # If fingertip is above its lower joint, the finger is raised
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers += 1      # Increase finger count

    # Thumb detection using horizontal (X-axis) position
    # If thumb tip is to the left of thumb joint, thumb is raised
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers += 1          # Increase count for thumb

    return fingers 

# ---------------- STEP 6: Main Loop ----------------
while True:

    # Read frame from webcam
    ret, frame = cap.read()
    if not ret:
        break

    # Flip frame for mirror view
    frame = cv2.flip(frame, 1)

    # Convert BGR to RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process frame using MediaPipe
    result = hands.process(rgb)

    current_time = time.time()

    # ---------------- STEP 7: If Hand Detected ----------------
    if result.multi_hand_landmarks:

        hand = result.multi_hand_landmarks[0]

        # Draw hand landmarks
        mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

        # Count fingers
        finger_count = count_fingers(hand)

        # ---------------- STEP 8: Gesture Actions ----------------
        # prev_action_time = 0 , cooldown = 1.0 second
        #
        # prev_action_time | current_time | current_time - prev_action_time | Result
        # --------------------------------------------------------------------------
        # 0.0              | 0.8          | 0.8  - 0.0 = 0.8 sec            | Blocked (0.8 < 1.0)
        # 0.0              | 1.2          | 1.2  - 0.0 = 1.2 sec            | Allowed (1.2 > 1.0)
        # 1.2              | 2.3          | 2.3  - 1.2 = 1.1 sec            | Allowed (1.1 > 1.0)
        if current_time - prev_action_time > cooldown:

            if finger_count == 1:
                pyautogui.press("right")
                status_text = "Next Slide"

            elif finger_count == 2:
                pyautogui.press("left")
                status_text = "Previous Slide"

            elif finger_count == 3:
                pyautogui.press("f5")
                status_text = "Start Slideshow"

            elif finger_count == 4:
                pyautogui.press("esc")
                status_text = "Exit Slideshow"

            elif finger_count == 5:
                pyautogui.hotkey("alt", "f4")
                status_text = "Close PowerPoint"

            else:
                status_text = "Waiting for gesture..."

            prev_action_time = current_time

    else:
        status_text = "Waiting for hand..."


    # ---------------- STEP 9: Display Text on Screen ----------------
    cv2.putText(frame, status_text,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2)

    if result.multi_hand_landmarks:
        cv2.putText(frame, f"Fingers: {finger_count}",
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2)


    # ---------------- STEP 10: Show Output Window ----------------
    cv2.imshow("Hand Controlled PowerPoint", frame)


    # ---------------- STEP 11: Exit on ESC ----------------
    if cv2.waitKey(1) & 0xFF == 27:
        break


# ---------------- STEP 12: Release Resources ----------------
cap.release()
cv2.destroyAllWindows()
