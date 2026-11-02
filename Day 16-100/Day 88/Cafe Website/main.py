import os

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Integer, String, Boolean
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

load_dotenv()


class Base(DeclarativeBase):
    pass


app = Flask(__name__)

# The key comes from the .env file. The fallback only exists so the project
# still runs for someone who has not created a .env yet.
app.config['SECRET_KEY'] = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


class Cafe(db.Model):
    __tablename__ = 'cafe'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)


# The names of the form fields. They are the same as the columns of the Cafe model.
TEXT_FIELDS = ["name", "location", "seats", "coffee_price", "map_url", "img_url"]
CHECKBOX_FIELDS = ["has_wifi", "has_sockets", "can_take_calls", "has_toilet"]


def read_form():
    """Read the submitted form into a dictionary: cleaned text and True/False for checkboxes."""
    data = {field: request.form.get(field, "").strip() for field in TEXT_FIELDS}
    for field in CHECKBOX_FIELDS:
        data[field] = request.form.get(field) == "on"
    data["coffee_price"] = data["coffee_price"] or None
    return data


def cafe_to_dict(cafe):
    """Turn a Cafe from the database into the same kind of dictionary read_form() gives."""
    return {field: getattr(cafe, field) for field in TEXT_FIELDS + CHECKBOX_FIELDS}


def validate(data):
    """Return an error message if the data is not valid, or None if it is fine."""
    for field in ("name", "location", "seats"):
        if not data[field]:
            return f"Please fill in the {field} field."
    if not data["map_url"].startswith(("http://", "https://")):
        return "Please enter a valid map URL (it must start with http:// or https://)."
    if not data["img_url"].startswith(("http://", "https://")):
        return "Please enter a valid image URL (it must start with http:// or https://)."
    return None


@app.route('/')
def home():
    query = db.select(Cafe)
    filter_options = ["has_wifi", "has_sockets", "has_toilet", "can_take_calls"]
    active_filters = []

    q = request.args.get("q" ,"").strip()
    if q:
        query = query.where(Cafe.name.ilike(f"%{q}%"))

    for option in filter_options:
        if request.args.get(option) == "on":
            active_filters.append(option)
            column = getattr(Cafe, option)
            query = query.where(column.is_(True))

    cafes = db.session.execute(query).scalars().all()
    return render_template('index.html', cafes=cafes, active_filters=active_filters)


@app.route('/add', methods=['POST', 'GET'])
def add_cafe():
    if request.method == 'POST':
        data = read_form()
        error = validate(data)
        if error:
            flash(error, "danger")
            return render_template("add_cafe.html", data=data)

        new_cafe = Cafe(**data)
        try:
            db.session.add(new_cafe)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash(f"'{data['name']}' is already in the database.", "danger")
            return render_template("add_cafe.html", data=data)

        flash("Cafe added successfully!", "success")
        return redirect(url_for('home'))

    return render_template("add_cafe.html", data={})


@app.route('/edit/<int:cafe_id>', methods=['GET', 'POST'])
def edit_cafe(cafe_id):
    cafe = db.get_or_404(Cafe, cafe_id)

    if request.method == 'POST':
        data = read_form()
        error = validate(data)
        if error:
            flash(error, "danger")
            return render_template("add_cafe.html", data=data, is_edit=True)

        for field, value in data.items():
            setattr(cafe, field, value)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash(f"'{data['name']}' is already in the database.", "danger")
            return render_template("add_cafe.html", data=data, is_edit=True)

        flash("Cafe edited successfully!", "success")
        return redirect(url_for('home'))

    return render_template("add_cafe.html", data=cafe_to_dict(cafe), is_edit=True)


@app.route('/delete/<int:cafe_id>', methods=['POST'])
def delete(cafe_id):
    cafe = db.get_or_404(Cafe, cafe_id)
    db.session.delete(cafe)
    db.session.commit()
    flash("Cafe deleted.", "success")
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)
