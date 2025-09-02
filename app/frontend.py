import streamlit as st
import requests
from PIL import Image
import io
import os
import json
import base64

# Set page configuration
st.set_page_config(
    page_title="Crop Disease Detector",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Constants
API_BASE_URL = "http://localhost:8002"

# Apply custom CSS
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .stButton button {
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        padding: 0.5rem 1rem;
        border-radius: 5px;
    }
    .diagnosis-box {
        background-color: #f0f8ff;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #ddd;
        margin-bottom: 20px;
    }
    .chat-container {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 15px;
        margin-top: 10px;
        max-height: 400px;
        overflow-y: auto;
    }
    .chat-input {
        border: 1px solid #ddd;
        border-radius: 5px;
        padding: 10px;
        margin-top: 10px;
    }
    .user-message {
        background-color: #e6f7ff;
        padding: 10px;
        border-radius: 10px;
        margin-bottom: 10px;
        text-align: right;
    }
    .assistant-message {
        background-color: #f1f1f1;
        padding: 10px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .confidence-meter {
        height: 20px;
        background-color: #e0e0e0;
        border-radius: 10px;
        margin-top: 10px;
    }
    .confidence-fill {
        height: 100%;
        background-color: #4CAF50;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state variables
if 'disease_info' not in st.session_state:
    st.session_state.disease_info = None
if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = []
if 'uploaded_image' not in st.session_state:
    st.session_state.uploaded_image = None

# Function to encode image to base64
def get_image_base64(image):
    buffered = io.BytesIO()
    image.save(buffered, format="JPEG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/jpeg;base64,{img_str}"

# Function to upload image and get prediction
def upload_and_predict(uploaded_file, crop_type=None):
    try:
        if uploaded_file is not None:
            # Read the file
            image_bytes = uploaded_file.getvalue()
            
            # Create a file-like object for PIL
            image = Image.open(io.BytesIO(image_bytes))
            st.session_state.uploaded_image = image
            
            # Choose API endpoint based on whether crop type is specified
            if crop_type and crop_type != "Auto-detect":
                # Send image with crop type to new endpoint
                files = {"file": (uploaded_file.name, image_bytes, 'image/jpeg')}
                data = {"crop_type": crop_type}
                print(f"DEBUG Frontend: Sending crop_type = '{crop_type}'")  # Debug log
                response = requests.post(f"{API_BASE_URL}/predict-with-crop", files=files, data=data)
            else:
                # Use original endpoint for auto-detection
                files = {"file": (uploaded_file.name, image_bytes, 'image/jpeg')}
                print(f"DEBUG Frontend: Using auto-detect mode, crop_type = '{crop_type}'")  # Debug log
                response = requests.post(f"{API_BASE_URL}/predict", files=files)
            
            # Process response
            if response.status_code == 200:
                result = response.json()
                st.session_state.disease_info = result
                return result
            else:
                st.error(f"Error: {response.status_code} - {response.text}")
                return None
        return None
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

# Function to send chat message
def send_chat_message(question):
    if st.session_state.disease_info and question:
        try:
            # Prepare chat request
            chat_request = {
                "disease_info": st.session_state.disease_info,
                "question": question
            }
            
            # Send request to chat endpoint
            response = requests.post(
                f"{API_BASE_URL}/chat",
                json=chat_request
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Add messages to chat history
                st.session_state.chat_messages.append({"role": "user", "content": question})
                st.session_state.chat_messages.append({"role": "assistant", "content": result["response"]})
                
                return result["response"]
            else:
                st.error(f"Error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            st.error(f"Error sending message: {str(e)}")
            return None
    else:
        st.warning("Please upload an image and get a diagnosis first")
        return None

# Function to send general chat message
def send_general_chat_message(question):
    if question:
        try:
            # Create a dummy disease info for general questions
            general_disease_info = {
                "predicted_class": "General",
                "crop_type": "General",
                "condition": "General",
                "confidence": 100.0
            }
            
            # Prepare chat request
            chat_request = {
                "disease_info": general_disease_info,
                "question": question
            }
            
            # Send request to chat endpoint
            response = requests.post(
                f"{API_BASE_URL}/chat",
                json=chat_request
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Add messages to general chat history
                st.session_state.general_chat_messages.append({"role": "user", "content": question})
                st.session_state.general_chat_messages.append({"role": "assistant", "content": result["response"]})
                
                return result["response"]
            else:
                st.error(f"Error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            st.error(f"Error sending message: {str(e)}")
            return None
    else:
        st.warning("Please enter a question")
        return None

# App main header
st.title("🌱 Crop Disease Detection & Expert Chat")
st.subheader("Upload a photo of your crop to identify diseases and get expert advice")

# Create two columns
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 📷 Upload Crop Image")
    
    # Crop type selection
    st.markdown("#### 🌾 Select Crop Type")
    crop_type = st.selectbox(
        "Choose the type of crop (helps improve accuracy):",
        ["Auto-detect", "Corn", "Potato", "Rice", "Wheat"],
        help="Selecting the specific crop type will filter predictions to only that crop, improving accuracy"
    )
    
    # Show information about the selected crop type
    if crop_type != "Auto-detect":
        st.info(f"🎯 Predictions will be filtered to show only {crop_type} diseases")
    else:
        st.info("🔍 AI will automatically detect the crop type from the image")
    
    uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])
    
    if uploaded_file:
        # Display the uploaded image
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_container_width=True)
        
        # Button to start analysis
        if st.button("Analyze Image"):
            with st.spinner(f"Analyzing your {crop_type.lower() if crop_type != 'Auto-detect' else 'crop'}..."):
                result = upload_and_predict(uploaded_file, crop_type)
                if result:
                    st.success("Analysis complete!")

with col2:
    # Show disease diagnosis if available
    if st.session_state.disease_info:
        disease_info = st.session_state.disease_info
        
        st.markdown("### 🔬 Diagnosis Results")
        
        # Show if crop type was user-specified or auto-detected
        user_crop = disease_info.get('user_specified_crop')
        if user_crop:
            st.markdown(f"🎯 **Filtered by user selection:** {user_crop}")
        else:
            st.markdown("🔍 **Auto-detected crop type**")
            
        st.markdown(f"""
        <div class="diagnosis-box">
            <h3>Detected: {disease_info['condition'].replace('_', ' ')}</h3>
            <p><strong>Crop:</strong> {disease_info['crop_type']}</p>
            <p><strong>Confidence:</strong> {disease_info['confidence']:.1f}%</p>
            <div class="confidence-meter">
                <div class="confidence-fill" style="width: {disease_info['confidence']}%;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Show top predictions
        if 'top_3_predictions' in disease_info and len(disease_info['top_3_predictions']) > 1:
            st.markdown("#### 📊 Alternative Possibilities")
            for i, pred in enumerate(disease_info['top_3_predictions']):
                if i == 0:  # Skip the main prediction
                    continue
                class_name = pred['class']
                if '___' in class_name:
                    crop, condition = class_name.split('___')
                    st.markdown(f"• **{condition.replace('_', ' ')}** ({crop}): {pred['confidence']:.1f}%")
                else:
                    # Handle special cases like 'Invalid'
                    st.markdown(f"• **{class_name}**: {pred['confidence']:.1f}%")
        
        # Chat interface
        st.markdown("### 💬 Ask Our Agricultural Expert")
        
        # Display chat messages
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for message in st.session_state.chat_messages:
            if message["role"] == "user":
                st.markdown(f'<div class="user-message">You: {message["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="assistant-message">Expert: {message["content"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Chat input
        question = st.text_input("Ask a question about the diagnosis:", key="chat_input")
        
        if st.button("Send"):
            if question:
                with st.spinner("Getting expert advice..."):
                    response = send_chat_message(question)
                    # Clear the input after sending
                    st.rerun()
    else:
        st.info("👈 Please upload an image and analyze it to get started")

# Footer
st.markdown("---")
st.markdown("### 🌱 Built with TensorFlow & Streamlit")
st.markdown("**Note**: For best results, upload clear images of crop leaves showing any symptoms.")

# Expert advice is available after diagnosis in the chat section above

# Expert Chat Section (Always Available)
st.markdown("---")
st.markdown("## 💬 Agricultural Expert Chat")
st.markdown("Ask general questions about crop diseases, farming practices, or plant health")

# Initialize general chat messages if not exists
if 'general_chat_messages' not in st.session_state:
    st.session_state.general_chat_messages = []

# Display general chat messages
if st.session_state.general_chat_messages:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for message in st.session_state.general_chat_messages:
        if message["role"] == "user":
            st.markdown(f'<div class="user-message">You: {message["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="assistant-message">Expert: {message["content"]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# General chat input
general_question = st.text_input("Ask a general agricultural question:", key="general_chat_input", placeholder="e.g., How can I prevent fungal diseases in my crops?")

col_chat1, col_chat2 = st.columns([1, 4])
with col_chat1:
    if st.button("Send Question", type="primary"):
        if general_question:
            with st.spinner("Getting expert advice..."):
                response = send_general_chat_message(general_question)
                if response:
                    st.rerun()
        else:
            st.warning("Please enter a question first")

with col_chat2:
    if st.button("Clear Chat History"):
        st.session_state.general_chat_messages = []
        st.rerun()

# Footer
st.markdown("---")
st.markdown("Crop Disease Detection System")

if __name__ == "__main__":
    pass