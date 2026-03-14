import socket
import mss
import cv2
import numpy as np
import pickle
import struct

host = "0.0.0.0"
port = 5000

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((host, port))
server_socket.listen(1)

print("Waiting for connection...")

conn, addr = server_socket.accept()
print("Connected:", addr)

cap = cv2.VideoCapture(0)

with mss.mss() as sct:
    monitor = sct.monitors[1]

    while True:

        # تصوير الشاشة
        img = np.array(sct.grab(monitor))
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

        # تصغير الشاشة باش تولي أسرع
        img = cv2.resize(img, (1280, 720))

        # الكاميرا
        ret, cam_frame = cap.read()
        if not ret:
            cam_frame = np.zeros((240, 320, 3), dtype=np.uint8)

        cam_frame = cv2.resize(cam_frame, (320, 240))

        # وضع الكاميرا في زاوية الشاشة
        img[0:240, 0:320] = cam_frame

        # ضغط الصورة باش السرعة تتحسن
        _, buffer = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 70])

        data = pickle.dumps(buffer)
        message = struct.pack("Q", len(data)) + data
        conn.sendall(message)