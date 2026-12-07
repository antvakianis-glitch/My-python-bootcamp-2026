from flask import Flask, render_template, request, flash, session, send_file, redirect
from color_extractor import extract_colors
from PIL import Image
from werkzeug.utils import secure_filename
import os
import io
import csv
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "bmp"}

def allowed_file(filename):
    if filename.split(".")[-1].lower() in ALLOWED_EXTENSIONS:
        return True
    else:
        return False


@app.route("/", methods=["GET", "POST"])
def home():
    session.pop("extract", None)
    if request.method == "POST":
        if "image" not in request.files:
            flash(message="Image not found", category="warning")
            return render_template("home.html")


        file = request.files["image"]

        if file.filename == "" or not allowed_file(file.filename):
                flash(message="Please select a valid image file (JPG, PNG, WEBP or BMP).", category="warning")
                return render_template("home.html")



        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        try:
            with Image.open(file.stream) as img:
                img.verify()

            for old_filename in os.listdir(app.config['UPLOAD_FOLDER']):
                filepath_old = os.path.join(app.config['UPLOAD_FOLDER'], old_filename)
                os.remove(filepath_old)

            file.stream.seek(0)
            file.save(filepath)
        except Exception:
            flash("Invalid image file", category="warning")
            return render_template("home.html")


        data = Image.open(filepath)
        pic = extract_colors(data)

        session["extract"] = pic

        new_filepath = os.path.relpath(filepath, "static").replace("\\", "/")

        return render_template("home.html", image=pic, filepath=new_filepath)

    return render_template("home.html")

@app.route("/download-csv", methods=["GET"])
def download_csv():
    color_data = session.get("extract")
    if color_data is None:
        flash(message="Please select an image", category="warning")
        return redirect("/")

    output = io.StringIO()

    writer = csv.writer(output)
    writer.writerow(["HEX", "Frequency", "Percentage", "RGB"])
    writer.writerows(color_data)

    csv_file = io.BytesIO(output.getvalue().encode("utf-8-sig"))

    return send_file(
        csv_file,
        mimetype="text/csv",
        as_attachment=True,
        download_name="color_palette.csv"
    )

if __name__ == "__main__":
    app.run(debug=False)


