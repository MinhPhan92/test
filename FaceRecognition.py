import cv2
import time
import numpy as np
from deepface import DeepFace
import concurrent.futures
import logging
from datetime import datetime

# Thiết lập logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load bộ phát hiện khuôn mặt
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
if face_cascade.empty():
    raise Exception("Không thể tải bộ phân loại Haar Cascade.")

# Mở webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise Exception("Không thể mở webcam.")

logger.info("Đang khởi động camera, vui lòng đợi...")

# Thiết lập ghi video (tùy chọn)
save_video = False
if save_video:
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = cv2.VideoWriter(f'emotion_output_{timestamp}.avi', fourcc, 20.0, (640, 480))

# Biến FPS và thời gian
prev_time = time.perf_counter()
fps_list = []
processing_times = []

# Lưu trữ cảm xúc và vị trí khuôn mặt
face_emotions = {}
last_analyzed_faces = {}
emotion_ttl = 3  # Thời gian sống của cảm xúc (giây)

# Tạo ThreadPoolExecutor
executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)


def analyze_emotion(face_roi, face_id, timestamp):
    """Hàm nhận diện cảm xúc trên luồng riêng"""
    try:
        result = DeepFace.analyze(
            face_roi,
            actions=['emotion'],
            enforce_detection=False,
            detector_backend='opencv',
            silent=True
        )
        if isinstance(result, list) and len(result) > 0:
            emotion = result[0].get('dominant_emotion', 'Không xác định').capitalize()
            face_emotions[face_id] = {'emotion': emotion, 'timestamp': timestamp}
        else:
            face_emotions[face_id] = {'emotion': 'Không xác định', 'timestamp': timestamp}
    except Exception as e:
        logger.error(f"Lỗi nhận diện cảm xúc cho {face_id}: {str(e)}")
        face_emotions[face_id] = {'emotion': 'Lỗi nhận diện', 'timestamp': timestamp}


try:
    while True:
        start_time = time.perf_counter()

        ret, frame = cap.read()
        if not ret:
            logger.error("Không thể đọc khung hình từ webcam.")
            break

        # Tính FPS
        curr_time = time.perf_counter()
        elapsed_time = curr_time - prev_time
        prev_time = curr_time
        fps = 1 / elapsed_time if elapsed_time > 0 else 0
        fps_list.append(fps)
        if len(fps_list) > 30:
            fps_list.pop(0)
        avg_fps = np.mean(fps_list)

        # Chuyển ảnh sang grayscale
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Phát hiện khuôn mặt
        faces = face_cascade.detectMultiScale(
            gray_frame,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(50, 50)
        )

        detected_faces = {}
        current_time = time.time()

        for i, (x, y, w, h) in enumerate(faces):
            face_id = f"face_{i}"
            detected_faces[face_id] = (x, y, w, h)

            face_roi = frame[y:y + h, x:x + w]

            # Chỉ phân tích nếu khuôn mặt mới hoặc thay đổi đáng kể
            if (face_id not in last_analyzed_faces or
                    abs(last_analyzed_faces[face_id][0] - x) > 10 or
                    abs(last_analyzed_faces[face_id][1] - y) > 10):
                executor.submit(analyze_emotion, face_roi, face_id, current_time)
                last_analyzed_faces[face_id] = (x, y, w, h)

            # Hiển thị cảm xúc
            emotion_data = face_emotions.get(face_id, {'emotion': 'Đang phân tích...', 'timestamp': current_time})
            if current_time - emotion_data['timestamp'] > emotion_ttl:
                emotion_data['emotion'] = 'Đang phân tích...'

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(
                frame,
                emotion_data['emotion'],
                (x, max(y - 10, 30)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        # Xóa cảm xúc của khuôn mặt không còn xuất hiện
        face_emotions = {
            face_id: data for face_id, data in face_emotions.items()
            if face_id in detected_faces and current_time - data['timestamp'] <= emotion_ttl
        }

        # Ghi video (nếu bật)
        if save_video:
            out.write(frame)

        # Tính thời gian xử lý
        processing_time = (time.perf_counter() - start_time) * 1000  # ms
        processing_times.append(processing_time)
        if len(processing_times) > 30:
            processing_times.pop(0)
        avg_processing_time = np.mean(processing_times)

        # Hiển thị thông tin
        cv2.putText(frame, f"FPS: {int(avg_fps)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
        cv2.putText(frame, f"Processing: {int(avg_processing_time)}ms", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (255, 0, 0), 2)

        # Hiển thị kết quả
        cv2.imshow('Real-time Emotion Detection', frame)

        # Dừng lại khi nhấn 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    logger.info("Đã dừng chương trình bởi người dùng.")
except Exception as e:
    logger.error(f"Lỗi không mong muốn: {str(e)}")

finally:
    # Giải phóng tài nguyên
    cap.release()
    if save_video:
        out.release()
    cv2.destroyAllWindows()
    executor.shutdown(wait=True)
    logger.info("Đã giải phóng tài nguyên.")