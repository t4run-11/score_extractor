import cv2
import os


class VideoReader:

    def __init__(self, video_path):
        self.video_path = video_path

        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found at path: '{video_path}'")

        self.cap = cv2.VideoCapture(video_path)

        if not self.cap.isOpened():
            raise ValueError(f"Could not open video file: '{video_path}'")

        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    def get_frames(self):
        frame_count = 0

        while True:
            ret, frame = self.cap.read()

            if not ret:
                break

            timestamp = frame_count / self.fps

            yield frame, timestamp

            frame_count += 1

        self.cap.release()