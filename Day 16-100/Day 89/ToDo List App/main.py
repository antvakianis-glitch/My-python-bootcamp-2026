from datetime import datetime, date, timedelta
import os
import calendar

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import select, or_, nulls_last
from sqlalchemy.orm import DeclarativeBase

load_dotenv()

CATEGORIES = ["Farming", "Development", "Maintenance", "Personal"]
CATEGORY_COLORS = {
    "Farming": "success",
    "Development": "primary",
    "Maintenance": "warning",
    "Personal": "info"
}

STATUSES = ["todo", "doing", "done"]
PRIORITIES = ["Low", "Medium", "High"]

STATUS_LABELS = {"todo": "To Do", "doing": "In Progress", "done": "Completed"}
STATUS_COLORS = {"todo": "secondary", "doing": "primary", "done": "success"}
PRIORITY_COLORS = {'High': 'danger', 'Medium': 'warning', 'Low': 'secondary'}


class Base(DeclarativeBase):
    pass


app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-only-change-me")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///db.sqlite"
db = SQLAlchemy(model_class=Base)
db.init_app(app)


@app.context_processor
def inject_constants():
    return {
        "PRIORITIES": PRIORITIES,
        "STATUSES": STATUSES,
        "STATUS_LABELS": STATUS_LABELS,
        "STATUS_COLORS": STATUS_COLORS,
        "PRIORITY_COLORS": PRIORITY_COLORS,
        "TODAY": date.today(),
        "CATEGORIES": CATEGORIES,
        "CATEGORY_COLORS":CATEGORY_COLORS
    }


class Task(db.Model):
    __tablename__ = "tasks"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    status = db.Column(db.String(20), nullable=False, default=STATUSES[0])
    priority = db.Column(db.String(20), nullable=False, default=PRIORITIES[1])
    due_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    category = db.Column(db.String(50), nullable=False, default="Personal")
    recurrence = db.Column(db.String(20), default='none', nullable=False)


with app.app_context():
    db.create_all()


def seed_database():
    if db.session.scalar(select(Task).limit(1)):
        print("The database already has data. Seeding skipped.")
        return

    initial_tasks = [
        {
            "title": "Flask App Development",
            "description": "Database setup",
            "status": "doing",
            "priority": "High",
            "category": "Development",
            "recurrence": "none",
        },
        {
            "title": "Agricultural Work",
            "description": "Check irrigation system",
            "status": "todo",
            "priority": "High",
            "category": "Farming",
            "recurrence": "weekly",
        },
        {
            "title": "Car Maintenance",
            "description": "Tire replacement",
            "status": "done",
            "priority": "Medium",
            "category": "Maintenance",
            "recurrence": "none",
        },
        {
            "title": "Monthly Financial Review",
            "description": "Check invoices and expenses",
            "status": "todo",
            "priority": "Medium",
            "category": "Personal",
            "recurrence": "monthly",
        },
    ]
    db.session.add_all([Task(**data) for data in initial_tasks])
    db.session.commit()
    print("Seeding finished.")


def get_filtered_tasks_query():
    """Χτίζει και επιστρέφει ένα βασικό ερώτημα SQLAlchemy με όλα τα φίλτρα εφαρμοσμένα."""
    query = select(Task)


    q = request.args.get("q", "").strip()
    if q:
        search_pattern = f"%{q}%"
        query = query.where(
            or_(
                Task.title.ilike(search_pattern),
                Task.description.ilike(search_pattern)
            )
        )


    priority = request.args.get("priority", "").strip()
    if priority in PRIORITIES:
        query = query.where(Task.priority == priority)

    category = request.args.get("category", "").strip()
    if category in CATEGORIES:
        query = query.where(Task.category == category)


    overdue_only = request.args.get("overdue")
    if overdue_only:
        query = query.where(Task.due_date < date.today(), Task.status != "done")

    #
    sort_by = request.args.get("sort", "").strip()
    sort_options = {
        "due_date": nulls_last(Task.due_date.asc()),
        "due_date_desc": nulls_last(Task.due_date.desc()),
        "created_at": Task.created_at.desc(),
        "title": Task.title.asc()
    }
    if sort_by in sort_options:
        query = query.order_by(sort_options[sort_by])
    else:
        query = query.order_by(Task.created_at)

    return query


@app.route("/")
@app.route("/home")
def home():

    base_query = get_filtered_tasks_query()


    tasks_by_status = {
        status: db.session.execute(
            base_query.where(Task.status == status)
        ).scalars().all()
        for status in STATUSES
    }


    all_tasks_unfiltered = db.session.execute(select(Task)).scalars().all()
    total_count = len(all_tasks_unfiltered)
    done_count = sum(1 for t in all_tasks_unfiltered if t.status == "done")
    todo_count = sum(1 for t in all_tasks_unfiltered if t.status == "todo")
    doing_count = sum(1 for t in all_tasks_unfiltered if t.status == "doing")


    completion_rate = int((done_count / total_count * 100) if total_count > 0 else 0)


    filtered_count = sum(len(tasks_by_status[s]) for s in STATUSES)


    filters = {
        "q": request.args.get("q", "").strip(),
        "priority": request.args.get("priority", "").strip(),
        "category": request.args.get("category", "").strip(),
        "overdue": bool(request.args.get("overdue")),
        "sort": request.args.get("sort", "").strip(),
    }

    return render_template(
        "board.html",
        tasks_by_status=tasks_by_status,
        total_count=total_count,
        done_count=done_count,
        todo_count=todo_count,
        doing_count=doing_count,
        completion_rate=completion_rate,
        filtered_count=filtered_count,
        filters=filters,
    )


def read_form():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    status = request.form.get("status", "").strip()
    priority = request.form.get("priority", "").strip()
    category = request.form.get("category", "Personal").strip()
    due_date_str = request.form.get("due_date", "").strip()

    return {
        "title": title,
        "description": description if description else None,
        "status": status,
        "priority": priority,
        "category": category,
        "due_date_raw": due_date_str,
    }


def validate(data):
    if not data["title"]:
        return "Title is required."
    if len(data["title"]) > 100:
        return "Title must be 100 characters or less."
    if data["description"] and len(data["description"]) > 500:
        return "Description must be 500 characters or less."
    if data["status"] not in STATUSES:
        return "Invalid status selection."
    if data["priority"] not in PRIORITIES:
        return "Invalid priority selection."
    if data["category"] not in CATEGORIES:
        return "Invalid category selection."

    if data["due_date_raw"]:
        try:
            data["due_date"] = date.fromisoformat(data["due_date_raw"])
        except ValueError:
            return "Invalid due date format."
    else:
        data["due_date"] = None
    return None


import calendar
from datetime import date, timedelta


def calculate_next_due_date(current_due_date, recurrence):
    base_date = current_due_date or date.today()

    if recurrence == 'daily':
        return base_date + timedelta(days=1)
    elif recurrence == 'weekly':
        return base_date + timedelta(weeks=1)
    elif recurrence == 'monthly':
        month = base_date.month % 12 + 1
        year = base_date.year + (base_date.month // 12)
        last_day_of_month = calendar.monthrange(year, month)[1]
        day = min(base_date.day, last_day_of_month)
        return date(year, month, day)
    return None


@app.route("/add", methods=["GET", "POST"])
def add_task():
    if request.method == "POST":
        data = read_form()
        error = validate(data)

        if error:
            flash(error, "danger")
            return render_template("task_form.html", is_edit=False, data=data)

        new_task = Task(
            title=data["title"],
            description=data["description"],
            status=data["status"],
            priority=data["priority"],
            category=data["category"],
            due_date=data["due_date"],
            recurrence=request.form.get("recurrence", "none"),
        )
        db.session.add(new_task)
        db.session.commit()

        flash("Task added successfully!", "success")
        return redirect(url_for("home"))

    default_status = request.args.get("status", STATUSES[0])
    if default_status not in STATUSES:
        default_status = STATUSES[0]

    data = {"status": default_status, "recurrence": "none"}
    return render_template("task_form.html", is_edit=False, data=data)


@app.route("/move/<int:task_id>", methods=["POST"])
def move_task(task_id):
    task = db.get_or_404(Task, task_id)
    new_status = request.form.get("status", "").strip()

    if new_status not in STATUSES:
        flash("Invalid status selection.", "danger")
        return redirect(url_for("home"))

    if task.status != new_status:
        old_status = task.status
        task.status = new_status


        if old_status != 'completed' and new_status == 'completed' and task.recurrence and task.recurrence != 'none':
            next_date = calculate_next_due_date(task.due_date, task.recurrence)

            next_task = Task(
                title=task.title,
                description=task.description,
                status='todo',
                priority=task.priority,
                category=task.category,
                due_date=next_date,
                recurrence=task.recurrence
            )
            db.session.add(next_task)
            task.recurrence = 'none'

        db.session.commit()
        flash("Task status updated successfully!", "success")

    return redirect(url_for("home"))


@app.route("/edit/<int:task_id>", methods=["POST", "GET"])
def edit_task(task_id):
    task = db.get_or_404(Task, task_id)
    if request.method == "POST":
        data = read_form()
        error = validate(data)

        if error:
            flash(error, "danger")
            return render_template("task_form.html", data=data, is_edit=True)

        task.title = data["title"]
        task.description = data["description"]
        task.status = data["status"]
        task.priority = data["priority"]
        task.due_date = data["due_date"]
        task.recurrence = request.form.get("recurrence", "none")
        task.category = data["category"]

        db.session.commit()
        flash("Task updated successfully!", "success")
        return redirect(url_for("home"))

    data = {
        "title": task.title,
        "description": task.description if task.description else "",
        "status": task.status,
        "priority": task.priority,
        "due_date_raw": task.due_date.isoformat() if task.due_date else "",
        "recurrence": task.recurrence if task.recurrence else "none",
        "category": task.category,  # <-- Φόρτωση της κατηγορίας για να εμφανίζεται επιλεγμένη στη φόρμα
    }
    return render_template("task_form.html", data=data, is_edit=True)


@app.route('/update-status/<int:task_id>', methods=['POST'])
def update_status(task_id):
    task = db.get_or_404(Task, task_id)
    data = request.get_json(silent=True) or {}
    new_status = str(data.get("status", "")).strip()

    if new_status not in STATUSES:
        return jsonify({"success": False, "error": "Invalid status"}), 400

    if task.status != new_status:
        old_status = task.status
        task.status = new_status


        if old_status != 'completed' and new_status == 'completed' and task.recurrence and task.recurrence != 'none':
            next_date = calculate_next_due_date(task.due_date, task.recurrence)

            next_task = Task(
                title=task.title,
                description=task.description,
                status='todo',
                priority=task.priority,
                category=task.category,
                due_date=next_date,
                recurrence=task.recurrence
            )
            db.session.add(next_task)
            task.recurrence = 'none'

        db.session.commit()

    return jsonify({"success": True})


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted.", "success")
    return redirect(url_for("home"))


if __name__ == "__main__":
    with app.app_context():
        seed_database()
        for t in db.session.execute(select(Task)).scalars().all():
            print(
                f"- {t.title} ({t.status}, {t.priority}) created {t.created_at:%Y-%m-%d}"
            )

    app.run(debug=True)


