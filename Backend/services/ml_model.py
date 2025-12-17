from sklearn.linear_model import LogisticRegression
import numpy as np

# Mock historical data: [credit_score, loan_amount], 1=approved, 0=rejected
X = np.array([[650, 50000], [720, 20000], [780, 15000], [690, 10000]])
y = np.array([0, 1, 1, 0])

model = LogisticRegression()
model.fit(X, y)

def predict_approval(score, amount):
    pred = model.predict([[score, amount]])
    return "APPROVED" if pred[0]==1 else "REJECTED"
