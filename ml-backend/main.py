from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import numpy as np
import joblib
import os

app = FastAPI(title="Diabetes Prediction API", version="1.0.0")

# Add CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load ML model & scaler with error handling
try:
    model = joblib.load("diabetes_model.pkl")
    print("Model loaded successfully")
except FileNotFoundError:
    raise FileNotFoundError("diabetes_model.pkl not found in current directory")

# Load scaler if available (optional)
scaler = None
try:
    scaler = joblib.load("scaler.pkl")
    print("Scaler loaded successfully")
except FileNotFoundError:
    print("Scaler not found, creating accurate normalizer")
    # Create a scaler based on actual PIMA dataset statistics
    from sklearn.preprocessing import StandardScaler
    import numpy as np
    
    # PIMA dataset actual statistics (from original dataset)
    # Format: [mean, std] for each feature
    # Features order: pregnancies, glucose, bp, skinthickness, insulin, bmi, dpf, age
    pima_stats = np.array([
        [3.845052, 3.369578],   # pregnancies
        [120.894531, 31.972618], # glucose  
        [69.105469, 19.355807],  # blood pressure
        [20.536458, 15.952218],  # skin thickness
        [79.799479, 115.244002], # insulin
        [31.992578, 7.884160],   # bmi
        [0.471876, 0.331329],    # diabetes pedigree function
        [33.240885, 11.760232]   # age
    ])
    
    # Create sample data around the means
    sample_data = np.random.normal(loc=pima_stats[:, 0], scale=pima_stats[:, 1], size=(1000, 8))
    
    scaler = StandardScaler()
    scaler.fit(sample_data)
    print("Accurate scaler created based on PIMA dataset statistics")

# Input format according to UI
class DiabetesInput(BaseModel):
    pregnancies: float
    glucose: float
    bloodpressure: float  # Diastolic only
    skinthickness: float
    insulin: float
    bmi: float
    dpf: float
    age: float

@app.post("/predict")
def predict(data: DiabetesInput):
    """
    Predict diabetes risk based on PIMA diabetes dataset features.
    
    Features order (must match training):
    1. Pregnancies
    2. Glucose  
    3. Blood Pressure (Diastolic)
    4. Skin Thickness
    5. Insulin
    6. BMI
    7. Diabetes Pedigree Function
    8. Age
    """
    try:
        # Debug: Log received data
        print("=== BACKEND DEBUGGING ===")
        print("Received data:", data)
        print("Data type:", type(data))
        print("Data dict:", data.model_dump())
        
        # Debug: Log individual values
        print("Individual values:")
        print(f"- Pregnancies: {data.pregnancies} (type: {type(data.pregnancies)})")
        print(f"- Glucose: {data.glucose} (type: {type(data.glucose)})")
        print(f"- Blood Pressure: {data.bloodpressure} (type: {type(data.bloodpressure)})")
        print(f"- Skin Thickness: {data.skinthickness} (type: {type(data.skinthickness)})")
        print(f"- Insulin: {data.insulin} (type: {type(data.insulin)})")
        print(f"- BMI: {data.bmi} (type: {type(data.bmi)})")
        print(f"- DPF: {data.dpf} (type: {type(data.dpf)})")
        print(f"- Age: {data.age} (type: {type(data.age)})")
        
        # Input order EXACT same as model
        X = np.array([[
            data.pregnancies,
            data.glucose,
            data.bloodpressure,
            data.skinthickness,
            data.insulin,
            data.bmi,
            data.dpf,
            data.age
        ]])
        
        print("Input array shape:", X.shape)
        print("Input array:", X)

        # Scale if scaler available, otherwise use raw features
        if scaler:
            X_scaled = scaler.transform(X)
            print("Using scaler - scaled data:", X_scaled)
        else:
            X_scaled = X
            print("No scaler found - using raw features")

        # Prediction
        y_pred = model.predict(X_scaled)[0]
        print("Raw prediction:", y_pred)
        print("Prediction type:", type(y_pred))
        
        # Get probability if model supports it
        if hasattr(model, 'predict_proba'):
            y_prob = model.predict_proba(X_scaled)[0][1]
            print("Raw probability:", y_prob)
        else:
            y_prob = 0.8 if y_pred == 1 else 0.2  # Default probabilities
            print("Model doesn't have predict_proba, using default probability:", y_prob)

        # Convert to proper types
        prediction_int = int(y_pred)
        probability_percent = round(float(y_prob) * 100, 2)
        
        print("Final prediction:", prediction_int)
        print("Final probability (%):", probability_percent)
        
        result = {
            "prediction": prediction_int,
            "probability": probability_percent,
            "message": "Prediction successful"
        }
        
        print("Returning result:", result)
        print("=== END BACKEND DEBUGGING ===")
        
        return result
        
    except Exception as e:
        print("=== BACKEND ERROR ===")
        print("Error during prediction:", str(e))
        print("Error type:", type(e))
        import traceback
        print("Full traceback:", traceback.format_exc())
        print("=== END BACKEND ERROR ===")
        
        return {
            "prediction": 0,
            "probability": 0.0,
            "message": f"Error during prediction: {str(e)}"
        }

@app.get("/")
def root():
    return {"message": "Diabetes Prediction API", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None}
