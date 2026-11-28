import time
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox

BG = "#f4f6fb"
SAMPLE_BG = "#eef2ff"
TYPING_BG = "#ffffff"
TEXT_COLOR = "#1f2937"
MUTED_TEXT = "#6b7280"
DANGER_TEXT = "#dc2626"
BORDER = "#d1d5db"
ACCENT = "#4f46e5"
ACCENT_DARK = "#4338ca"
SAVE_BG = "#0f766e"
SAVE_DARK = "#115e59"

FADE_COLORS = {
    5: TEXT_COLOR,
    4: TEXT_COLOR,
    3: "#4b5563",
    2: "#9ca3af",
    1: "#d8dee9",
}

NON_WRITING_KEYSYMS = {
    "Shift_L",
    "Shift_R",
    "Control_L",
    "Control_R",
    "Alt_L",
    "Alt_R",
    "Alt_GR",
    "ISO_Level3_Shift",
    "Caps_Lock",
    "Num_Lock",
    "Scroll_Lock",
    "Escape",
}

INITIAL_SECONDS = 5
MIN_SECONDS_FOR_WPM = 3

window = tk.Tk()
window.title("Disappearing Text Writing App")
window.geometry("800x720")
window.config(bg=BG)

timer_started = False
seconds = INITIAL_SECONDS
timer_id = None

start_time = None
last_typing_time = None


def counts_as_writing(event) -> bool:
    if not event.char:
        return False

    if event.keysym in NON_WRITING_KEYSYMS:
        return False

    # Control characters (Ctrl+C = \x03, Ctrl+A = \x01, Escape ...) do not count,
    # except BackSpace (\x08), Return (\r), and Tab (\t)
    if ord(event.char) < 32 and event.char not in ("\x08", "\r", "\t"):
        return False

    return True


def get_elapsed_time() -> float:
    if start_time is not None and last_typing_time is not None:
        return max(last_typing_time - start_time, 0.5)
    return 0.5


def update_timer_display():
    color = DANGER_TEXT if seconds <= 2 and timer_started else TEXT_COLOR
    timer_label.config(text=f"{seconds}s", fg=color)


def apply_fade():
    my_entry.config(fg=FADE_COLORS.get(seconds, TEXT_COLOR))


def reset_to_idle():
    global seconds, timer_started, timer_id, start_time, last_typing_time

    start_time = None
    last_typing_time = None

    if timer_id is not None:
        window.after_cancel(timer_id)
        timer_id = None

    seconds = INITIAL_SECONDS
    timer_started = False

    my_entry.config(state="normal", bg=SAMPLE_BG, fg=TEXT_COLOR)
    my_entry.delete("1.0", "end")
    my_entry.focus_set()

    timer_label.config(text=f"{INITIAL_SECONDS}s", fg=TEXT_COLOR)
    status_label.config(
        text="Start typing — pause for 5s and your text disappears",
        fg=MUTED_TEXT,
    )
    words_label.config(text="")


def start_countdown():
    """Starts (or restarts) the idle countdown from INITIAL_SECONDS."""
    global seconds, timer_id, timer_started

    if timer_id is not None:
        window.after_cancel(timer_id)
        timer_id = None

    seconds = INITIAL_SECONDS
    timer_started = True
    apply_fade()
    my_entry.config(bg=TYPING_BG)
    status_label.config(text="Writing in progress — keep typing!", fg="#4b5563")
    update_timer_display()
    timer_id = window.after(1000, update_timer)


def update_timer():
    global seconds, timer_id, timer_started
    seconds -= 1

    if seconds > 0:
        apply_fade()
        update_timer_display()
        timer_id = window.after(1000, update_timer)
    else:
        elapsed_time = get_elapsed_time()
        has_text = bool(my_entry.get("1.0", "end-1c").strip())

        if not has_text:
            reset_to_idle()
            return

        timer_started = False
        timer_id = None
        typed = my_entry.get("1.0", "end-1c")
        my_entry.delete("1.0", "end")
        my_entry.config(state="disabled", bg=SAMPLE_BG, fg=TEXT_COLOR)
        timer_label.config(text="0s", fg=DANGER_TEXT)
        status_label.config(
            text="Time's up! Your text vanished — hit RESTART to try again.",
            fg=DANGER_TEXT,
        )
        word_count = calculate_word_count(typed)
        wpm = calculate_wpm(typed, elapsed_time)
        display_wpm(word_count, wpm)


def handle_paste(event):
    global start_time, last_typing_time

    if my_entry.cget("state") == "disabled":
        return "break"

    now = time.time()
    if start_time is None:
        start_time = now
        last_typing_time = now
        start_countdown()


def handle_ctrl_s(event):
    if event.keycode == 83 or event.keysym.lower() == "s" or event.char == "\x13":
        return save_file(event)


def start_timer(event):
    global start_time, last_typing_time

    if my_entry.cget("state") == "disabled":
        return

    if not counts_as_writing(event):
        return

    now = time.time()
    if start_time is None:
        start_time = now
    last_typing_time = now

    start_countdown()


def calculate_word_count(typed):
    typed_words = typed.split()
    return len(typed_words)


def calculate_wpm(typed, elapsed_time):
    if elapsed_time < MIN_SECONDS_FOR_WPM:
        return None
    return (calculate_word_count(typed) / elapsed_time) * 60


def format_wpm(counted_wpm) -> str:
    return "—" if counted_wpm is None else f"{counted_wpm:.1f}"


def display_wpm(word_count, counted_wpm):
    words_label.config(
        text=f"Total words: {word_count}  |  WPM: {format_wpm(counted_wpm)}",
        fg=TEXT_COLOR,
    )


def keep_writing(message):
    my_entry.focus_set()
    start_countdown()
    status_label.config(text=message, fg=DANGER_TEXT)


def save_file(event=None):
    global timer_id

    if my_entry.cget("state") == "disabled":
        messagebox.showwarning(
            title="Warning",
            message="Time has expired and the text was cleared. Press RESTART to begin a new session.",
        )
        return "break"

    data = my_entry.get("1.0", "end-1c")

    if not data.strip():
        messagebox.showwarning(title="Warning", message="There is no text to save.")
        return "break"

    if timer_id is not None:
        window.after_cancel(timer_id)
        timer_id = None

    status_label.config(text="Saving — countdown paused", fg=MUTED_TEXT)

    file_name = f"{datetime.now():%Y-%m-%d_%H-%M}.txt"
    path = filedialog.asksaveasfilename(
        initialfile=file_name,
        defaultextension=".txt",
        filetypes=[("Text File", "*.txt")],
    )

    if not path:
        keep_writing("Save cancelled — keep writing!")
        return "break"

    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
    except PermissionError:
        messagebox.showwarning(
            title="Warning",
            message="You don't have permission to save in this folder.",
        )
        keep_writing("Could not save — keep writing!")
    except FileNotFoundError:
        messagebox.showwarning(
            title="Warning",
            message=f"The folder of this path doesn't exist:\n{path}",
        )
        keep_writing("Could not save — keep writing!")
    except OSError as e:
        messagebox.showwarning(
            title="System Error (OSError)",
            message=f"An error occurred while saving the file:\n{e}",
        )
        keep_writing("Could not save — keep writing!")
    else:
        elapsed_time = get_elapsed_time()
        word_count = calculate_word_count(data)
        wpm = calculate_wpm(data, elapsed_time)
        reset_to_idle()
        status_label.config(
            text=f"Saved {word_count} words (WPM: {format_wpm(wpm)}) to {path}",
            fg="#15803d",
        )

    return "break"


first_label = tk.Label(
    window,
    text="Disappearing Text Writing App",
    fg=TEXT_COLOR,
    bg=BG,
    font=("Arial", 20, "bold"),
)
first_label.pack(pady=(18, 2))

status_label = tk.Label(
    window,
    text="Start typing — pause for 5s and your text disappears",
    fg=MUTED_TEXT,
    bg=BG,
    font=("Arial", 10),
)
status_label.pack(pady=(0, 8))

timer_label = tk.Label(
    window,
    text=f"{INITIAL_SECONDS}s",
    fg=TEXT_COLOR,
    bg=BG,
    font=("Arial", 15, "bold"),
)
timer_label.pack(pady=(2, 4))

my_entry = tk.Text(
    window,
    bg=SAMPLE_BG,
    fg=TEXT_COLOR,
    wrap="word",
    height=13,
    width=70,
    font=("Arial", 12),
    relief="flat",
    padx=12,
    pady=10,
    highlightthickness=1,
    highlightbackground=BORDER,
)
my_entry.pack(padx=20, pady=12)

buttons_frame = tk.Frame(window, bg=BG)
buttons_frame.pack(pady=8)

restart_button = tk.Button(
    buttons_frame,
    text="RESTART",
    command=reset_to_idle,
    bg=ACCENT,
    fg="white",
    activebackground=ACCENT_DARK,
    activeforeground="white",
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=20,
    pady=6,
    cursor="hand2",
)
restart_button.pack(side="left", padx=(0, 10))

save_button = tk.Button(
    buttons_frame,
    text="SAVE",
    command=save_file,
    bg=SAVE_BG,
    fg="white",
    activebackground=SAVE_DARK,
    activeforeground="white",
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=20,
    pady=6,
    cursor="hand2",
)
save_button.pack(side="left")

words_label = tk.Label(window, text="", fg=TEXT_COLOR, bg=BG, font=("Arial", 14, "bold"))
words_label.pack(pady=5)

my_entry.bind("<Key>", start_timer)
my_entry.bind("<<Paste>>", handle_paste)
my_entry.bind("<Control-Key>", handle_ctrl_s)
my_entry.bind("<Control-s>", save_file)
my_entry.focus_set()

window.mainloop()