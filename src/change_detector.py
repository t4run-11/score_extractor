import cv2


class ChangeDetector:

    def __init__(self):
        self.previous_data = None
        self.previous_roi = None

    def has_image_changed(self, current_roi, threshold=3.0):
        if current_roi is None or current_roi.size == 0:
            return False

        if self.previous_roi is None:
            self.previous_roi = current_roi.copy()
            return True

        if current_roi.shape != self.previous_roi.shape:
            self.previous_roi = current_roi.copy()
            return True

        diff = cv2.absdiff(current_roi, self.previous_roi).mean()

        if diff > threshold:
            self.previous_roi = current_roi.copy()
            return True

        return False

    def has_changed(self, current_data):
        # Ignore empty frame dropouts where neither player nor score was detected
        if not current_data or (current_data.get("player") is None and current_data.get("score") is None):
            return False

        if self.previous_data is None:
            self.previous_data = current_data
            return True

        if current_data != self.previous_data:
            self.previous_data = current_data
            return True

        return False

