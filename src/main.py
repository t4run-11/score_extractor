import os
import sys
import argparse
import time
import cv2

from video_reader import VideoReader
from detector import ScoreboardDetector
from preprocessor import ImagePreprocessor
from ocr_engine import OCREngine
from parser import ScoreParser
from change_detector import ChangeDetector
from exporter import Exporter


def main():
    parser_cli = argparse.ArgumentParser(description="Scoreboard Data Extractor from Video")
    parser_cli.add_argument("--video", type=str, default=os.path.join("input", "bowling_scoreboard.mp4"), help="Path to input video")
    parser_cli.add_argument("--no-display", action="store_true", help="Disable OpenCV video display window")
    parser_cli.add_argument("--sample-fps", type=float, default=3.0, help="Target frames per second to process (default: 3.0)")
    args = parser_cli.parse_args()

    video_path = args.video
    show_display = not args.no_display
    sample_fps = args.sample_fps

    if not os.path.exists(video_path):
        print(f"Error: Input video not found at '{video_path}'", flush=True)
        sys.exit(1)

    print("Initializing Score Extractor Pipeline...", flush=True)
    reader = VideoReader(video_path)
    detector = ScoreboardDetector()
    preprocessor = ImagePreprocessor()
    ocr_engine = OCREngine()
    parser = ScoreParser()
    change_detector = ChangeDetector()
    exporter = Exporter()

    # Calculate frame step based on video FPS and target sample FPS
    frame_step = max(1, int(round(reader.fps / sample_fps))) if sample_fps > 0 else 1
    print(f"Processing video at ~{reader.fps / frame_step:.1f} FPS (Sampling every {frame_step} frame(s))...", flush=True)

    start_time = time.time()
    raw_frame_count = 0
    sampled_frame_count = 0
    ocr_call_count = 0

    for frame, timestamp in reader.get_frames():
        raw_frame_count += 1

        # Frame Subsampling (3 FPS sampling)
        if (raw_frame_count - 1) % frame_step != 0:
            continue

        sampled_frame_count += 1
        roi, bbox = detector.detect(frame)
        processed_roi = preprocessor.preprocess(roi)

        if processed_roi is None:
            continue

        # Pre-OCR Pixel Change Detection (Skip OCR if ROI image is unchanged)
        if not change_detector.has_image_changed(processed_roi):
            if show_display:
                frame_visualized = detector.draw_box(frame, bbox)
                cv2.imshow("Scoreboard Detection", frame_visualized)
                if cv2.waitKey(1) & 0xFF == 27:
                    print("\nUser interrupted execution.", flush=True)
                    break
            continue

        ocr_call_count += 1
        ocr_results = ocr_engine.extract_text(processed_roi)
        structured_data = parser.parse(ocr_results)
        if not structured_data.get("player"):
            continue

        if change_detector.has_changed(structured_data):
            exporter.add_record(timestamp, structured_data)
            print(f"[{timestamp:.2f}s] {structured_data}", flush=True)

        if sampled_frame_count % 10 == 0:
            print(f"Processed {raw_frame_count}/{reader.total_frames} video frames... (Time: {timestamp:.2f}s)", flush=True)

        if show_display:
            frame_visualized = detector.draw_box(frame, bbox)
            cv2.imshow("Scoreboard Detection", frame_visualized)
            if cv2.waitKey(1) & 0xFF == 27:  # Press ESC to exit
                print("\nUser interrupted execution.", flush=True)
                break

    if show_display:
        cv2.destroyAllWindows()

    elapsed = time.time() - start_time
    output_csv = os.path.join("output", "scores.csv")
    output_json = os.path.join("output", "scores.json")

    exporter.save_csv(output_csv)
    exporter.save_json(output_json)

    print(f"\nFinished processing {raw_frame_count} video frames ({sampled_frame_count} sampled, {ocr_call_count} OCR evaluations).", flush=True)
    print(f"Total processing time: {elapsed:.2f} seconds.", flush=True)
    print(f"Results successfully saved to:\n  - {output_csv}\n  - {output_json}", flush=True)


if __name__ == "__main__":
    main()