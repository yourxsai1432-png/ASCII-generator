
import argparse
import cv2
import numpy as np
import os
from PIL import Image, ImageFont, ImageDraw

def get_args():
    parser = argparse.ArgumentParser("High Quality Color ASCII Video")

    parser.add_argument("--input", default="data/input.mp4")
    parser.add_argument("--output", default="data/output_color.mp4")
    parser.add_argument("--num_cols", type=int, default=120)
    parser.add_argument("--scale", type=int, default=1)
    parser.add_argument("--fps", type=int, default=0)
    parser.add_argument("--background", choices=["black", "white"],
                        default="black")

    return parser.parse_args()

def main(opt):

    CHAR_LIST = "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. "

    bg_color = (0, 0, 0) if opt.background == "black" else (255, 255, 255)

    font = ImageFont.truetype(
        "fonts/DejaVuSansMono-Bold.ttf",
        size=10 * opt.scale
    )

    bbox = font.getbbox("A")
    char_width = bbox[2] - bbox[0]
    char_height = bbox[3] - bbox[1]

    cap = cv2.VideoCapture(opt.input)

    if not cap.isOpened():
        print("ERROR: Cannot open input video.")
        return

    fps = opt.fps if opt.fps > 0 else cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        fps = 30

    num_cols = opt.num_cols
    num_chars = len(CHAR_LIST)

    os.makedirs(os.path.dirname(opt.output) or ".", exist_ok=True)

    out = None
    frame_count = 0

    while True:

        success, frame = cap.read()

        if not success:
            break

        height, width = frame.shape[:2]

        cell_width = width / num_cols
        cell_height = 2 * cell_width

        num_rows = int(height / cell_height)

        if num_rows <= 0:
            print("Video resolution is too small.")
            break

        output_width = char_width * num_cols
        output_height = char_height * num_rows

        output_image = Image.new(
            "RGB",
            (output_width, output_height),
            bg_color
        )

        draw = ImageDraw.Draw(output_image)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        for i in range(num_rows):
            for j in range(num_cols):

                y1 = int(i * cell_height)
                y2 = min(int((i + 1) * cell_height), height)

                x1 = int(j * cell_width)
                x2 = min(int((j + 1) * cell_width), width)

                region = frame[y1:y2, x1:x2]
                gray_region = gray[y1:y2, x1:x2]

                if region.size == 0:
                    continue

                brightness = np.mean(gray_region)

                index = min(
                    int(brightness * num_chars / 255),
                    num_chars - 1
                )

                char = CHAR_LIST[index]

                # Convert OpenCV BGR to PIL RGB
                avg_color = np.mean(region, axis=(0, 1))
                color = tuple(
                    int(value) for value in avg_color[::-1]
                )

                draw.text(
                    (j * char_width, i * char_height),
                    char,
                    fill=color,
                    font=font
                )

        output_frame = cv2.cvtColor(
            np.array(output_image),
            cv2.COLOR_RGB2BGR
        )

        # Ensure even dimensions
        h, w = output_frame.shape[:2]
        h -= h % 2
        w -= w % 2

        output_frame = output_frame[:h, :w]

        if out is None:

            out = cv2.VideoWriter(
                opt.output,
                cv2.VideoWriter_fourcc(*"mp4v"),
                fps,
                (w, h)
            )

            if not out.isOpened():
                print("ERROR: Cannot create output video.")
                cap.release()
                return

        out.write(output_frame)
        frame_count += 1

        if frame_count % 50 == 0:
            print("Processed frames:", frame_count)

    cap.release()

    if out is not None:
        out.release()

    cv2.destroyAllWindows()

    print("\nCOLOR ASCII CONVERSION COMPLETED!")
    print("Frames processed:", frame_count)
    print("Output:", opt.output)

if __name__ == "__main__":
    main(get_args())