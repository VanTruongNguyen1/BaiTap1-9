import cv2

print("OpenCV Version:", cv2.__version__)

# Mở webcam
cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

print("Camera opened:", cap.isOpened())

if not cap.isOpened():
    print("❌ Không mở được camera")
    exit()

while True:
    ret, frame = cap.read()

    if not ret:
        print("❌ Không đọc được frame")
        break

    cv2.imshow("Camera Test", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()