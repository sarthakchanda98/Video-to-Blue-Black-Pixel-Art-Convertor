import os
import shutil
import subprocess
import tempfile
import cv2
import numpy as np


INPUT_VIDEO_PATH = "input video path.mp4"
OUTPUT_VIDEO_PATH = "output video path.mp4"

PIXEL_WIDTH = 96
PIXEL_HEIGHT = 128

OUTPUT_SIZE = (540, 720)

SHOW_LIVE_PREVIEW = True

BLUE_PALETTE_BGR = np.array(
    [
        [38, 14, 6],     # Dark navy
        [96, 42, 15],    # Deep blue
        [168, 92, 28],   # Mid blue
        [224, 158, 64],  # Bright blue
        [255, 220, 145], # Cyan-blue highlight
    ],
    dtype=np.uint8,
)


def pixelate_frame_blue(
    frame_bgr: np.ndarray,
    pixel_w: int = 96,
    pixel_h: int = 128,
    output_size: tuple[int, int] | None = (540, 720),
) -> np.ndarray:
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    gray = cv2.normalize(gray, None, alpha=0, beta=255, norm_type=cv2.NORM_MINMAX)
    gray = np.clip((gray.astype(np.float32) - 127.5) * 1.25 + 127.5, 0, 255).astype(
        np.uint8
    )

    small = cv2.resize(gray, (pixel_w, pixel_h), interpolation=cv2.INTER_NEAREST)

    levels = len(BLUE_PALETTE_BGR)
    indices = np.clip((small.astype(np.int32) * levels) // 256, 0, levels - 1)
    colored_small = BLUE_PALETTE_BGR[indices]

    target_w, target_h = (
        output_size
        if output_size is not None
        else (frame_bgr.shape[1], frame_bgr.shape[0])
    )
    return cv2.resize(colored_small, (target_w, target_h), interpolation=cv2.INTER_NEAREST)


def mux_audio(silent_video_path: str, source_audio_path: str, final_output_path: str) -> None:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        print("Warning: 'ffmpeg' not found on PATH. Saving video without audio.")
        shutil.move(silent_video_path, final_output_path)
        return

    # First try copying audio stream directly; if codec isn't compatible with MP4, transcode to AAC
    cmd_copy = [
        ffmpeg_bin,
        "-y",
        "-i", silent_video_path,
        "-i", source_audio_path,
        "-c:v", "copy",
        "-c:a", "copy",
        "-map", "0:v:0",
        "-map", "1:a:0?",
        "-shortest",
        final_output_path,
    ]
    res = subprocess.run(cmd_copy, capture_output=True, text=True)
    if res.returncode != 0:
        cmd_aac = [
            ffmpeg_bin,
            "-y",
            "-i", silent_video_path,
            "-i", source_audio_path,
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-map", "0:v:0",
            "-map", "1:a:0?",
            "-shortest",
            final_output_path,
        ]
        res = subprocess.run(cmd_aac, capture_output=True, text=True)

    if res.returncode == 0 and os.path.exists(final_output_path):
        os.remove(silent_video_path)
    else:
        print("Warning: Audio muxing skipped or failed; keeping rendered video track.")
        shutil.move(silent_video_path, final_output_path)


def process_video(
    input_path: str,
    output_path: str,
    pixel_w: int = 96,
    pixel_h: int = 128,
    output_size: tuple[int, int] | None = (540, 720),
    preview: bool = True,
) -> None:
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input video not found: {input_path}")

    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video: {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 30.0

    orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    orig_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out_w, out_h = output_size if output_size is not None else (orig_w, orig_h)

    fd, temp_silent_path = tempfile.mkstemp(suffix=".mp4")
    os.close(fd)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(temp_silent_path, fourcc, fps, (out_w, out_h))
    if not writer.isOpened():
        cap.release()
        if os.path.exists(temp_silent_path):
            os.remove(temp_silent_path)
        raise RuntimeError(f"Failed to create temporary video writer: {temp_silent_path}")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            pixel_frame = pixelate_frame_blue(
                frame,
                pixel_w=pixel_w,
                pixel_h=pixel_h,
                output_size=(out_w, out_h),
            )
            writer.write(pixel_frame)

            if preview:
                cv2.imshow("Blue Pixel Art Video", pixel_frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        cap.release()
        writer.release()
        if preview:
            cv2.destroyAllWindows()

    mux_audio(temp_silent_path, input_path, output_path)
    print(f"Saved pixel-art video to: {output_path}")


if __name__ == "__main__":
    process_video(
        input_path=INPUT_VIDEO_PATH,
        output_path=OUTPUT_VIDEO_PATH,
        pixel_w=PIXEL_WIDTH,
        pixel_h=PIXEL_HEIGHT,
        output_size=OUTPUT_SIZE,
        preview=SHOW_LIVE_PREVIEW,
    )