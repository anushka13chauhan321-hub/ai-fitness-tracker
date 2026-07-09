"""Report generation in PDF, CSV, and Excel formats.

Aggregates profile, workout/diet/water summaries, weight progress, goal progress,
BMI/BMR, and AI recommendations for weekly / monthly / yearly periods.
"""
import csv
import io
from datetime import date
from typing import Dict

from sqlalchemy.orm import Session

from app.crud import goal as goal_crud
from app.crud import user as user_crud
from app.crud import weight as weight_crud
from app.schemas.health import (
    ActivityLevel,
    Gender,
    HealthMetricsRequest,
)
from app.services import (
    account_service,
    ai_service,
    analytics_service,
    health_service,
)

PERIOD_DAYS = {"weekly": 7, "monthly": 30, "yearly": 365}


def build_report_data(db: Session, user_id: int, period: str) -> Dict:
    if period not in PERIOD_DAYS:
        raise ValueError("period must be weekly, monthly or yearly")
    days = PERIOD_DAYS[period]
    today = date.today()

    user = user_crud.get_user_by_id(db, user_id)
    account = account_service.get_account(db, user_id)
    goal = goal_crud.get_active(db, user_id)
    latest = weight_crud.get_latest(db, user_id)
    current_weight = latest.weight if latest else None

    workouts = analytics_service.workout_stats(db, user_id, today, days)
    diet = analytics_service.diet_stats(db, user_id, today, days)
    water = analytics_service.water_stats(db, user_id, today, days)
    weight = analytics_service.weight_progress(db, user_id, days)

    bmi = bmi_cat = bmr = None
    if account and account.height_cm and account.age and account.gender and current_weight:
        res = health_service.calculate(
            HealthMetricsRequest(
                weight=current_weight,
                height=account.height_cm,
                age=account.age,
                gender=Gender(account.gender),
                activity_level=ActivityLevel(account.activity_level or "moderate"),
            )
        )
        bmi, bmi_cat, bmr = res.bmi, res.bmi_category, res.bmr

    recs = ai_service.full_recommendations(db, user_id, today)

    return {
        "period": period,
        "generated_on": today.isoformat(),
        "user": {
            "full_name": user.full_name if user else "",
            "email": user.email if user else "",
            "height_cm": account.height_cm if account else None,
            "age": account.age if account else None,
            "gender": account.gender if account else None,
            "activity_level": account.activity_level if account else None,
        },
        "workouts": workouts,
        "diet": diet,
        "water": water,
        "weight": weight,
        "goal": goal,
        "current_weight": current_weight,
        "bmi": bmi,
        "bmi_category": bmi_cat,
        "bmr": bmr,
        "recommendations": recs,
    }


# ── CSV ─────────────────────────────────────────────────────
def to_csv(data: Dict) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["AI Fitness Tracker", f"{data['period'].title()} Report"])
    w.writerow(["Generated on", data["generated_on"]])
    w.writerow([])
    w.writerow(["Profile"])
    for k, v in data["user"].items():
        w.writerow([k, v])
    w.writerow([])
    w.writerow(["Body metrics"])
    w.writerow(["Current weight (kg)", data["current_weight"]])
    w.writerow(["BMI", data["bmi"]])
    w.writerow(["BMI category", data["bmi_category"]])
    w.writerow(["BMR (kcal)", data["bmr"]])
    w.writerow([])
    w.writerow(["Workout summary"])
    w.writerow(["Total workouts", data["workouts"].total_workouts])
    w.writerow(["Calories burned", data["workouts"].total_calories_burned])
    w.writerow(["Duration (min)", data["workouts"].total_duration_minutes])
    w.writerow([])
    w.writerow(["Diet summary"])
    w.writerow(["Total calories", data["diet"].total_calories])
    w.writerow(["Avg calories/day", data["diet"].avg_calories_per_day])
    w.writerow(["Protein (g)", data["diet"].total_protein])
    w.writerow(["Carbs (g)", data["diet"].total_carbohydrates])
    w.writerow(["Fats (g)", data["diet"].total_fats])
    w.writerow([])
    w.writerow(["Water summary"])
    w.writerow(["Total (ml)", data["water"].total_ml])
    w.writerow(["Avg ml/day", data["water"].avg_ml_per_day])
    w.writerow([])
    w.writerow(["Weight progress"])
    w.writerow(["Start", data["weight"].start_weight])
    w.writerow(["Latest", data["weight"].latest_weight])
    w.writerow(["Change", data["weight"].change])
    w.writerow([])
    w.writerow(["Daily workout series"])
    w.writerow(["date", "workouts", "calories", "duration"])
    for p in data["workouts"].daily:
        w.writerow([p.date, p.workouts, p.calories, p.duration])
    w.writerow([])
    w.writerow(["Recommendations"])
    recs = data["recommendations"]
    w.writerow(["Workout focus", recs.workout.focus])
    w.writerow(["Recommended calories", recs.calorie_recommendation])
    w.writerow(["Recommended water (ml)", recs.water_recommendation_ml])
    for s in recs.goal_suggestions:
        w.writerow(["Goal suggestion", s])
    return buf.getvalue().encode("utf-8")


# ── Excel ───────────────────────────────────────────────────
def to_excel(data: Dict) -> bytes:
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, Reference
    from openpyxl.styles import Font

    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    bold = Font(bold=True)

    ws["A1"] = "AI Fitness Tracker"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"{data['period'].title()} Report"
    ws["A3"] = f"Generated on {data['generated_on']}"

    rows = [
        ("Profile", ""),
        ("Name", data["user"]["full_name"]),
        ("Email", data["user"]["email"]),
        ("Current weight (kg)", data["current_weight"]),
        ("BMI", data["bmi"]),
        ("BMI category", data["bmi_category"]),
        ("BMR (kcal)", data["bmr"]),
        ("", ""),
        ("Workout summary", ""),
        ("Total workouts", data["workouts"].total_workouts),
        ("Calories burned", data["workouts"].total_calories_burned),
        ("Duration (min)", data["workouts"].total_duration_minutes),
        ("", ""),
        ("Diet summary", ""),
        ("Total calories", data["diet"].total_calories),
        ("Protein (g)", data["diet"].total_protein),
        ("Carbs (g)", data["diet"].total_carbohydrates),
        ("Fats (g)", data["diet"].total_fats),
        ("", ""),
        ("Water total (ml)", data["water"].total_ml),
        ("Weight change (kg)", data["weight"].change),
    ]
    r = 5
    for label, value in rows:
        cell = ws.cell(row=r, column=1, value=label)
        # Rows with an empty value act as section headers -> bold.
        if label and value == "":
            cell.font = bold
        ws.cell(row=r, column=2, value=value)
        r += 1

    # Daily workout sheet + chart
    ws2 = wb.create_sheet("Daily")
    ws2.append(["Date", "Workouts", "Calories", "Duration"])
    for p in data["workouts"].daily:
        ws2.append([str(p.date), p.workouts, p.calories, p.duration])
    if len(data["workouts"].daily) > 1:
        chart = BarChart()
        chart.title = "Calories burned per day"
        n = len(data["workouts"].daily)
        vals = Reference(ws2, min_col=3, min_row=1, max_row=n + 1)
        cats = Reference(ws2, min_col=1, min_row=2, max_row=n + 1)
        chart.add_data(vals, titles_from_data=True)
        chart.set_categories(cats)
        ws2.add_chart(chart, "F2")

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


# ── PDF ─────────────────────────────────────────────────────
def to_pdf(data: Dict) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )
    from reportlab.graphics.shapes import Drawing
    from reportlab.graphics.charts.barcharts import VerticalBarChart

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="Fitness Report")
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("AI Fitness Tracker", styles["Title"]))
    story.append(
        Paragraph(
            f"{data['period'].title()} Report — {data['generated_on']}",
            styles["Heading2"],
        )
    )
    story.append(Spacer(1, 0.4 * cm))

    u = data["user"]
    story.append(Paragraph("Profile", styles["Heading3"]))
    profile_tbl = Table(
        [
            ["Name", u["full_name"] or "-"],
            ["Email", u["email"] or "-"],
            ["Height (cm)", u["height_cm"] or "-"],
            ["Age", u["age"] or "-"],
            ["Gender", u["gender"] or "-"],
            ["Activity", u["activity_level"] or "-"],
        ],
        colWidths=[5 * cm, 10 * cm],
    )
    profile_tbl.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]
        )
    )
    story.append(profile_tbl)
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("Body metrics", styles["Heading3"]))
    metrics_tbl = Table(
        [
            ["Current weight", f"{data['current_weight']} kg" if data["current_weight"] else "-"],
            ["BMI", f"{data['bmi']} ({data['bmi_category']})" if data["bmi"] else "-"],
            ["BMR", f"{data['bmr']} kcal" if data["bmr"] else "-"],
        ],
        colWidths=[5 * cm, 10 * cm],
    )
    metrics_tbl.setStyle(
        TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey), ("FONTSIZE", (0, 0), (-1, -1), 9)])
    )
    story.append(metrics_tbl)
    story.append(Spacer(1, 0.3 * cm))

    wsum = data["workouts"]
    dsum = data["diet"]
    watersum = data["water"]
    weight = data["weight"]
    story.append(Paragraph("Summary", styles["Heading3"]))
    summary_tbl = Table(
        [
            ["Metric", "Value"],
            ["Total workouts", wsum.total_workouts],
            ["Calories burned", wsum.total_calories_burned],
            ["Workout minutes", wsum.total_duration_minutes],
            ["Total calories eaten", dsum.total_calories],
            ["Avg calories/day", dsum.avg_calories_per_day],
            ["Protein / Carbs / Fats (g)", f"{dsum.total_protein:.0f} / {dsum.total_carbohydrates:.0f} / {dsum.total_fats:.0f}"],
            ["Total water (ml)", watersum.total_ml],
            ["Weight change (kg)", weight.change if weight.change is not None else "-"],
        ],
        colWidths=[8 * cm, 7 * cm],
    )
    summary_tbl.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]
        )
    )
    story.append(summary_tbl)
    story.append(Spacer(1, 0.4 * cm))

    # Chart: calories burned per day (sampled to keep it readable)
    daily = wsum.daily
    if daily:
        step = max(1, len(daily) // 14)
        sampled = daily[::step]
        drawing = Drawing(440, 180)
        chart = VerticalBarChart()
        chart.x, chart.y, chart.width, chart.height = 30, 20, 380, 140
        chart.data = [[p.calories for p in sampled]]
        chart.categoryAxis.categoryNames = [str(p.date)[5:] for p in sampled]
        chart.categoryAxis.labels.angle = 45
        chart.categoryAxis.labels.fontSize = 6
        chart.bars[0].fillColor = colors.HexColor("#f59e0b")
        drawing.add(chart)
        story.append(Paragraph("Calories burned per day", styles["Heading3"]))
        story.append(drawing)
        story.append(Spacer(1, 0.3 * cm))

    recs = data["recommendations"]
    story.append(Paragraph("AI Recommendations", styles["Heading3"]))
    story.append(
        Paragraph(f"<b>Workout:</b> {recs.workout.focus} — {recs.workout.rationale}", styles["Normal"])
    )
    story.append(
        Paragraph(
            f"<b>Diet:</b> {recs.calorie_recommendation} kcal/day, "
            f"{recs.water_recommendation_ml} ml water. {recs.diet.rationale}",
            styles["Normal"],
        )
    )
    for s in recs.goal_suggestions:
        story.append(Paragraph(f"• {s}", styles["Normal"]))

    doc.build(story)
    return buf.getvalue()


def render(data: Dict, fmt: str) -> tuple[bytes, str, str]:
    """Return (content, media_type, filename)."""
    period = data["period"]
    if fmt == "csv":
        return to_csv(data), "text/csv", f"fitness_report_{period}.csv"
    if fmt == "excel":
        return (
            to_excel(data),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            f"fitness_report_{period}.xlsx",
        )
    return to_pdf(data), "application/pdf", f"fitness_report_{period}.pdf"
