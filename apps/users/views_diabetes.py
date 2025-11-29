from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.http import JsonResponse
import numpy as np
import joblib
import os
import sys

# Add the ml-backend directory to Python path to load the model
ml_backend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'ml-backend')
if ml_backend_path not in sys.path:
    sys.path.append(ml_backend_path)

class DiabetesPredictionView(APIView):
    """
    Django view for diabetes prediction using the ML model
    Replaces the FastAPI endpoint to run everything on one port
    """
    permission_classes = [AllowAny]
    
    def __init__(self):
        super().__init__()
        self.model = None
        self.scaler = None
        self.load_model()
    
    def load_model(self):
        """Load the ML model and scaler"""
        try:
            # Load model
            model_path = os.path.join(ml_backend_path, 'diabetes_model.pkl')
            self.model = joblib.load(model_path)
            print("✅ Diabetes model loaded successfully")
            
            # Try to load scaler
            scaler_path = os.path.join(ml_backend_path, 'scaler.pkl')
            try:
                self.scaler = joblib.load(scaler_path)
                print("✅ Scaler loaded successfully")
            except FileNotFoundError:
                print("⚠️ Scaler not found, creating accurate normalizer")
                # Create a scaler based on actual PIMA dataset statistics
                from sklearn.preprocessing import StandardScaler
                
                # PIMA dataset actual statistics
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
                
                self.scaler = StandardScaler()
                self.scaler.fit(sample_data)
                print("✅ Accurate scaler created based on PIMA dataset statistics")
                
        except FileNotFoundError:
            print("❌ Diabetes model not found!")
            self.model = None
    
    def post(self, request):
        """
        Handle diabetes prediction request
        Expected payload:
        {
            "pregnancies": float,
            "glucose": float,
            "bloodpressure": float,
            "skinthickness": float,
            "insulin": float,
            "bmi": float,
            "dpf": float,
            "age": float
        }
        """
        if not self.model:
            return Response({
                "prediction": 0,
                "probability": 0.0,
                "message": "Model not available"
            }, status=500)
        
        try:
            # Debug: Log received data
            print("=== DJANGO DIABETES API DEBUGGING ===")
            print("Received data:", request.data)
            
            # Extract features from request
            features = np.array([[
                float(request.data.get('pregnancies', 0)),
                float(request.data.get('glucose', 0)),
                float(request.data.get('bloodpressure', 0)),
                float(request.data.get('skinthickness', 0)),
                float(request.data.get('insulin', 0)),
                float(request.data.get('bmi', 0)),
                float(request.data.get('dpf', 0)),
                float(request.data.get('age', 0))
            ]])
            
            print("Input array shape:", features.shape)
            print("Input array:", features)

            # Scale features if scaler is available
            if self.scaler:
                features_scaled = self.scaler.transform(features)
                print("Using scaler - scaled data:", features_scaled)
            else:
                features_scaled = features
                print("No scaler - using raw features")

            # Make prediction
            prediction = self.model.predict(features_scaled)[0]
            print("Raw prediction:", prediction)
            
            # Get probability if model supports it
            if hasattr(self.model, 'predict_proba'):
                probability = self.model.predict_proba(features_scaled)[0][1]
                print("Raw probability:", probability)
            else:
                probability = 0.8 if prediction == 1 else 0.2
                print("Model doesn't have predict_proba, using default probability:", probability)

            # Convert to proper types
            prediction_int = int(prediction)
            probability_percent = round(float(probability) * 100, 2)
            
            print("Final prediction:", prediction_int)
            print("Final probability (%):", probability_percent)
            
            result = {
                "prediction": prediction_int,
                "probability": probability_percent,
                "message": "Prediction successful"
            }
            
            print("Returning result:", result)
            print("=== END DJANGO DIABETES API DEBUGGING ===")
            
            return Response(result)
            
        except Exception as e:
            print("=== DJANGO DIABETES API ERROR ===")
            print("Error during prediction:", str(e))
            print("Error type:", type(e))
            import traceback
            print("Full traceback:", traceback.format_exc())
            print("=== END DJANGO DIABETES API ERROR ===")
            
            return Response({
                "prediction": 0,
                "probability": 0.0,
                "message": f"Error during prediction: {str(e)}"
            }, status=500)
    
    def get(self, request):
        """Health check endpoint"""
        return Response({
            "status": "healthy",
            "model_loaded": self.model is not None,
            "service": "Django Diabetes Prediction API"
        })
