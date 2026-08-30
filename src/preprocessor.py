import cv2


class ImagePreprocessor:

    def preprocess(self, roi):
        if roi is None or roi.size == 0:
            return None

        # Convert to grayscale
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

        # Reduce noise
        blur = cv2.GaussianBlur(gray, (3, 3), 0)

        # Increase OCR readability
        thresh = cv2.threshold(
            blur,
            0,
            255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )[1]

        return thresh
