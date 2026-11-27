import cv2

aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
detector = cv2.aruco.ArucoDetector(aruco_dict, cv2.aruco.DetectorParameters())

cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
if not cap.isOpened():
    raise SystemExit("Camera not opened - check camera permission")

while True:
    ok, frame = cap.read()
    if not ok:
        break

    h, w = frame.shape[:2]
    fx, fy = w // 2, h // 2                      # frame center = "drone position"
    cv2.drawMarker(frame, (fx, fy), (255, 0, 0), cv2.MARKER_CROSS, 30, 2)

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = detector.detectMarkers(gray)

    if ids is not None:
        cv2.aruco.drawDetectedMarkers(frame, corners, ids)
        c = corners[0][0]
        mx, my = int(c[:, 0].mean()), int(c[:, 1].mean())
        dx, dy = mx - fx, my - fy                # error signal for the drone
        cv2.circle(frame, (mx, my), 8, (0, 0, 255), -1)
        cv2.line(frame, (fx, fy), (mx, my), (0, 255, 255), 2)
        cv2.putText(frame, f"id={ids.flatten()[0]} dx={dx} dy={dy}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    else:
        cv2.putText(frame, "No marker", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("ArUco step 2", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()