import pandas as pd
from sklearn.linear_model import LinearRegression
import pickle

# Sample training data
data = {
    "day": [1, 2, 3, 4, 5, 6, 7],
    "bookings": [20, 25, 30, 35, 80, 95, 70]
}

df = pd.DataFrame(data)

X = df[["day"]]
y = df["bookings"]

model = LinearRegression()
model.fit(X, y)

# Save model
with open("Backendmodel/demand_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model trained and saved successfully!")



