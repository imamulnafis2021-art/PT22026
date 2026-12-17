from flask import Flask, render_template, request
import joblib
import numpy as np

app = Flask(__name__)

model = joblib.load("model.pkl")


@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None
    error = None

    if request.method == "POST":
        try:
            study_hours = float(request.form["study_hours"])
            attendance = float(request.form["attendance"])
            previous_score = float(request.form["previous_score"])

            if not (0 <= study_hours <= 24):
                raise ValueError("Study hours must be between 0 and 24.")

            if not (0 <= attendance <= 100):
                raise ValueError("Attendance must be between 0 and 100.")

            if not (0 <= previous_score <= 100):
                raise ValueError("Previous score must be between 0 and 100.")

            features = np.array([[
                study_hours,
                attendance,
                previous_score
            ]])

            result = model.predict(features)[0]
            prediction = round(float(np.clip(result, 0, 100)), 2)

        except ValueError as e:
            error = str(e)

    return render_template(
        "index.html",
        prediction=prediction,
        error=error
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
