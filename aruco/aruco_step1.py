"""
ArUco Marker Generation and Detection Simulation

This script demonstrates the basic ArUco marker detection process:
1. Generates a 4x4_50 ArUco marker with ID 0
2. Adds a white border around the marker
3. Simulates a tilted camera view using perspective transformation
4. Detects the marker in the tilted image and shows the detected position
5. This is a simulation to test the detection process

The script outputs the detected marker position and displays the result in a window.
"""
import cv2
import numpy as np

DICT = cv2.aruco.DICT_4X4_50
MARKER_ID = 0
MARKER_PX = 400
BORDER_PX = 100

aruco_dict = cv2.aruco.getPredefinedDictionary(DICT)

# 1. Generate marker + white border
marker = cv2.aruco.generateImageMarker(aruco_dict, MARKER_ID, MARKER_PX)
marker = cv2.copyMakeBorder(marker, BORDER_PX, BORDER_PX, BORDER_PX, BORDER_PX,
                            cv2.BORDER_CONSTANT, value=255)
cv2.imwrite("marker_0.png", marker)

# 2. Simulate a tilted camera view
h, w = marker.shape
src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
dst = np.float32([[60, 40], [w - 20, 80], [w - 70, h - 30], [30, h - 60]])
tilted = cv2.warpPerspective(marker, cv2.getPerspectiveTransform(src, dst), (w, h),
                             borderValue=255)

# 3. Detect
detector = cv2.aruco.ArucoDetector(aruco_dict, cv2.aruco.DetectorParameters())
corners, ids, _ = detector.detectMarkers(tilted)

out = cv2.cvtColor(tilted, cv2.COLOR_GRAY2BGR)
if ids is None:
    print("FAIL: no marker detected")
else:
    cv2.aruco.drawDetectedMarkers(out, corners, ids)
    for c, i in zip(corners, ids.flatten()):
        cx, cy = c[0].mean(axis=0)
        print(f"PASS: marker id={i}, center=({cx:.1f}, {cy:.1f})")
        cv2.circle(out, (int(cx), int(cy)), 8, (0, 0, 255), -1)

cv2.imshow("ArUco step 1", out)
cv2.waitKey(0)
cv2.destroyAllWindows()