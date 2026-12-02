import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pypdf import PdfReader
import wave
import threading

cancel_requested = False

load_dotenv()
API_KEY = os.getenv("API_KEY")


def open_file():

    file_path = filedialog.askopenfilename(
        title="Select a PDF to open",
        filetypes=[("PDF files", "*.pdf")],
    )

    if file_path:
        file_label.config(text=file_path, fg="#1f2937")

        reader = PdfReader(file_path)
        text_area.configure(state="normal")
        text_area.delete("1.0", tk.END)

        for i, page in enumerate(reader.pages):
            text_area.insert(tk.END, f"--- Page {i + 1} ---\n")
            text_area.insert(tk.END, (page.extract_text() or "") + "\n\n")

        text_area.configure(state="disabled")

def on_closing():
    answer = messagebox.askyesno("Exit", "Are you sure you want to exit?")

    if answer:

        window.destroy()

def cancel_conversion():
    global cancel_requested
    cancel_requested = True



def convert_to_audio():
    global cancel_requested
    cancel_requested = False

    if not API_KEY:
        messagebox.showerror(
            "Missing API Key",
            "API_KEY was not found in the environment or .env file."
        )
        return

    pdf_text = text_area.get("1.0", tk.END).strip()

    if not pdf_text:
        messagebox.showwarning(
            "No Text",
            "Please open a PDF with text first."
        )
        return

    convert_button.config(state="disabled")

    output_path = filedialog.asksaveasfilename(
        title="Save audiobook as",
        defaultextension=".wav",
        filetypes=[("WAV Audio", "*.wav"), ("All files", "*.*")]
    )

    if not output_path:
        convert_button.config(state="normal")
        return

    chunk_size = 2000
    chunks = [
        pdf_text[i:i + chunk_size]
        for i in range(0, len(pdf_text), chunk_size)
    ]

    audio_chunks = []

    try:
        client = genai.Client(
            api_key=API_KEY,
            http_options={"api_version": "v1beta"},
        )
    except Exception as e:
        convert_button.config(state="normal")
        messagebox.showerror("API Error", str(e))
        return

    def worker(index):
        try:
            chunk = chunks[index]

            response = client.models.generate_content(
                model="gemini-2.5-flash-preview-tts",
                contents=f"Read the following text clearly:\n\n{chunk}",
                config=types.GenerateContentConfig(
                    response_modalities=["AUDIO"],
                ),
            )

            audio_bytes = None

            for candidate in response.candidates or []:
                for part in candidate.content.parts or []:
                    if part.inline_data and part.inline_data.data:
                        audio_bytes = part.inline_data.data
                        break
                if audio_bytes:
                    break

            window.after(
                0, handle_chunk_result, index, audio_bytes, None
            )

        except Exception as e:
            window.after(
                0, handle_chunk_result, index, None, str(e)
            )

    def countdown(seconds, next_index):
        if cancel_requested:
            convert_button.config(state="normal")
            status_label.config(text="Conversion cancelled!")
            return

        if seconds > 0:
            status_label.config(
                text=f"Next chunk starts in {seconds} seconds..."
            )
            window.after(1000, countdown, seconds - 1, next_index)
        else:
            process_next_chunk(next_index)

    def process_next_chunk(index):
        if cancel_requested:
            convert_button.config(state="normal")
            status_label.config(text="Conversion cancelled!")
            return

        if index < len(chunks):
            status_label.config(
                text=f"Processing chunk {index + 1}/{len(chunks)}..."
            )

            threading.Thread(
                target=worker,
                args=(index,),
                daemon=True,
            ).start()

    def handle_chunk_result(index, audio_bytes, error):
        if cancel_requested:
            convert_button.config(state="normal")
            status_label.config(text="Conversion cancelled!")
            return

        if error:
            convert_button.config(state="normal")
            messagebox.showerror(
                "API Error",
                f"Failed at chunk {index + 1}:\n{error}"
            )
            return

        if not audio_bytes:
            convert_button.config(state="normal")
            messagebox.showerror(
                "No Audio",
                f"The API did not return audio for chunk {index + 1}."
            )
            return

        audio_chunks.append(audio_bytes)

        if index + 1 < len(chunks):
            status_label.config(
                text=f"Chunk {index + 1} completed. Waiting 30 seconds before next chunk..."
            )
            countdown(30, index + 1)
            return

        try:
            final_audio = b"".join(audio_chunks)

            with wave.open(output_path, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(24000)
                wf.writeframes(final_audio)

            convert_button.config(state="normal")
            file_label.config(text=output_path)
            status_label.config(
                text=f"Conversion completed: {output_path}",
                fg="#15803d",
                bg="#dcfce7",
            )

            messagebox.showinfo(
                "Success",
                f"Audio file saved to:\n{output_path}"
            )

        except Exception as e:
            convert_button.config(state="normal")
            messagebox.showerror("Audio Error", str(e))

    process_next_chunk(0)


window = tk.Tk()
window.title("PDF to Audiobook")
window.geometry("800x800")
window.config(bg="#f4f6fb")
window.protocol("WM_DELETE_WINDOW", on_closing)

title_label = tk.Label(
    window,
    text="PDF to Audiobook",
    font=("Arial", 18, "bold"),
    bg="#f4f6fb",
)
title_label.pack(anchor="w", padx=20, pady=15)

file_frame = tk.Frame(window, bg="#f4f6fb")
file_frame.pack(fill="x", padx=20, pady=10)


file_row = tk.Frame(file_frame, bg="#f4f6fb")
file_row.pack(fill="x", pady=(0, 6))

file_label = tk.Label(
    file_row,
    text="No file selected",
    font=("Arial", 11),
    bg="white",
    fg="#6b7280",
    anchor="w",
    relief="solid",
    bd=1,
    padx=10,
    pady=8,
)
file_label.pack(side="left", fill="x", expand=True, padx=(0, 8))

open_button = tk.Button(
    file_row,
    text="OPEN",
    command=open_file,
)
open_button.pack(side="right")


status_label = tk.Label(
    file_frame,
    text="Ready",
    font=("Arial", 11),
    bg="white",
    fg="#6b7280",
    anchor="w",
    relief="solid",
    bd=1,
    padx=10,
    pady=8,
)
status_label.pack(fill="x")


action_row = tk.Frame(file_frame, bg="#f4f6fb")
action_row.pack(fill="x", pady=(6, 0))

cancel_button = tk.Button(
    action_row,
    text="CANCEL",
    command=cancel_conversion,
)
cancel_button.pack(side="right", padx=(5, 0))

convert_button = tk.Button(
    action_row,
    text="CONVERT TO AUDIO",
    command=convert_to_audio,
)
convert_button.pack(side="right", padx=(0, 5))

text_area = scrolledtext.ScrolledText(window, wrap=tk.WORD, width=60, height=25)
text_area.pack(padx=20, pady=(10, 20), fill=tk.BOTH, expand=True)

window.mainloop()
