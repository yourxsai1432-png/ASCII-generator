import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import threading
import sys
import os

# Main window
root = tk.Tk()
root.title("ASCII Generator")
root.geometry("750x550")
root.configure(bg="#111827")
root.resizable(False, False)

selected_video = tk.StringVar()
mode = tk.StringVar(value="Color")
quality = tk.StringVar(value="High")

# Colors
BG = "#111827"
CARD = "#1f2937"
ACCENT = "#38bdf8"
WHITE = "#ffffff"


def choose_video():
    filename = filedialog.askopenfilename(
        title="Choose a video",
        filetypes=[
            ("Video files", "*.mp4 *.avi *.mov *.mkv"),
            ("All files", "*.*")
        ]
    )

    if filename:
        selected_video.set(filename)
        status_label.config(text="Video selected successfully!")


def convert_video():

    input_path = selected_video.get()

    if not input_path or not os.path.isfile(input_path):
        messagebox.showerror("Error", "Please select a valid video.")
        return

    output_path = filedialog.asksaveasfilename(
        title="Save ASCII Video",
        defaultextension=".mp4",
        initialfile="ascii_output.mp4",
        filetypes=[("MP4 Video", "*.mp4")]
    )

    if not output_path:
        return

    quality_values = {
        "Low": 60,
        "Medium": 90,
        "High": 120,
        "Ultra": 160
    }

    columns = quality_values[quality.get()]

    if mode.get() == "Color":
        script = "video2video_color.py"
    else:
        script = "video2video.py"

    script_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        script
    )

    if not os.path.isfile(script_path):
        messagebox.showerror(
            "Error",
            f"Cannot find {script}"
        )
        return

    command = [
        sys.executable,
        script_path,
        "--input", input_path,
        "--output", output_path,
        "--num_cols", str(columns)
    ]

    convert_button.config(state="disabled")
    status_label.config(text="Converting video... Please wait.")
    progress.start(10)

    def run_conversion():

        try:
            result = subprocess.run(
                command,
                cwd=os.path.dirname(script_path),
                capture_output=True,
                text=True
            )

            root.after(
                0,
                lambda: finish_conversion(
                    result.returncode,
                    result.stdout,
                    result.stderr,
                    output_path
                )
            )

        except Exception as error:
            root.after(
                0,
                lambda: show_error(str(error))
            )

    threading.Thread(
        target=run_conversion,
        daemon=True
    ).start()


def finish_conversion(code, stdout, stderr, output_path):

    progress.stop()
    convert_button.config(state="normal")

    if code == 0 and os.path.isfile(output_path):

        status_label.config(text="Conversion completed successfully!")

        messagebox.showinfo(
            "Success!",
            f"Your ASCII video is ready!\n\n{output_path}"
        )

    else:

        status_label.config(text="Conversion failed.")

        messagebox.showerror(
            "Conversion Error",
            stderr[-2000:] or stdout[-2000:] or "Unknown error"
        )


def show_error(error):

    progress.stop()
    convert_button.config(state="normal")
    status_label.config(text="Something went wrong.")

    messagebox.showerror("Error", error)


# Header
tk.Label(
    root,
    text="ASCII GENERATOR",
    font=("Arial", 27, "bold"),
    fg=ACCENT,
    bg=BG
).pack(pady=(30, 5))

tk.Label(
    root,
    text="Transform your videos into ASCII art",
    font=("Arial", 12),
    fg="#9ca3af",
    bg=BG
).pack(pady=(0, 25))


# Main card
card = tk.Frame(root, bg=CARD, padx=30, pady=25)
card.pack(padx=45, fill="x")


# Video upload
tk.Label(
    card,
    text="SELECT YOUR VIDEO",
    font=("Arial", 11, "bold"),
    fg=WHITE,
    bg=CARD
).pack(anchor="w")

upload_frame = tk.Frame(card, bg=CARD)
upload_frame.pack(fill="x", pady=12)

tk.Entry(
    upload_frame,
    textvariable=selected_video,
    font=("Arial", 10),
    bg="#374151",
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat"
).pack(side="left", fill="x", expand=True, ipady=10)

tk.Button(
    upload_frame,
    text="Browse",
    command=choose_video,
    bg=ACCENT,
    fg="#111827",
    font=("Arial", 10, "bold"),
    relief="flat",
    cursor="hand2",
    padx=15
).pack(side="right", padx=(10, 0), ipady=6)


# Mode selection
tk.Label(
    card,
    text="CONVERSION MODE",
    font=("Arial", 11, "bold"),
    fg=WHITE,
    bg=CARD
).pack(anchor="w", pady=(15, 8))

mode_box = ttk.Combobox(
    card,
    textvariable=mode,
    values=["Color", "Black & White"],
    state="readonly",
    font=("Arial", 11)
)
mode_box.pack(fill="x", ipady=5)


# Quality selection
tk.Label(
    card,
    text="OUTPUT QUALITY",
    font=("Arial", 11, "bold"),
    fg=WHITE,
    bg=CARD
).pack(anchor="w", pady=(20, 8))

quality_box = ttk.Combobox(
    card,
    textvariable=quality,
    values=["Low", "Medium", "High", "Ultra"],
    state="readonly",
    font=("Arial", 11)
)
quality_box.pack(fill="x", ipady=5)


# Convert button
convert_button = tk.Button(
    root,
    text="CONVERT VIDEO",
    command=convert_video,
    font=("Arial", 14, "bold"),
    bg=ACCENT,
    fg="#111827",
    relief="flat",
    cursor="hand2",
    pady=14
)
convert_button.pack(fill="x", padx=75, pady=25)


# Progress bar
progress = ttk.Progressbar(
    root,
    mode="indeterminate",
    length=500
)
progress.pack(pady=5)


# Status
status_label = tk.Label(
    root,
    text="Ready to convert",
    font=("Arial", 10),
    fg="#9ca3af",
    bg=BG
)
status_label.pack(pady=8)


# Footer
tk.Label(
    root,
    text="ASCII GENERATOR | Powered by Python",
    font=("Arial", 9),
    fg="#6b7280",
    bg=BG
).pack(side="bottom", pady=15)


root.mainloop()