# Disappearing Text Writing App

A desktop writing application built with Python and Tkinter where pausing for more than 5 seconds causes your text to fade and disappear.

## Features

- **5-Second Idle Countdown:** Resets on valid typing and paste events, and pauses cleanly while saving.
- **Visual Fade Effect:** Text color progressively fades as the remaining countdown drops.
- **WPM & Word Count Tracking:** Calculates active writing duration (excluding the 5-second fade-out window) and displays total words and WPM.
- **File Saving with Error Handling:** Save text as `.txt` with `Ctrl+S` (including Windows physical keycode support across keyboard layouts) or the **SAVE** button, with graceful handling for cancel, permissions, and missing folders.
- **Session Reset:** Restart cleanly at any time with the **RESTART** button.

## Screenshot

![Disappearing Text Writing App](screenshot.png)

## Requirements

- Python 3.x with `tkinter` available (no external packages required; see `requirements.txt`).

## How to Run

```bash
python main.py