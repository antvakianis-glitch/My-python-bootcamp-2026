# PDF to Audiobook

A Python desktop application that converts PDF documents into audio using Google's Gemini Text-to-Speech API.

## Application Preview

![PDF to Audiobook - Application Screenshot](screenshot.png)

## Features

- Select and load PDF documents.
- Extract text from PDF pages using PyPDF.
- Display extracted text in a text area.
- Convert PDF text into natural-sounding speech using Google Gemini TTS.
- Split large documents into smaller text chunks.
- Process chunks sequentially.
- Add a 30-second waiting period between API requests to help manage API rate limits.
- Display conversion progress and status messages.
- Cancel an ongoing conversion.
- Save the generated audiobook as a WAV audio file.

## Technologies Used

- Python
- Tkinter
- Google Gemini API
- Google GenAI SDK
- PyPDF
- python-dotenv
- Wave
- Threading

## Requirements

- Python 3.10 or newer
- A Google Gemini API key
- An active internet connection

## Installation

1. Clone or download this repository.
2. Open the project folder in your terminal.
3. Install the required dependencies:

   ```bash
   py -m pip install -r requirements.txt
   ```

## API Configuration

The application uses the Google Gemini API.

1. Create an API key through Google AI Studio:

   https://aistudio.google.com/

2. Create a file named `.env` in the project directory.
3. Add your API key:

   ```env
   API_KEY=your_api_key_here
   ```

**Important:** Never share your API key or upload your `.env` file to GitHub.

## How to Use

1. Run the application:

   ```bash
   py main.py
   ```

2. Click **OPEN** to select a PDF document.
3. Wait for the application to extract and display the PDF text.
4. Click **CONVERT TO AUDIO**.
5. Choose where to save the generated WAV file.
6. Follow the conversion progress through the status messages.
7. Use **CANCEL** if you want to stop the conversion.

## Project Structure

```text
PDF-to-Audiobook/
│
├── main.py
├── requirements.txt
├── README.md
├── screenshot.png
├── .env
└── .gitignore
```

## Notes

- Large PDF documents are divided into smaller text chunks.
- Audio is generated sequentially.
- A waiting period is used between requests to help manage API rate limits.
- Cancelling the conversion does not immediately interrupt an API request already in progress. Its result is discarded when it returns.
- API usage may be subject to Google's rate limits and free-tier restrictions.

## Future Improvements

- Support additional document formats.
- Add voice and speech configuration options.
- Improve conversion progress reporting.
- Add more audio output formats.
- Improve error handling and recovery.

## Author

Created as a Python learning project.