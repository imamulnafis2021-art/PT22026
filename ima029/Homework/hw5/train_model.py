import numpy as np
import joblib
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

# Generate sample student performance data
np.random.seed(42)

number_of_students = 1000

study_hours = np.random.uniform(0, 10, number_of_students)
attendance = np.random.uniform(40, 100, number_of_students)
previous_score = np.random.uniform(20, 100, number_of_students)

# Generate scores using a sample relationship
exam_score = (
    3.5 * study_hours
    + 0.25 * attendance
    + 0.45 * previous_score
    + np.random.normal(0, 5, number_of_students)
)

exam_score = np.clip(exam_score, 0, 100)

X = np.column_stack((study_hours, attendance, previous_score))
y = exam_score

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = LinearRegression()
model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("Model training completed!")
print("Mean Absolute Error:", round(mean_absolute_error(y_test, predictions), 2))
print("R2 Score:", round(r2_score(y_test, predictions), 3))

# Save the trained model
joblib.dump(model, "model.pkl")

print("Trained model saved as model.pkl")
