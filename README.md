# Blue Pixel Art Video Converter (`vid_to_art.py`)

A Python script that turns any video into a retro **5-shade blue pixel-art video** with an optional live preview window using OpenCV and NumPy.

## Features

* **Low-res pixelation with crisp nearest-neighbor scaling:** Downsamples each frame to a configurable pixel grid (`96x128` by default) and upscales it back (`540x720` by default) without blurring
* **Contrast boost & 5-level blue palette:** Normalizes brightness, increases contrast (`1.25x`), and maps intensities into five BGR blue tones (dark navy to cyan-blue highlight)
* **Live preview window:** Watch frames render in real time and press `q` to stop early[cite: 1]

## How It Works

The conversion pipeline runs in three main stages:

1. **Frame Extraction & Video Writer Setup (`process_video`)**
   * Opens the input video with `cv2.VideoCapture` and reads its FPS and dimensions (defaulting to `30.0` FPS if FPS metadata is missing or invalid)
   * Creates an output video file via `cv2.VideoWriter` with the `mp4v` codec
2. **Pixelation & Blue Palette Mapping (`pixelate_frame_blue`)**
   * Converts each BGR frame to grayscale (`cv2.cvtColor(..., cv2.COLOR_BGR2GRAY)`)
   * Stretches contrast with `cv2.normalize(..., cv2.NORM_MINMAX)` and applies a `1.25x` contrast boost around midpoint `127.5`
   * Resizes down to `(PIXEL_WIDTH, PIXEL_HEIGHT)` (`96x128` by default) using `cv2.INTER_NEAREST` so each block becomes a single pixel cell
   * Quantizes pixel intensities into `5` buckets (`0`–`4`) to index `BLUE_PALETTE_BGR` (from dark navy to cyan-blue highlight), then upscales to `OUTPUT_SIZE` (`540x720` by default) with `cv2.INTER_NEAREST`
3. **Live Preview & Resource Cleanup**
   * Writes each rendered frame to the output video
   * If `SHOW_LIVE_PREVIEW = True`, displays `"Blue Pixel Art Video"` via `cv2.imshow` and exits the loop early if `q` is pressed
   * Releases the capture, writer, and OpenCV windows inside a `finally` block[cite: 1]

## Prerequisites

* **Python 3.10+** (uses built-in type hints like `tuple[int, int] | None`)
* **Python packages:** `opencv-python` (`cv2`) and `numpy`[cite: 1]

Install the Python dependencies:

```bash
pip install opencv-python numpy
```

## Steps to Convert a Video

1. **Place the script and set up your workspace**
   * Place `vid_to_art.py` in your working directory (or note its full path)
2. **Configure input and output paths in `vid_to_art.py`**
   * Open `vid_to_art.py` and set `INPUT_VIDEO_PATH` to your source video file (for example, `"input.mp4"` or `"sample.mp4"`)
   * Set `OUTPUT_VIDEO_PATH` to your desired output path (for example, `"output/pixel_art.mp4"`)
3. **Customize style and preview settings (optional)**
   * Adjust `PIXEL_WIDTH` and `PIXEL_HEIGHT` (`96` and `128` by default) to control pixel block size (smaller values = chunkier pixels)
   * Adjust `OUTPUT_SIZE` (`(540, 720)` by default) to change the final rendered frame dimensions in pixels, or set it to `None` to keep the original input dimensions
   * Set `SHOW_LIVE_PREVIEW = True` to view a live window during processing, or `False` for headless/faster runs
4. **Run the conversion**
   * Execute the script from your terminal:
     ```bash
     python vid_to_art.py
     ```
   * If `SHOW_LIVE_PREVIEW` is enabled, focus the preview window and press `q` to stop reading frames early and finalize the output video
   * Wait for `Saved pixel-art video to: <OUTPUT_VIDEO_PATH>` to appear in the console[cite: 1]
