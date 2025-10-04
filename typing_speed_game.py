import tkinter as tk
from tkinter import messagebox
import time
import random
import csv
import json
import os
from datetime import datetime
from pathlib import Path

# -------- Config --------
PARAGRAPHS = [
    "The quick brown fox jumps over the lazy dog.",
    "Python is an interpreted high-level programming language that emphasizes code readability.",
    "Typing speed tests help improve accuracy and speed through practice and consistency.",
    "Machine learning uses data and algorithms to imitate the way humans learn.",
    "Consistency is the key to mastering any skill; small daily improvements add up quickly."
]
TOTAL_TIME = 60  # seconds
CSV_PATH = Path("typing_results.csv")
HIGH_SCORE_PATH = Path("typing_highscore.json")

# -------- Helpers: load/save high score & CSV --------
def load_high_score():
    if HIGH_SCORE_PATH.exists():
        try:
            data = json.loads(HIGH_SCORE_PATH.read_text(encoding="utf-8"))
            return float(data.get("high_score", 0.0))
        except Exception:
            return 0.0
    return 0.0

def save_high_score(value):
    try:
        HIGH_SCORE_PATH.write_text(json.dumps({"high_score": float(value)}), encoding="utf-8")
    except Exception:
        pass

def append_result_csv(timestamp, wpm, accuracy, time_taken, paragraph):
    header_needed = not CSV_PATH.exists()
    with CSV_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if header_needed:
            writer.writerow(["timestamp", "wpm", "accuracy_pct", "time_s", "paragraph_preview"])
        writer.writerow([timestamp, f"{wpm:.2f}", f"{accuracy:.2f}", f"{time_taken:.2f}", paragraph[:100]])

# -------- Core logic --------
high_score = load_high_score()
start_time = None
timer_running = False

def calculate_current(elapsed_seconds):
    typed = entry.get("1.0", tk.END).rstrip("\n")
    original = text_display.cget("text")
    words = typed.split()
    if elapsed_seconds <= 0:
        wpm = 0.0
    else:
        wpm = len(words) / (elapsed_seconds / 60.0)
    # character-based accuracy:
    correct_chars = sum(1 for i, c in enumerate(typed) if i < len(original) and c == original[i])
    accuracy = (correct_chars / len(original) * 100.0) if original else 0.0
    return wpm, accuracy

def start_test():
    global start_time, timer_running
    if timer_running:
        return
    entry.delete("1.0", tk.END)
    text_display.config(text=random.choice(PARAGRAPHS))
    start_time = time.time()
    timer_running = True
    start_btn.config(state="disabled")
    submit_btn.config(state="normal")
    reset_high_btn.config(state="disabled")
    new_paragraph_btn.config(state="disabled")
    update_timer(TOTAL_TIME)

def update_timer(seconds_left):
    global timer_running
    if not timer_running:
        return
    if seconds_left > 0:
        timer_label.config(text=f"Time Left: {seconds_left}s")
        elapsed = TOTAL_TIME - seconds_left
        wpm, acc = calculate_current(elapsed)
        live_results.config(text=f"Speed: {wpm:.2f} WPM | Accuracy: {acc:.2f}%")
        root.after(1000, update_timer, seconds_left - 1)
    else:
        # seconds_left == 0 -> finish now
        finish_test()

def finish_test():
    global timer_running, high_score, start_time
    if not start_time:
        messagebox.showwarning("Typing Test", "Start the test first.")
        return
    timer_running = False
    elapsed = time.time() - start_time
    wpm, acc = calculate_current(elapsed)
    timestamp = datetime.now().isoformat(timespec="seconds")
    append_result_csv(timestamp, wpm, acc, elapsed, text_display.cget("text"))
    new_high = False
    if wpm > high_score:
        high_score = wpm
        save_high_score(high_score)
        new_high = True
    # Reset UI states
    start_btn.config(state="normal")
    submit_btn.config(state="disabled")
    reset_high_btn.config(state="normal")
    new_paragraph_btn.config(state="normal")
    high_label.config(text=f"High Score: {high_score:.2f} WPM")
    title_text = "🎉 New High Score!\n" if new_high else ""
    messagebox.showinfo("Results", f"{title_text}Speed: {wpm:.2f} WPM\nAccuracy: {acc:.2f}%\nTime: {elapsed:.2f} sec\nHigh Score: {high_score:.2f} WPM")
    start_time = None

def submit_early():
    if timer_running:
        finish_test()

def reset_highscore():
    global high_score
    if messagebox.askyesno("Reset High Score", "Are you sure you want to reset the high score?"):
        high_score = 0.0
        save_high_score(high_score)
        high_label.config(text=f"High Score: {high_score:.2f} WPM")
        messagebox.showinfo("Reset", "High score reset to 0.")

def open_results_file():
    # Open CSV in default application (Windows/Mac/Linux)
    try:
        path = str(CSV_PATH.resolve())
        if os.name == "nt":
            os.startfile(path)
        elif sys.platform == "darwin":
            os.system(f"open '{path}'")
        else:
            os.system(f"xdg-open '{path}'")
    except Exception as e:
        messagebox.showerror("Open File", f"Could not open file: {e}")

def new_paragraph():
    text_display.config(text=random.choice(PARAGRAPHS))
    entry.delete("1.0", tk.END)
    live_results.config(text="Speed: 0.00 WPM | Accuracy: 0.00%")

# -------- GUI setup --------
root = tk.Tk()
root.title("Typing Speed Test Game")
root.geometry("920x520")
root.resizable(False, False)

heading = tk.Label(root, text="Typing Speed Test Game", font=("Arial", 22, "bold"))
heading.pack(pady=10)

top_frame = tk.Frame(root)
top_frame.pack(pady=2)
timer_label = tk.Label(top_frame, text=f"Time Left: {TOTAL_TIME}s", font=("Arial", 14))
timer_label.pack(side="left", padx=10)
high_label = tk.Label(top_frame, text=f"High Score: {high_score:.2f} WPM", font=("Arial", 14))
high_label.pack(side="left", padx=20)

text_display = tk.Label(root, text=random.choice(PARAGRAPHS), wraplength=860, font=("Arial", 14), justify="center")
text_display.pack(pady=16)

entry = tk.Text(root, height=6, width=100, font=("Arial", 12))
entry.pack(pady=6)
entry.bind("<Return>", lambda e: None)  # allow Enter but don't insert extra logic

live_results = tk.Label(root, text="Speed: 0.00 WPM | Accuracy: 0.00%", font=("Arial", 12), fg="blue")
live_results.pack(pady=6)

btn_frame = tk.Frame(root)
btn_frame.pack(pady=12)

start_btn = tk.Button(btn_frame, text="Start Test", command=start_test, width=14, bg="#2e8b57", fg="white")
start_btn.grid(row=0, column=0, padx=6)

submit_btn = tk.Button(btn_frame, text="Submit", command=submit_early, width=14, bg="#1e90ff", fg="white", state="disabled")
submit_btn.grid(row=0, column=1, padx=6)

new_paragraph_btn = tk.Button(btn_frame, text="New Paragraph", command=new_paragraph, width=14)
new_paragraph_btn.grid(row=0, column=2, padx=6)

reset_high_btn = tk.Button(btn_frame, text="Reset High Score", command=reset_highscore, width=14)
reset_high_btn.grid(row=0, column=3, padx=6)

# optional: open results file (disabled if CSV not present)
open_results_btn = tk.Button(btn_frame, text="Open Results CSV", command=open_results_file, width=16)
open_results_btn.grid(row=0, column=4, padx=6)

# Start main loop
root.mainloop()
