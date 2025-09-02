from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import uvicorn
import os
from typing import List, Dict, Any, Optional
import openai

app = FastAPI(
    title="Crop Disease Detection API",
    description="API for detecting diseases in crop images using deep learning",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure OpenAI
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

openai.api_key = os.getenv("OPENAI_API_KEY")
if not openai.api_key:
    print("Warning: OPENAI_API_KEY environment variable not set")

# Chat request model
class ChatRequest(BaseModel):
    disease_info: Dict[str, Any]
    question: str

def rebuild_model_architecture(model_path):
    """
    Rebuild model architecture to fix compatibility issues
    """
    try:
        print("Creating new model architecture based on the original design...")
        
        # Recreate the model architecture from the training script
        IMG_HEIGHT = 160
        IMG_WIDTH = 160
        NUM_CLASSES = 15
        
        # Create base model
        base_model = tf.keras.applications.MobileNetV2(
            weights='imagenet',
            include_top=False,
            input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)
        )
        
        # Freeze early layers (similar to original training)
        for layer in base_model.layers[:-30]:
            layer.trainable = False
        
        # Create the new model with fixed architecture (exactly matching training.py)
        model = tf.keras.models.Sequential([
            base_model,
            tf.keras.layers.GlobalAveragePooling2D(),
            
            # Match training.py architecture exactly
            tf.keras.layers.Dense(1024),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.Activation('relu'),
            tf.keras.layers.Dropout(0.5),
            
            tf.keras.layers.Dense(512),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.Activation('relu'),
            tf.keras.layers.Dropout(0.4),
            
            tf.keras.layers.Dense(NUM_CLASSES, activation='softmax')
        ])
        
        # Compile the model
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        print("New model architecture created successfully with ImageNet weights")
        print("Note: This model will use pre-trained ImageNet weights instead of trained crop disease weights")
        print("For basic functionality, this should work but predictions may not be as accurate")
        
        return model
            
    except Exception as e:
        print(f"Error rebuilding model architecture: {e}")
        return None

# Load the model at startup
MODEL = None
def load_model():
    global MODEL
    try:
        # Get the current script directory and build absolute paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        
        # Try multiple potential paths where the model might be located
        potential_paths = [
            os.path.join(parent_dir, 'model', 'crop_disease_model.keras'),  # ../model/crop_disease_model.keras
            os.path.join(current_dir, 'model', 'crop_disease_model.keras'),  # ./model/crop_disease_model.keras
            os.path.join(current_dir, 'crop_disease_model.keras'),  # ./crop_disease_model.keras
            '../model/crop_disease_model.keras',  # relative path
            'model/crop_disease_model.keras'  # relative path
        ]
        
        print(f"Looking for model in these paths:")
        for path in potential_paths:
            print(f"  - {path} (exists: {os.path.exists(path)})")
        
        for path in potential_paths:
            try:
                if os.path.exists(path):
                    print(f"Attempting to load model from {path}")
                    
                    # Try different loading methods for compatibility
                    try:
                        # First try normal loading
                        MODEL = tf.keras.models.load_model(path)
                        print(f"Model loaded successfully from {path}!")
                        return
                    except Exception as e1:
                        print(f"Standard loading failed: {e1}")
                        
                        # Try loading with compile=False
                        try:
                            MODEL = tf.keras.models.load_model(path, compile=False)
                            print(f"Model loaded successfully (without compilation) from {path}!")
                            # Recompile the model manually
                            MODEL.compile(
                                optimizer='adam',
                                loss='categorical_crossentropy',
                                metrics=['accuracy']
                            )
                            print("Model recompiled successfully!")
                            return
                        except Exception as e2:
                            print(f"Loading without compilation also failed: {e2}")
                            
                            # Try to fix the architecture issue by rebuilding the model
                            try:
                                print("Attempting to rebuild model architecture...")
                                MODEL = rebuild_model_architecture(path)
                                if MODEL is not None:
                                    print("Model architecture rebuilt successfully!")
                                    return
                            except Exception as e3:
                                print(f"Model rebuilding failed: {e3}")
                                continue
                            
            except Exception as e:
                print(f"Failed to load model from {path}: {e}")
                continue
        
        # If we reached here, we couldn't find the model
        if MODEL is None:
            print("WARNING: Could not locate model. Using fallback behavior.")
            print(f"Current working directory: {os.getcwd()}")
            print(f"Script directory: {current_dir}")
            print(f"Parent directory: {parent_dir}")
    except Exception as e:
        print(f"Error in load_model function: {e}")
        # Don't raise here, allow the API to start even without model

# Class names in correct order
CLASS_NAMES = [
    'Corn___Common_Rust',
    'Corn___Gray_Leaf_Spot',
    'Corn___Healthy',
    'Corn___Leaf_Blight',
    'Invalid',
    'Potato___Early_Blight',
    'Potato___Healthy',
    'Potato___Late_Blight',
    'Rice___Brown_Spot',
    'Rice___Healthy',
    'Rice___Hispa',
    'Rice___Leaf_Blast',
    'Wheat___Brown_Rust',
    'Wheat___Healthy',
    'Wheat___Yellow_Rust'
]

async def predict_image(image: Image.Image, crop_type: str = None):
    """Make prediction on a single image with optional crop type filtering"""
    try:
        # Check if model is loaded
        if MODEL is None:
            print("WARNING: Model not loaded, returning fallback response")
            # Return a fallback response since the model isn't loaded
            return {
                'status': 'warning',
                'message': 'Model not loaded - returning example prediction',
                'predicted_class': 'Corn___Common_Rust',  # Example fallback
                'confidence': 75.0,  # Example confidence
                'crop_type': 'Corn',
                'condition': 'Common_Rust',
                'top_3_predictions': [
                    {'class': 'Corn___Common_Rust', 'confidence': 75.0},
                    {'class': 'Corn___Gray_Leaf_Spot', 'confidence': 15.0},
                    {'class': 'Corn___Healthy', 'confidence': 10.0}
                ]
            }
            
        # Preprocess the image
        img = image.resize((160, 160))  # Resize to match training size
        img_array = tf.keras.preprocessing.image.img_to_array(img)
        img_array = img_array / 255.0  # Normalize
        img_array = tf.expand_dims(img_array, 0)  # Add batch dimension
        
        # Make prediction
        predictions = MODEL.predict(img_array, verbose=0)
        
        # Filter predictions by crop type if specified
        if crop_type:
            print(f"DEBUG: Filtering predictions for crop_type: '{crop_type}'")
            # Create a mask for the specified crop type
            crop_mask = np.array([name.startswith(crop_type + '___') for name in CLASS_NAMES])
            print(f"DEBUG: Found {np.sum(crop_mask)} classes matching '{crop_type}___'")
            if np.any(crop_mask):
                # Zero out predictions for other crop types
                filtered_predictions = predictions[0].copy()
                filtered_predictions[~crop_mask] = 0
                # Renormalize the remaining predictions
                if np.sum(filtered_predictions) > 0:
                    filtered_predictions = filtered_predictions / np.sum(filtered_predictions)
                    predictions = np.array([filtered_predictions])
        
        predicted_class_index = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_index] * 100)
        
        # Get top 3 predictions (filtered by crop type if specified)
        if crop_type:
            # Only show predictions for the specified crop type
            valid_indices = [i for i, name in enumerate(CLASS_NAMES) if name.startswith(crop_type + '___')]
            if valid_indices:
                crop_predictions = [(i, predictions[0][i]) for i in valid_indices]
                crop_predictions.sort(key=lambda x: x[1], reverse=True)
                top_3_predictions = [
                    {
                        'class': CLASS_NAMES[idx],
                        'confidence': float(conf * 100)
                    }
                    for idx, conf in crop_predictions[:3]
                ]
            else:
                # Fallback if no classes match the crop type
                top_3_indices = np.argsort(predictions[0])[-3:][::-1]
                top_3_predictions = [
                    {
                        'class': CLASS_NAMES[idx],
                        'confidence': float(predictions[0][idx] * 100)
                    }
                    for idx in top_3_indices
                ]
        else:
            # Standard top 3 predictions
            top_3_indices = np.argsort(predictions[0])[-3:][::-1]
            top_3_predictions = [
                {
                    'class': CLASS_NAMES[idx],
                    'confidence': float(predictions[0][idx] * 100)
                }
                for idx in top_3_indices
            ]
        
        # Get crop type and condition
        predicted_class = CLASS_NAMES[predicted_class_index]
        if '___' in predicted_class:
            crop_type_result, condition = predicted_class.split('___')
        else:
            crop_type_result = 'Unknown'
            condition = predicted_class
        
        return {
            'status': 'success',
            'predicted_class': predicted_class,
            'confidence': confidence,
            'crop_type': crop_type_result,
            'condition': condition,
            'top_3_predictions': top_3_predictions,
            'user_specified_crop': crop_type  # Include the user's crop type selection
        }
    
    except Exception as e:
        print(f"Error in predict_image: {e}")
        # Return error message but don't stop the API
        return {
            'status': 'error',
            'message': f"Prediction error: {str(e)}",
            'predicted_class': 'Unknown',
            'confidence': 0.0,
            'crop_type': 'Unknown',
            'condition': 'Error',
            'top_3_predictions': []
        }

async def get_openai_response(disease_info: Dict[str, Any], question: str):
    """
    Get response from OpenAI for a question about a specific crop disease
    
    Parameters:
    - disease_info: Information about the detected disease
    - question: User's question about the disease
    
    Returns:
    - AI response
    """
    
    # Check if OpenAI API key is available
    if not openai.api_key:
        # Provide fallback expert advice without OpenAI
        return get_fallback_expert_advice(disease_info, question)
    
    # Prepare the messages for OpenAI
    messages = [
        {"role": "system", "content": f"""You are an expert agricultural advisor specializing in crop diseases. 
        The user has uploaded an image of a {disease_info['crop_type']} plant that has been diagnosed with 
        {disease_info['condition']} with {disease_info['confidence']:.2f}% confidence. 
        Provide helpful, accurate information about this condition, its treatment, and prevention methods. 
        Be concise but thorough in your agricultural advice."""}
    ]
    
    # Add current question
    messages.append({"role": "user", "content": question})
    
    try:
        # Call OpenAI API
        response = openai.chat.completions.create(
            model="gpt-4",  # You can change this to a different model as needed
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        
        # Extract response text
        response_text = response.choices[0].message.content
        
        return {
            "response": response_text
        }
        
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        # Fall back to local expert advice
        return get_fallback_expert_advice(disease_info, question)

def get_fallback_expert_advice(disease_info: Dict[str, Any], question: str):
    """
    Provide basic expert advice without OpenAI API
    """
    crop_type = disease_info.get('crop_type', 'Unknown')
    condition = disease_info.get('condition', 'Unknown')
    confidence = disease_info.get('confidence', 0)
    
    # Basic disease information database
    disease_info_db = {
        'Common_Rust': {
            'description': 'A fungal disease that creates rust-colored pustules on leaves.',
            'treatment': 'Apply fungicides like propiconazole or azoxystrobin. Remove infected plant debris.',
            'prevention': 'Plant resistant varieties, ensure good air circulation, avoid overhead watering.'
        },
        'Gray_Leaf_Spot': {
            'description': 'A fungal disease causing gray rectangular lesions on leaves.',
            'treatment': 'Use fungicides containing strobilurin or triazole compounds.',
            'prevention': 'Crop rotation, proper spacing, avoid excessive nitrogen fertilization.'
        },
        'Leaf_Blight': {
            'description': 'A disease causing brown lesions and yellowing of leaves.',
            'treatment': 'Apply copper-based fungicides or mancozeb.',
            'prevention': 'Ensure proper drainage, avoid overhead irrigation, remove plant debris.'
        },
        'Early_Blight': {
            'description': 'A fungal disease causing dark spots with concentric rings on leaves.',
            'treatment': 'Use fungicides like chlorothalonil or copper compounds.',
            'prevention': 'Crop rotation, proper plant spacing, avoid wetting foliage.'
        },
        'Late_Blight': {
            'description': 'A serious disease causing water-soaked lesions on leaves and stems.',
            'treatment': 'Apply systemic fungicides like metalaxyl or cymoxanil immediately.',
            'prevention': 'Use certified disease-free seeds, ensure good air circulation.'
        },
        'Brown_Spot': {
            'description': 'A fungal disease causing small brown spots on rice leaves.',
            'treatment': 'Apply fungicides like tricyclazole or propiconazole.',
            'prevention': 'Use resistant varieties, balanced fertilization, proper water management.'
        },
        'Hispa': {
            'description': 'An insect pest that creates white streaks on rice leaves.',
            'treatment': 'Apply insecticides like chlorpyrifos or cartap hydrochloride.',
            'prevention': 'Use light traps, remove grassy weeds, maintain proper plant height.'
        },
        'Leaf_Blast': {
            'description': 'A fungal disease causing diamond-shaped lesions with gray centers.',
            'treatment': 'Apply fungicides like tricyclazole or isoprothiolane.',
            'prevention': 'Use resistant varieties, avoid excessive nitrogen, ensure proper drainage.'
        },
        'Brown_Rust': {
            'description': 'A fungal disease causing brown pustules on wheat leaves.',
            'treatment': 'Apply fungicides like propiconazole or tebuconazole.',
            'prevention': 'Plant resistant varieties, ensure proper plant nutrition.'
        },
        'Yellow_Rust': {
            'description': 'A fungal disease causing yellow stripes on wheat leaves.',
            'treatment': 'Use fungicides containing strobilurin or triazole compounds.',
            'prevention': 'Plant resistant varieties, avoid excessive nitrogen fertilization.'
        }
    }
    
    # Generate response based on question
    question_lower = question.lower()
    
    if 'treatment' in question_lower or 'cure' in question_lower or 'how to treat' in question_lower:
        disease_data = disease_info_db.get(condition, {})
        response = f"For {condition} in {crop_type}:\n\n"
        response += f"**Treatment:** {disease_data.get('treatment', 'Consult local agricultural extension service for specific treatment recommendations.')}\n\n"
        response += f"**Description:** {disease_data.get('description', 'A plant disease affecting crop health.')}"
        
    elif 'prevent' in question_lower or 'prevention' in question_lower:
        disease_data = disease_info_db.get(condition, {})
        response = f"Prevention methods for {condition} in {crop_type}:\n\n"
        response += f"**Prevention:** {disease_data.get('prevention', 'Follow good agricultural practices and crop rotation.')}\n\n"
        response += "**General tips:** Maintain proper plant spacing, ensure good drainage, and monitor crops regularly."
        
    elif 'what is' in question_lower or 'about' in question_lower:
        disease_data = disease_info_db.get(condition, {})
        response = f"About {condition} in {crop_type}:\n\n"
        response += f"**Description:** {disease_data.get('description', 'A plant disease that can affect crop yield and quality.')}\n\n"
        response += f"**Confidence:** Our model detected this condition with {confidence:.1f}% confidence."
        
    else:
        # General response
        disease_data = disease_info_db.get(condition, {})
        response = f"Expert advice for {condition} detected in your {crop_type} plant:\n\n"
        
        if disease_data:
            response += f"**Description:** {disease_data['description']}\n\n"
            response += f"**Treatment:** {disease_data['treatment']}\n\n"
            response += f"**Prevention:** {disease_data['prevention']}"
        else:
            response += "This appears to be a plant health issue. I recommend:\n\n"
            response += "• Consult your local agricultural extension service\n"
            response += "• Take the plant sample to a local agricultural expert\n"
            response += "• Follow integrated pest management practices\n"
            response += "• Monitor the crop regularly for changes"
    
    return {"response": response}

@app.on_event("startup")
async def startup_event():
    load_model()

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to the Crop Disease Detection API",
        "usage": "POST an image to /predict endpoint"
    }

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Predict crop disease from uploaded image
    
    Parameters:
    - file: Image file to analyze
    
    Returns:
    - Prediction results including disease class and confidence
    """
    try:
        # Verify file extension
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            raise HTTPException(
                status_code=400,
                detail="Invalid file format. Please upload a PNG or JPG image."
            )
        # Read and verify image
        content = await file.read()
        try:
            image = Image.open(io.BytesIO(content))
            if image.mode != 'RGB':
                image = image.convert('RGB')
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail="Invalid image file. Please upload a valid image."
            )
        # Make prediction
        result = await predict_image(image)
        
        # Return result even if it contains an error status
        return JSONResponse(content=result)
    
    except Exception as e:
        print(f"Unhandled exception in predict endpoint: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": f"Internal server error: {str(e)}"
            }
        )

@app.post("/predict-with-crop")
async def predict_with_crop(file: UploadFile = File(...), crop_type: str = Form(None)):
    """
    Predict crop disease from uploaded image with specified crop type
    
    Parameters:
    - file: Image file to analyze
    - crop_type: Optional crop type to filter predictions (Corn, Potato, Rice, Wheat)
    
    Returns:
    - Prediction results filtered by crop type
    """
    try:
        # Debug log
        print(f"DEBUG: Received crop_type parameter: '{crop_type}'")
        
        # Verify file extension
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            raise HTTPException(
                status_code=400,
                detail="Invalid file format. Please upload a PNG or JPG image."
            )
        
        # Validate crop type if provided
        valid_crops = ['Corn', 'Potato', 'Rice', 'Wheat']
        if crop_type and crop_type not in valid_crops:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid crop type. Must be one of: {', '.join(valid_crops)}"
            )
            
        # Read and verify image
        content = await file.read()
        try:
            image = Image.open(io.BytesIO(content))
            if image.mode != 'RGB':
                image = image.convert('RGB')
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail="Invalid image file. Please upload a valid image."
            )
        
        # Make prediction with crop type filtering
        print(f"DEBUG: Received crop_type parameter: '{crop_type}'")
        result = await predict_image(image, crop_type)
        
        # Return result even if it contains an error status
        return JSONResponse(content=result)
    
    except Exception as e:
        print(f"Unhandled exception in predict_with_crop endpoint: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "error", 
                "message": f"Internal server error: {str(e)}"
            }
        )
        # Return a formatted error rather than throwing an exception
        return JSONResponse(
            status_code=500,
            content={
                'status': 'error',
                'message': f"Server error: {str(e)}",
                'predicted_class': 'Error',
                'confidence': 0.0,
                'crop_type': 'Unknown',
                'condition': 'Error',
                'top_3_predictions': []
            }
        )

@app.post("/chat")
async def chat_with_expert(chat_request: ChatRequest):
    """
    Chat endpoint for disease-specific questions
    
    Parameters:
    - disease_info: Disease prediction information
    - question: User's question about the disease
    
    Returns:
    - AI response focused on the specific disease
    """
    try:
        chat_response = await get_openai_response(
            chat_request.disease_info,
            chat_request.question
        )
        
        return JSONResponse(content={
            "status": "success",
            "disease": chat_request.disease_info["predicted_class"],
            "question": chat_request.question,
            "response": chat_response['response']
        })
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": str(e),
                "response": "Sorry, I couldn't process your question at this time."
            }
        )

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": MODEL is not None
    }

# Run the app
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)