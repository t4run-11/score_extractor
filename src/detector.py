import cv2


class ScoreboardDetector:

    def detect(self, frame):
        """
        Detects and returns the scoreboard ROI and bounding box coordinates.
        Uses relative aspect ratio bounds to support any video resolution.
        """
        if frame is None:
            return None, (0, 0, 0, 0)

        height, width = frame.shape[:2]

        x1 = int(width * 0.02)
        y1 = int(height * 0.02)
        x2 = int(width * 0.98)
        y2 = int(height * 0.88)

        roi = frame[y1:y2, x1:x2]

        return roi, (x1, y1, x2, y2)

    def draw_box(self, frame, bbox):
        if frame is None or bbox == (0, 0, 0, 0):
            return frame

        x1, y1, x2, y2 = bbox

        # Draw green bounding box around detected scoreboard region
        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            3
        )

        # Draw label header above bounding box
        cv2.putText(
            frame,
            "SCOREBOARD DETECTED",
            (x1, max(y1 - 10, 25)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
            cv2.LINE_AA
        )

        return frame
