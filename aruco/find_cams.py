import cv2

for i in range(5):
    cap = cv2.VideoCapture(i, cv2.CAP_AVFOUNDATION)
    if cap.isOpened():
        ok, frame = cap.read()
        if ok:
            h, w = frame.shape[:2]
            print(f"Camera {i}: {w}x{h}")
            cv2.imshow(f"Camera {i} - press any key", frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
    cap.release()