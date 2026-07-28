import cv2

for i in range(5):
    print(f"Testing index {i}...")
    cap = cv2.VideoCapture(i)  # Không chỉ định backend
    if cap.isOpened():
        ret, frame = cap.read()
        if ret and frame is not None:
            print(f"✓ Index {i}: success, frame shape = {frame.shape}")
            cv2.imshow(f"Camera {i}", frame)
            cv2.waitKey(1000)
            cv2.destroyWindow(f"Camera {i}")
        else:
            print(f"✗ Index {i}: opened but cannot read frame")
    else:
        print(f"✗ Index {i}: cannot open")
    cap.release()