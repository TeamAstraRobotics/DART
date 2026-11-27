import cv2

CAM_INDEX = 0          # set to your USB camera number
GRID_STEP = 50         # grid spacing in pixels
DEADBAND = 20          # within this many px of center = "centered"

aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
detector = cv2.aruco.ArucoDetector(aruco_dict, cv2.aruco.DetectorParameters())

cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
if not cap.isOpened():
    raise SystemExit("Camera not opened")


def draw_grid(img, cx, cy):
    h, w = img.shape[:2]
    grey, axis = (90, 90, 90), (255, 255, 255)
    font = cv2.FONT_HERSHEY_SIMPLEX

    # vertical lines + x labels
    for x in range(cx % GRID_STEP, w, GRID_STEP):
        cv2.line(img, (x, 0), (x, h), grey, 1)
        val = x - cx
        if val != 0 and val % (2 * GRID_STEP) == 0:
            cv2.putText(img, str(val), (x + 3, cy + 15), font, 0.4, axis, 1)

    # horizontal lines + y labels (up = positive)
    for y in range(cy % GRID_STEP, h, GRID_STEP):
        cv2.line(img, (0, y), (w, y), grey, 1)
        val = cy - y
        if val != 0 and val % (2 * GRID_STEP) == 0:
            cv2.putText(img, str(val), (cx + 5, y - 3), font, 0.4, axis, 1)

    # main axes
    cv2.line(img, (0, cy), (w, cy), axis, 2)
    cv2.line(img, (cx, 0), (cx, h), axis, 2)
    cv2.putText(img, "+X", (w - 35, cy - 8), font, 0.6, axis, 2)
    cv2.putText(img, "+Y", (cx + 8, 20), font, 0.6, axis, 2)
    cv2.putText(img, "(0,0)", (cx + 5, cy + 15), font, 0.4, axis, 1)


def move_text(x, y):
    parts = []
    if x > DEADBAND:
        parts.append(f"RIGHT {x}px")
    elif x < -DEADBAND:
        parts.append(f"LEFT {-x}px")
    if y > DEADBAND:
        parts.append(f"UP {y}px")
    elif y < -DEADBAND:
        parts.append(f"DOWN {-y}px")
    return ("MOVE: " + "  ".join(parts)) if parts else "CENTERED - HOLD"


while True:
    ok, frame = cap.read()
    if not ok:
        break

    h, w = frame.shape[:2]
    cx, cy = w // 2, h // 2

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)   # detect on clean image
    corners, ids, _ = detector.detectMarkers(gray)

    draw_grid(frame, cx, cy)                          # draw grid after

    if ids is not None:
        cv2.aruco.drawDetectedMarkers(frame, corners, ids)
        c = corners[0][0]
        mx, my = int(c[:, 0].mean()), int(c[:, 1].mean())
        x, y = mx - cx, cy - my          # marker coords, +Y up

        centered = abs(x) <= DEADBAND and abs(y) <= DEADBAND
        color = (0, 255, 0) if centered else (0, 165, 255)

        cv2.circle(frame, (mx, my), 8, (0, 0, 255), -1)
        cv2.arrowedLine(frame, (cx, cy), (mx, my), color, 3, tipLength=0.15)
        cv2.putText(frame, f"id={ids.flatten()[0]}  pos=({x}, {y})", (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, move_text(x, y), (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    else:
        cv2.putText(frame, "No marker", (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    # deadband box around center
    cv2.rectangle(frame, (cx - DEADBAND, cy - DEADBAND),
                  (cx + DEADBAND, cy + DEADBAND), (0, 255, 0), 1)

    cv2.imshow("ArUco step 3", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()