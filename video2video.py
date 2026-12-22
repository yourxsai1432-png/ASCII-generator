
import argparse
import cv2
import numpy as np
import os
from PIL import Image, ImageFont, ImageDraw


def get_args():
    parser = argparse.ArgumentParser("Video to ASCII")

    parser.add_argument("--input", type=str, default="data/input.mp4")
    parser.add_argument("--output", type=str, default="data/output.mp4")
    parser.add_argument("--mode", type=str, default="simple",
                        choices=["simple", "complex"])
    parser.add_argument("--background", type=str, default="white",
                        choices=["black", "white"])
    parser.add_argument("--num_cols", type=int, default=100)
    parser.add_argument("--scale", type=int, default=1)
    parser.add_argument("--fps", type=int, default=0)
    parser.add_argument("--overlay_ratio", type=float, default=0.2)

    return parser.parse_args()


def main(opt):

    if opt.mode == "simple":
        CHAR_LIST = '@%#*+=-:. '
    else:
        CHAR_LIST = "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. "

    bg_code = 255 if opt.background == "white" else 0

    font = ImageFont.truetype(
        "fonts/DejaVuSansMono-Bold.ttf",
        size=int(10 * opt.scale)
    )

    bbox = font.getbbox("A")
    char_width = bbox[2] - bbox[0]
    char_height = bbox[3] - bbox[1]

    cap = cv2.VideoCapture(opt.input)

    if not cap.isOpened():
        print("ERROR: Cannot open input video.")
        return

    fps = opt.fps if opt.fps > 0 else cap.get(cv2.CAP_PROP_FPS)

    if not fps or fps <= 0:
        fps = 30

    num_cols = opt.num_cols
    num_chars = len(CHAR_LIST)

    out = None
    output_size = None
    frame_count = 0

    os.makedirs(os.path.dirname(opt.output) or ".", exist_ok=True)

    while True:

        flag, frame = cap.read()

        if not flag:
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        height, width = image.shape

        cell_width = width / num_cols
        cell_height = 2 * cell_width

        num_rows = int(height / cell_height)

        if num_rows <= 0:
            print("ERROR: Video resolution is too small.")
            break

        out_width = char_width * num_cols
        out_height = char_height * num_rows

        out_image = Image.new(
            "L",
            (out_width, out_height),
            bg_code
        )

        draw = ImageDraw.Draw(out_image)

        for i in range(num_rows):

            line = ""

            for j in range(num_cols):

                region = image[
                    int(i * cell_height):min(int((i + 1) * cell_height), height),
                    int(j * cell_width):min(int((j + 1) * cell_width), width)
                ]

                if region.size == 0:
                    line += " "
                    continue

                brightness = np.mean(region)

                index = min(
                    int(brightness * num_chars / 255),
                    num_chars - 1
                )

                line += CHAR_LIST[index]

            draw.text(
                (0, i * char_height),
                line,
                fill=255 - bg_code,
                font=font
            )

        out_image = cv2.cvtColor(
            np.array(out_image),
            cv2.COLOR_GRAY2BGR
        )

        # Keep every frame the same dimensions
        h, w = out_image.shape[:2]

        h = h - (h % 2)
        w = w - (w % 2)

        out_image = out_image[:h, :w]

        if out is None:

            output_size = (w, h)

            out = cv2.VideoWriter(
                opt.output,
                cv2.VideoWriter_fourcc(*"mp4v"),
                fps,
                output_size
            )

            if not out.isOpened():
                print("ERROR: Cannot create output video.")
                cap.release()
                return

        elif (w, h) != output_size:

            out_image = cv2.resize(out_image, output_size)

        # Add original video overlay
        if opt.overlay_ratio > 0:

            h, w = out_image.shape[:2]

            overlay_w = max(1, int(w * opt.overlay_ratio))
            overlay_h = max(1, int(h * opt.overlay_ratio))

            overlay = cv2.resize(
                frame,
                (overlay_w, overlay_h)
            )

            out_image[
                h - overlay_h:h,
                w - overlay_w:w
            ] = overlay

        out.write(out_image)

        frame_count += 1

    cap.release()

    if out is not None:
        out.release()

    cv2.destroyAllWindows()

    print("\nConversion finished!")
    print("Frames processed:", frame_count)
    print("Output saved at:", opt.output)

    if frame_count == 0:
        print("WARNING: No frames were converted.")


if __name__ == "__main__":

    opt = get_args()
    main(opt)