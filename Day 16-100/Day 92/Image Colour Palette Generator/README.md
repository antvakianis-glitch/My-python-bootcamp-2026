
# Image Color Palette Generator

A simple web application built with Python and Flask that extracts the most dominant colors from an uploaded image and displays them as a color palette.

## Screenshot

![Image Color Palette Generator Screenshot](screenshot.png)

## Features

- Upload images in JPG, JPEG, PNG, WEBP, and BMP formats.
- Extract the 10 most dominant colors from an image.
- Display each color's HEX code, RGB values, frequency, and percentage.
- Copy HEX color codes to the clipboard.
- Download the extracted color palette as a CSV file.
- Handle transparent images by displaying them against a white background.

## Technologies Used

- Python
- Flask
- Pillow (PIL)
- Bootstrap
- HTML
- CSS
- JavaScript

## Installation

1. Clone the repository:

   ```bash
   git clone YOUR_REPOSITORY_URL
   ```

2. Navigate to the project folder:

   ```bash
   cd YOUR_PROJECT_FOLDER
   ```

3. Create a virtual environment:

   ```bash
   py -m venv venv
   ```

4. Activate the virtual environment on Windows:

   ```bash
   venv\Scripts\activate
   ```

5. Install the required packages:

   ```bash
   py -m pip install -r requirements.txt
   ```

## Environment Variables

Create a `.env` file in the project root directory and add:

```env
FLASK_SECRET_KEY=your_secret_key
```

Replace `your_secret_key` with a random secret key.

## Run the Application

Start the Flask application:

```bash
py main.py
```

Open your browser and visit:

http://127.0.0.1:5000

## Project Structure

```text
Image-Color-Palette-Generator/
│
├── main.py
├── color_extractor.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env
├── screenshot.png
│
├── static/
│   └── uploads/
│
└── templates/
    └── home.html
```

## Author

Created as a Python learning project.
