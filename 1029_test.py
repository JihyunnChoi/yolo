import cv2
from ultralytics import YOLO
import serial
import time

model = YOLO("yolo26n.pt")
cap = cv2.VideoCapture(0)

ser = serial.Serial(
    port="/dev/cu.usbserial-1110",
    baudrate=9600,
    timeout=1
)

time.sleep(2)

last_state = None

while True:
    ret, frame = cap.read()

    n = 0

    if not ret:
        print("카메라를 찾을 수 없습니다.")
        break

    frame = cv2.flip(frame, 1)
    results = model(frame)

    for box in results[0].boxes:
        conf = float(box.conf[0])
        cls_id = int(box.cls[0])
        name = results[0].names[cls_id]

        if conf ==0 :
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 0, 255),
                3
            )

            label = f"{name} {conf:.2f}"

            cv2.putText(
                frame,
                label,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )
            n+=1
            break

    # LIVE 표시
    cv2.circle(frame, (30, 35), 8, (0, 0, 255), -1)

    cv2.putText(
        frame,
        "LIVE",
        (50, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 0, 255),
        2,
        cv2.LINE_AA
    )

    # 사람 수 표시
    height, width = frame.shape[:2]

    cv2.putText(
        frame,
        f"{n} Person(s)",
        (10, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 0, 0),
        2,
        cv2.LINE_AA
    )

    # BSSM 표시
    text = "[BSSM]"
    font = cv2.FONT_HERSHEY_SCRIPT_SIMPLEX
    font_scale = 1.0
    thickness = 2

    text_size = cv2.getTextSize(
        text, font, font_scale, thickness
    )[0]

    text_x = width - text_size[0] - 20
    text_y = height - 20

    cv2.putText(
        frame,
        text,
        (text_x, text_y),
        font,
        font_scale,
        (255, 0, 0),
        thickness,
        cv2.LINE_AA
    )

    # 사람 감지 시 LED 제어
    if n > 0:
        state = b"b"
    else:
        state = b"a"

    # 상태가 바뀔 때만 아두이노로 전송
    if state != last_state:
        ser.write(state)
        last_state = state

    cv2.imshow("webcam", frame)

    if cv2.waitKey(33) == ord("q"):
        break

cap.release()
ser.close()
cv2.destroyAllWindows()