import tkinter as tk
from tkinter import messagebox, ttk


def calculate_bmi(height_cm, weight_kg):
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 2)


def calculate_fat_percentage(bmi, age, gender):
    if gender == "Male":
        fat = 1.20 * bmi + 0.23 * age - 16.2
    else:
        fat = 1.20 * bmi + 0.23 * age - 5.4
    return round(fat, 2)


def fitness_level(bmi):
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Healthy"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def calorie_suggestions(height_cm, weight_kg, age, sex, activity):
    activity_factors = {
        "Sedentary (little/no exercise)": 1.2,
        "Low active (light activity)": 1.375,
        "Active (moderate activity)": 1.55,
        "Very active (high activity)": 1.725,
    }
    sex_adjustment = 5 if sex == "Male" else -161
    resting_calories = 10 * weight_kg + 6.25 * height_cm - 5 * age + sex_adjustment
    maintenance = resting_calories * activity_factors[activity]

    def nearest_ten(value):
        return int(round(value / 10) * 10)

    return {
        "Maintain": nearest_ten(maintenance),
        "Weight loss": nearest_ten(maintenance * 0.9),
        "Muscle gain": nearest_ten(maintenance * 1.05),
        "Weight gain": nearest_ten(maintenance * 1.1),
    }


def teen_maintenance_calories(height_cm, weight_kg, age, sex, activity):
    activity_factors = {
        "Sedentary (little/no exercise)": {"Male": 1.00, "Female": 1.00},
        "Low active (light activity)": {"Male": 1.13, "Female": 1.16},
        "Active (moderate activity)": {"Male": 1.26, "Female": 1.31},
        "Very active (high activity)": {"Male": 1.42, "Female": 1.56},
    }
    if not 9 <= age <= 18:
        raise ValueError("Teen energy estimates are intended for ages 9 through 18.")

    height_m = height_cm / 100
    activity_factor = activity_factors[activity][sex]
    if sex == "Male":
        estimate = (
            88.5 - 61.9 * age
            + activity_factor * (26.7 * weight_kg + 903 * height_m)
            + 25
        )
    else:
        estimate = (
            135.3 - 30.8 * age
            + activity_factor * (10.0 * weight_kg + 934 * height_m)
            + 25
        )
    return int(round(estimate / 10) * 10)


def height_to_cm(unit, cm_value, feet_value, inches_value):
    if unit == "cm":
        return float(cm_value)
    return (int(feet_value) * 12 + float(inches_value)) * 2.54


def weight_to_kg(unit, value):
    weight = float(value)
    return weight if unit == "kg" else weight * 0.45359237


def draw_metric(canvas, title, value, maximum, unit, ticks, segments=None):
    canvas.delete("all")
    width = max(canvas.winfo_width(), 220)
    left = 18
    right = width - 18
    track_width = right - left
    track_top = 38
    track_bottom = 54

    canvas.create_text(
        left, 15, anchor="w", text=title,
        fill="#475569", font=("Segoe UI", 9, "bold"),
    )
    value_text = "--" if value is None else f"{value:g}{' ' + unit if unit else ''}"
    canvas.create_text(
        right, 15, anchor="e", text=value_text,
        fill="#172033", font=("Segoe UI", 10, "bold"),
    )

    if segments:
        for start, end, color in segments:
            x1 = left + track_width * (start / maximum)
            x2 = left + track_width * (end / maximum)
            canvas.create_rectangle(
                x1, track_top, x2, track_bottom, fill=color, outline=color,
            )
    else:
        canvas.create_rectangle(
            left, track_top, right, track_bottom,
            fill="#e2e8f0", outline="#e2e8f0",
        )
        if value is not None:
            filled_to = left + track_width * min(max(value / maximum, 0), 1)
            canvas.create_rectangle(
                left, track_top, filled_to, track_bottom,
                fill="#3b82f6", outline="#3b82f6",
            )

    for tick in ticks:
        x = left + track_width * (tick / maximum)
        canvas.create_line(x, track_bottom + 2, x, track_bottom + 6, fill="#94a3b8")
        canvas.create_text(
            x, track_bottom + 10, anchor="n", text=str(tick),
            fill="#94a3b8", font=("Segoe UI", 8),
        )

    if value is not None:
        marker_x = left + track_width * min(max(value / maximum, 0), 1)
        canvas.create_oval(
            marker_x - 5, track_top - 3, marker_x + 5, track_bottom + 3,
            fill="#172554", outline="#ffffff", width=2,
        )


def redraw_charts(event=None):
    del event
    if teen_mode_active:
        draw_metric(
            chart_bmi_canvas, "BMI  |  raw value; use an age-specific chart",
            float(chart_bmi.get()) if chart_bmi.get() else None,
            40, "", [0, 10, 20, 30, 40],
        )
        draw_metric(
            chart_fat_canvas, "BODY FAT  |  not estimated for teens",
            None, 50, "%", [0, 10, 20, 30, 40, 50],
        )
    else:
        bmi_segments = [
            (0, 18.5, "#bfdbfe"),
            (18.5, 25, "#86efac"),
            (25, 30, "#fde68a"),
            (30, 40, "#fca5a5"),
        ]
        draw_metric(
            chart_bmi_canvas, "BMI  |  scale 0-40",
            float(chart_bmi.get()) if chart_bmi.get() else None,
            40, "", [0, 10, 20, 30, 40], bmi_segments,
        )
        draw_metric(
            chart_fat_canvas, "ESTIMATED BODY FAT",
            float(chart_fat.get()) if chart_fat.get() else None,
            50, "%", [0, 10, 20, 30, 40, 50],
        )
    targets = {}
    for label, variable in calorie_chart_values.items():
        value = variable.get()
        targets[label] = int(value) if value.isdigit() else value or None
    draw_calorie_targets(chart_calorie_canvas, targets)


def draw_calorie_targets(canvas, targets):
    canvas.delete("all")
    width = max(canvas.winfo_width(), 360)
    left = 18
    bar_left = 112
    bar_right = width - 145
    entries = [
        ("Maintain", targets["Maintain"], "#2563eb"),
        ("Weight loss", targets["Weight loss"], "#14b8a6"),
        ("Muscle gain", targets["Muscle gain"], "#8b5cf6"),
        ("Weight gain", targets["Weight gain"], "#f59e0b"),
    ]
    max_target = max(
        (value for _, value, _ in entries if isinstance(value, (int, float))),
        default=4000,
    )
    maximum = max(4000, ((max_target + 499) // 500) * 500)

    canvas.create_text(
        left, 15, anchor="w", text="DAILY CALORIE GUIDES  |  kcal/day",
        fill="#475569", font=("Segoe UI", 9, "bold"),
    )
    for index, (label, value, color) in enumerate(entries):
        center_y = 38 + index * 25
        canvas.create_text(
            left, center_y, anchor="w", text=label,
            fill="#64748b", font=("Segoe UI", 8, "bold"),
        )
        canvas.create_rectangle(
            bar_left, center_y - 6, bar_right, center_y + 6,
            fill="#e2e8f0", outline="#e2e8f0",
        )
        if isinstance(value, (int, float)):
            end_x = bar_left + (bar_right - bar_left) * min(value / maximum, 1)
            canvas.create_rectangle(
                bar_left, center_y - 6, end_x, center_y + 6,
                fill=color, outline=color,
            )
            canvas.create_text(
                width - 18, center_y, anchor="e", text=f"{value:,}",
                fill="#172033", font=("Segoe UI", 9, "bold"),
            )
        elif value is not None:
            canvas.create_text(
                width - 18, center_y, anchor="e", text=value,
                fill="#94a3b8", font=("Segoe UI", 8),
            )

    for tick in range(0, maximum + 1, 1000):
        x = bar_left + (bar_right - bar_left) * tick / maximum
        canvas.create_line(x, 140, x, 144, fill="#94a3b8")
        canvas.create_text(
            x, 146, anchor="n", text=f"{tick:,}",
            fill="#94a3b8", font=("Segoe UI", 7),
        )


def change_height_unit(event=None):
    global previous_height_unit
    del event
    new_unit = height_unit_var.get()

    try:
        if previous_height_unit == "cm":
            cm_value = height_cm_var.get().strip()
            converted_cm = float(cm_value) if cm_value else None
        else:
            feet = feet_var.get().strip()
            inches = inches_var.get().strip()
            converted_cm = (
                (int(feet) * 12 + float(inches)) * 2.54
                if feet and inches else None
            )
        if converted_cm is not None:
            total_inches = converted_cm / 2.54
            whole_feet = int(total_inches // 12)
            remaining_inches = round(total_inches - whole_feet * 12, 1)
            if remaining_inches >= 12:
                whole_feet += 1
                remaining_inches = 0.0
    except ValueError:
        converted_cm = None

    if previous_height_unit == "cm":
        height_cm_var.set("")
        feet_var.set("")
        inches_var.set("")
        if converted_cm is not None:
            feet_var.set(str(whole_feet))
            inches_var.set(f"{remaining_inches:g}")
    else:
        feet_var.set("")
        inches_var.set("")
        height_cm_var.set("")
        if converted_cm is not None:
            height_cm_var.set(f"{converted_cm:.1f}")

    previous_height_unit = new_unit
    if new_unit == "cm":
        imperial_height_frame.grid_remove()
        metric_height_frame.grid()
        height_cm_entry.focus_set()
    else:
        metric_height_frame.grid_remove()
        imperial_height_frame.grid()
        feet_entry.focus_set()


def change_weight_unit(event=None):
    global previous_weight_unit
    del event
    new_unit = weight_unit_var.get()
    value = weight_var.get().strip()
    if value:
        try:
            numeric_value = float(value)
            if previous_weight_unit == "kg":
                weight_var.set(f"{numeric_value / 0.45359237:.1f}")
            else:
                weight_var.set(f"{numeric_value * 0.45359237:.1f}")
        except ValueError:
            weight_var.set("")
    previous_weight_unit = new_unit


def calculate():
    global teen_mode_active
    try:
        height = height_to_cm(
            height_unit_var.get(),
            height_cm_var.get().strip(),
            feet_var.get().strip(),
            inches_var.get().strip(),
        )
        weight = weight_to_kg(weight_unit_var.get(), weight_var.get().strip())
        age = int(age_var.get())
    except ValueError:
        messagebox.showerror(
            "Incomplete details",
            "Enter valid numbers for height, weight, and age.",
        )
        return

    if height_unit_var.get() == "ft + in":
        if int(feet_var.get()) < 0 or not 0 <= float(inches_var.get()) < 12:
            messagebox.showwarning(
                "Check height",
                "Feet must be non-negative and inches must be from 0 to less than 12.",
            )
            return
    if not 50 <= height <= 250:
        messagebox.showwarning("Check height", "Enter a height between 50 and 250 cm (or the equivalent).")
        return
    if not 20 <= weight <= 300:
        messagebox.showwarning("Check weight", "Enter a weight between 20 and 300 kg (or the equivalent).")
        return
    if not 10 <= age <= 100:
        messagebox.showwarning("Check age", "Enter an age between 10 and 100.")
        return
    if activity_var.get() not in activity_combo["values"]:
        messagebox.showwarning("Choose activity level", "Select your typical activity level.")
        return

    bmi = calculate_bmi(height, weight)
    bmi_value.set(f"{bmi:.1f}")
    chart_bmi.set(bmi)

    if age < 18:
        teen_mode_active = True
        fat_value.set("Not estimated")
        fitness_value.set("Age-specific chart")
        chart_fat.set("")
        maintenance = teen_maintenance_calories(
            height, weight, age, gender_var.get(), activity_var.get(),
        )
        calorie_values["Maintain"].set(f"{maintenance:,} kcal/day")
        calorie_chart_values["Maintain"].set(str(maintenance))
        for label in ("Weight loss", "Muscle gain", "Weight gain"):
            calorie_values[label].set("Clinician guidance")
            calorie_chart_values[label].set("Clinician guidance")
        guidance_text.set(
            "Teen maintenance is an approximate growth-related estimate. "
            "Weight-change targets aren't provided for teens. BMI category "
            "requires an age- and sex-specific growth chart; body fat isn't "
            "estimated here. Ask a healthcare professional for personal advice."
        )
    else:
        teen_mode_active = False
        fat = calculate_fat_percentage(bmi, age, gender_var.get())
        fat_value.set(f"{fat:.1f}%")
        fitness_value.set(fitness_level(bmi))
        chart_fat.set(fat)
        suggestions = calorie_suggestions(
            height, weight, age, gender_var.get(), activity_var.get(),
        )
        for label, variable in calorie_values.items():
            if bmi < 18.5 and label == "Weight loss":
                variable.set("Not advised")
                calorie_chart_values[label].set("Not advised")
            else:
                variable.set(f"{suggestions[label]:,} kcal/day")
                calorie_chart_values[label].set(str(suggestions[label]))
        guidance_text.set(
            "Starting estimates only: weight loss is about 10% below maintenance, "
            "muscle gain 5% above, and weight gain 10% above. For muscle gain, "
            "pair a modest surplus with progressive strength training."
        )

    redraw_charts()
    status_dot.configure(foreground="#22c55e")
    status_text.set("Analysis complete")


def reset():
    global previous_height_unit, previous_weight_unit, teen_mode_active
    height_unit_var.set("cm")
    weight_unit_var.set("kg")
    previous_height_unit = "cm"
    previous_weight_unit = "kg"
    height_cm_var.set("")
    feet_var.set("")
    inches_var.set("")
    weight_var.set("")
    age_var.set("")
    gender_var.set("Male")
    activity_var.set("Select activity level")
    teen_mode_active = False
    for variable in (bmi_value, fat_value, fitness_value):
        variable.set("--")
    chart_bmi.set("")
    chart_fat.set("")
    for variable in calorie_values.values():
        variable.set("--")
    for variable in calorie_chart_values.values():
        variable.set("")
    guidance_text.set(
        "Choose your activity level to see estimated daily calorie guides."
    )
    metric_height_frame.grid()
    imperial_height_frame.grid_remove()
    redraw_charts()
    status_dot.configure(foreground="#94a3b8")
    status_text.set("Ready for your details")
    height_cm_entry.focus_set()


def calculate_on_enter(event):
    del event
    calculate()


root = tk.Tk()
root.title("Fitness Tracker")
root.geometry("1080x900")
root.minsize(1000, 820)
root.configure(bg="#edf2f7")

style = ttk.Style()
style.theme_use("clam")

colors = {
    "navy": "#172554",
    "blue": "#2563eb",
    "blue_dark": "#1d4ed8",
    "surface": "#ffffff",
    "border": "#dbe4ef",
    "text": "#172033",
    "muted": "#64748b",
    "input": "#f8fafc",
}

style.configure("App.TFrame", background="#edf2f7")
style.configure("Header.TFrame", background=colors["navy"])
style.configure(
    "HeaderTitle.TLabel", background=colors["navy"], foreground="#ffffff",
    font=("Segoe UI", 17, "bold"),
)
style.configure(
    "HeaderSubtitle.TLabel", background=colors["navy"], foreground="#b8c7e8",
    font=("Segoe UI", 10),
)
style.configure("Card.TFrame", background=colors["surface"])
style.configure(
    "Section.TLabel", background=colors["surface"], foreground=colors["text"],
    font=("Segoe UI", 12, "bold"),
)
style.configure(
    "Field.TLabel", background=colors["surface"], foreground=colors["muted"],
    font=("Segoe UI", 9, "bold"),
)
style.configure(
    "Result.TLabel", background=colors["surface"], foreground=colors["muted"],
    font=("Segoe UI", 9, "bold"),
)
style.configure(
    "Value.TLabel", background=colors["surface"], foreground=colors["text"],
    font=("Segoe UI", 16, "bold"),
)
style.configure(
    "Status.TLabel", background=colors["surface"], foreground=colors["muted"],
    font=("Segoe UI", 9),
)
style.configure(
    "Primary.TButton", background=colors["blue"], foreground="#ffffff",
    font=("Segoe UI", 11, "bold"), borderwidth=0, padding=(14, 10),
)
style.map(
    "Primary.TButton",
    background=[("active", colors["blue_dark"]), ("pressed", "#1e40af")],
)
style.configure(
    "Secondary.TButton", background="#eef2f7", foreground=colors["text"],
    font=("Segoe UI", 11, "bold"), borderwidth=0, padding=(14, 10),
)
style.map("Secondary.TButton", background=[("active", "#e2e8f0")])

header = ttk.Frame(root, style="Header.TFrame", padding=(28, 18))
header.pack(fill="x")
ttk.Label(header, text="Fitness Tracker", style="HeaderTitle.TLabel").pack(anchor="w")
ttk.Label(
    header, text="Health metrics at a glance", style="HeaderSubtitle.TLabel",
).pack(anchor="w", pady=(2, 0))

content = ttk.Frame(root, style="App.TFrame", padding=24)
content.pack(fill="both", expand=True)
content.columnconfigure(0, weight=2)
content.columnconfigure(1, weight=3)

left_card = ttk.Frame(content, style="Card.TFrame", padding=22)
left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
right_card = ttk.Frame(content, style="Card.TFrame", padding=22)
right_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
left_card.columnconfigure(0, weight=1)
right_card.columnconfigure(0, weight=1)
right_card.columnconfigure(1, weight=1)

ttk.Label(
    left_card, text="Personal details", style="Section.TLabel",
).grid(row=0, column=0, sticky="w", pady=(0, 14))

height_unit_var = tk.StringVar(value="cm")
weight_unit_var = tk.StringVar(value="kg")
previous_height_unit = "cm"
previous_weight_unit = "kg"
height_cm_var = tk.StringVar()
feet_var = tk.StringVar()
inches_var = tk.StringVar()
weight_var = tk.StringVar()
age_var = tk.StringVar()
gender_var = tk.StringVar(value="Male")
activity_var = tk.StringVar(value="Select activity level")
teen_mode_active = False

ttk.Label(left_card, text="HEIGHT", style="Field.TLabel").grid(
    row=1, column=0, sticky="w", pady=(0, 5),
)
height_unit_combo = ttk.Combobox(
    left_card, textvariable=height_unit_var, values=["cm", "ft + in"],
    state="readonly", width=10,
)
height_unit_combo.grid(row=2, column=0, sticky="w", pady=(0, 6))
height_unit_combo.bind("<<ComboboxSelected>>", change_height_unit)

metric_height_frame = tk.Frame(
    left_card, bg=colors["input"], highlightthickness=1,
    highlightbackground=colors["border"], highlightcolor=colors["blue"],
)
metric_height_frame.grid(row=3, column=0, sticky="ew", pady=(0, 12))
height_cm_entry = tk.Entry(
    metric_height_frame, textvariable=height_cm_var, bd=0, relief="flat",
    bg=colors["input"], fg=colors["text"], font=("Segoe UI", 11),
)
height_cm_entry.pack(side="left", fill="x", expand=True, padx=(10, 4), pady=9)
tk.Label(
    metric_height_frame, text="cm", bg=colors["input"], fg=colors["muted"],
    font=("Segoe UI", 9, "bold"),
).pack(side="right", padx=(4, 10))

imperial_height_frame = ttk.Frame(left_card)
imperial_height_frame.grid(row=3, column=0, sticky="ew", pady=(0, 12))
imperial_height_frame.grid_remove()
imperial_height_frame.columnconfigure(0, weight=1)
imperial_height_frame.columnconfigure(1, weight=1)
feet_frame = tk.Frame(
    imperial_height_frame, bg=colors["input"], highlightthickness=1,
    highlightbackground=colors["border"], highlightcolor=colors["blue"],
)
feet_frame.grid(row=0, column=0, sticky="ew", padx=(0, 5))
feet_entry = tk.Entry(
    feet_frame, textvariable=feet_var, bd=0, relief="flat",
    bg=colors["input"], fg=colors["text"], font=("Segoe UI", 11),
)
feet_entry.pack(side="left", fill="x", expand=True, padx=(10, 4), pady=9)
tk.Label(
    feet_frame, text="ft", bg=colors["input"], fg=colors["muted"],
    font=("Segoe UI", 9, "bold"),
).pack(side="right", padx=(4, 10))
inches_frame = tk.Frame(
    imperial_height_frame, bg=colors["input"], highlightthickness=1,
    highlightbackground=colors["border"], highlightcolor=colors["blue"],
)
inches_frame.grid(row=0, column=1, sticky="ew", padx=(5, 0))
inches_entry = tk.Entry(
    inches_frame, textvariable=inches_var, bd=0, relief="flat",
    bg=colors["input"], fg=colors["text"], font=("Segoe UI", 11),
)
inches_entry.pack(side="left", fill="x", expand=True, padx=(10, 4), pady=9)
tk.Label(
    inches_frame, text="in", bg=colors["input"], fg=colors["muted"],
    font=("Segoe UI", 9, "bold"),
).pack(side="right", padx=(4, 10))

ttk.Label(left_card, text="WEIGHT", style="Field.TLabel").grid(
    row=4, column=0, sticky="w", pady=(0, 5),
)
weight_frame = tk.Frame(
    left_card, bg=colors["input"], highlightthickness=1,
    highlightbackground=colors["border"], highlightcolor=colors["blue"],
)
weight_frame.grid(row=5, column=0, sticky="ew", pady=(0, 12))
tk.Entry(
    weight_frame, textvariable=weight_var, bd=0, relief="flat",
    bg=colors["input"], fg=colors["text"], font=("Segoe UI", 11),
).pack(side="left", fill="x", expand=True, padx=(10, 4), pady=9)
weight_unit_combo = ttk.Combobox(
    weight_frame, textvariable=weight_unit_var, values=["kg", "lb"],
    state="readonly", width=5,
)
weight_unit_combo.pack(side="right", padx=(4, 8), pady=5)
weight_unit_combo.bind("<<ComboboxSelected>>", change_weight_unit)

ttk.Label(left_card, text="AGE", style="Field.TLabel").grid(
    row=6, column=0, sticky="w", pady=(0, 5),
)
age_entry = tk.Entry(
    left_card, textvariable=age_var, bd=0, relief="flat",
    bg=colors["input"], fg=colors["text"], font=("Segoe UI", 11),
    highlightthickness=1, highlightbackground=colors["border"],
    highlightcolor=colors["blue"],
)
age_entry.grid(row=7, column=0, sticky="ew", pady=(0, 12), ipady=9, padx=1)

ttk.Label(left_card, text="SEX FOR ESTIMATE", style="Field.TLabel").grid(
    row=8, column=0, sticky="w", pady=(0, 5),
)
gender_combo = ttk.Combobox(
    left_card, textvariable=gender_var, values=["Male", "Female"],
    state="readonly", font=("Segoe UI", 11),
)
gender_combo.grid(row=9, column=0, sticky="ew", pady=(0, 12), ipady=6)

ttk.Label(left_card, text="ACTIVITY LEVEL", style="Field.TLabel").grid(
    row=10, column=0, sticky="w", pady=(0, 5),
)
activity_combo = ttk.Combobox(
    left_card,
    textvariable=activity_var,
    values=[
        "Sedentary (little/no exercise)",
        "Low active (light activity)",
        "Active (moderate activity)",
        "Very active (high activity)",
    ],
    state="readonly",
    font=("Segoe UI", 10),
)
activity_combo.grid(row=11, column=0, sticky="ew", pady=(0, 12), ipady=6)

button_row = ttk.Frame(left_card, style="Card.TFrame")
button_row.grid(row=12, column=0, sticky="ew", pady=(18, 0))
button_row.columnconfigure(0, weight=3)
button_row.columnconfigure(1, weight=1)
ttk.Button(
    button_row, text="Calculate", style="Primary.TButton", command=calculate,
).grid(row=0, column=0, sticky="ew", padx=(0, 8))
ttk.Button(
    button_row, text="Reset", style="Secondary.TButton", command=reset,
).grid(row=0, column=1, sticky="ew")

ttk.Label(right_card, text="Your results", style="Section.TLabel").grid(
    row=0, column=0, sticky="w", pady=(0, 12),
)

bmi_value = tk.StringVar(value="--")
fat_value = tk.StringVar(value="--")
fitness_value = tk.StringVar(value="--")
chart_bmi = tk.StringVar(value="")
chart_fat = tk.StringVar(value="")
calorie_values = {
    label: tk.StringVar(value="--")
    for label in ("Maintain", "Weight loss", "Muscle gain", "Weight gain")
}
calorie_chart_values = {
    label: tk.StringVar(value="")
    for label in ("Maintain", "Weight loss", "Muscle gain", "Weight gain")
}
guidance_text = tk.StringVar(
    value="Choose your activity level to see estimated daily calorie guides."
)

result_data = [
    ("BMI", bmi_value),
    ("BODY FAT", fat_value),
    ("FITNESS LEVEL", fitness_value),
]
for index, (label_text, variable) in enumerate(result_data):
    result = tk.Frame(
        right_card, bg="#f8fafc", highlightthickness=1,
        highlightbackground=colors["border"],
    )
    row, column = 1 + index // 2, index % 2
    result.grid(
        row=row, column=column, sticky="ew",
        padx=(0, 6) if column == 0 else (6, 0),
        columnspan=2 if index == 2 else 1,
        pady=(0, 10),
    )
    ttk.Label(
        result, text=label_text, style="Result.TLabel", background="#f8fafc",
    ).pack(anchor="w", padx=12, pady=(8, 1))
    ttk.Label(
        result, textvariable=variable, style="Value.TLabel", background="#f8fafc",
    ).pack(anchor="w", padx=12, pady=(0, 8))

ttk.Label(right_card, text="Daily calorie guide", style="Section.TLabel").grid(
    row=3, column=0, columnspan=2, sticky="w", pady=(5, 6),
)

for index, (label, variable) in enumerate(calorie_values.items()):
    result = tk.Frame(
        right_card, bg="#f8fafc", highlightthickness=1,
        highlightbackground=colors["border"],
    )
    row, column = 4 + index // 2, index % 2
    result.grid(
        row=row, column=column, sticky="ew",
        padx=(0, 6) if column == 0 else (6, 0),
        pady=(0, 8),
    )
    ttk.Label(
        result, text=label.upper(), style="Result.TLabel", background="#f8fafc",
    ).pack(anchor="w", padx=12, pady=(7, 1))
    ttk.Label(
        result, textvariable=variable, style="Value.TLabel", background="#f8fafc",
    ).pack(anchor="w", padx=12, pady=(0, 7))

ttk.Label(right_card, text="Visual overview", style="Section.TLabel").grid(
    row=6, column=0, columnspan=2, sticky="w", pady=(5, 4),
)
chart_bmi_canvas = tk.Canvas(
    right_card, height=84, bg=colors["surface"], highlightthickness=0,
)
chart_bmi_canvas.grid(row=7, column=0, columnspan=2, sticky="ew")
chart_fat_canvas = tk.Canvas(
    right_card, height=84, bg=colors["surface"], highlightthickness=0,
)
chart_fat_canvas.grid(row=8, column=0, columnspan=2, sticky="ew")
chart_calorie_canvas = tk.Canvas(
    right_card, height=160, bg=colors["surface"], highlightthickness=0,
)
chart_calorie_canvas.grid(row=9, column=0, columnspan=2, sticky="ew")
guidance_label = ttk.Label(
    right_card,
    textvariable=guidance_text,
    style="Status.TLabel",
    wraplength=500,
    justify="left",
)
guidance_label.grid(row=10, column=0, columnspan=2, sticky="w", pady=(8, 0))

status_text = tk.StringVar(value="Ready for your details")
status_row = ttk.Frame(right_card, style="Card.TFrame")
status_row.grid(row=11, column=0, columnspan=2, sticky="ew", pady=(7, 0))
status_dot = tk.Label(
    status_row, text="\u25cf", bg=colors["surface"], fg="#94a3b8",
    font=("Segoe UI", 10),
)
status_dot.pack(side="left", padx=(0, 5))
ttk.Label(status_row, textvariable=status_text, style="Status.TLabel").pack(
    side="left",
)

root.bind("<Return>", calculate_on_enter)
for canvas in (chart_bmi_canvas, chart_fat_canvas, chart_calorie_canvas):
    canvas.bind("<Configure>", redraw_charts)
redraw_charts()
height_cm_entry.focus_set()
root.mainloop()
