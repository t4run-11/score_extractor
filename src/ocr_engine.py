class OCREngine:

    def __init__(self):
        self.engine_type = None

        # Try RapidOCR first (ONNXRuntime-based PaddleOCR models, works on Python 3.14)
        try:
            from rapidocr_onnxruntime import RapidOCR
            self.ocr = RapidOCR()
            self.engine_type = "rapidocr"
            print("OCREngine initialized with RapidOCR (ONNXRuntime).")
        except Exception:
            # Fallback to PaddleOCR if installed
            try:
                from paddleocr import PaddleOCR
                self.ocr = PaddleOCR(use_angle_cls=True, lang="en")
                self.engine_type = "paddle"
                print("OCREngine initialized with PaddleOCR.")
            except Exception as e:
                raise RuntimeError(
                    "No valid OCR engine available. Please install rapidocr-onnxruntime."
                ) from e

    def extract_text(self, image):
        if image is None:
            return []

        extracted_text = []

        if self.engine_type == "rapidocr":
            results, elapse = self.ocr(image)
            if results:
                for line in results:
                    # line format: [bbox, text, score]
                    if not line or len(line) < 3:
                        continue
                    text = line[1]
                    confidence = line[2]
                    extracted_text.append({
                        "text": text,
                        "confidence": float(confidence)
                    })

        elif self.engine_type == "paddle":
            results = self.ocr.ocr(image)
            if results:
                for result in results:
                    if not result:
                        continue
                    for line in result:
                        if not line or len(line) < 2:
                            continue
                        text = line[1][0]
                        confidence = line[1][1]
                        extracted_text.append({
                            "text": text,
                            "confidence": confidence
                        })

        return extracted_text
