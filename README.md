# 🌾 Crop Disease Identification for Langal

A state-of-the-art machine learning-powered web application designed to help farmers and agricultural experts identify crop diseases from images and receive expert advice through an AI-powered chat interface. Built specifically for Bangladeshi crops with advanced disease detection capabilities.

![Crop Disease Detection](https://img.shields.io/badge/AI-Powered-green?style=for-the-badge&logo=tensorflow)
![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.18.0-orange?style=for-the-badge&logo=tensorflow)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.8-teal?style=for-the-badge&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-red?style=for-the-badge&logo=streamlit)

## 🚀 Features

### 🔍 Advanced Disease Detection
- **Multi-Crop Support**: Detects diseases in **Corn**, **Potato**, **Rice**, and **Wheat**
- **15 Disease Classes**: Comprehensive coverage of common crop diseases in Bangladesh
- **High Accuracy**: MobileNetV2-based model with optimized architecture for agricultural imagery
- **Confidence Scoring**: Detailed confidence metrics for each prediction
- **Crop Type Enhancement**: Optional crop type specification for improved accuracy

### 🤖 AI-Powered Expert System
- **Intelligent Chat Interface**: Ask questions about detected diseases
- **OpenAI Integration**: Get expert agricultural advice and treatment recommendations
- **Context-Aware Responses**: AI understands the specific disease and provides targeted advice
- **Multi-Language Support**: Designed for local farmers with accessible language

### 🖥️ User-Friendly Interface
- **Streamlit Frontend**: Clean, responsive, and intuitive user interface
- **Real-time Processing**: Instant image analysis and disease identification
- **Visual Feedback**: Image preview and detailed results display
- **Mobile-Friendly**: Accessible on various devices

## 🏗️ System Architecture

```
├── Frontend (Streamlit)     │ User Interface & Image Upload
├── Backend (FastAPI)        │ API Endpoints & ML Model
├── ML Model (TensorFlow)    │ Disease Classification
└── AI Chat (OpenAI)         │ Expert Advice System
```

### 🔧 Technical Stack
- **Backend**: FastAPI with async capabilities
- **Frontend**: Streamlit for rapid prototyping and deployment
- **ML Framework**: TensorFlow 2.18.0 with Keras
- **Model Architecture**: MobileNetV2 with custom classification layers
- **AI Integration**: OpenAI GPT for agricultural expertise
- **Image Processing**: PIL/Pillow for preprocessing

## 📊 Supported Diseases

The system can identify the following crop diseases:

### 🌽 Corn
- Corn Common Rust
- Corn Gray Leaf Spot
- Corn Healthy
- Corn Northern Leaf Blight

### 🥔 Potato
- Potato Early Blight
- Potato Healthy
- Potato Late Blight

### 🌾 Rice
- Rice Brown Spot
- Rice Healthy
- Rice Hispa
- Rice Leaf Blast

### 🌾 Wheat
- Wheat Brown Rust
- Wheat Healthy
- Wheat Yellow Rust

## ⚡ Quick Start

### 📋 Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- OpenAI API key (for chat functionality)

### 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/10Maruf/Crop-Diseases-Identification-for-Langal.git
   cd Crop-Diseases-Identification-for-Langal
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the root directory:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

### 🚀 Running the Application

1. **Start the Backend Server**:
   ```bash
   cd app
   uvicorn main:app --reload
   ```
   Backend will be available at `http://localhost:8000`

2. **Start the Frontend Application**:
   ```bash
   streamlit run frontend.py
   ```
   Frontend will be available at `http://localhost:8501`

## 📖 Usage Guide

### 🖼️ Image Analysis
1. Open the Streamlit interface at `http://localhost:8501`
2. Upload an image of a crop leaf (supported formats: JPG, PNG, JPEG)
3. (Optional) Select the specific crop type for enhanced accuracy
4. Click **"Analyze Image"** to process
5. View detailed results including disease name and confidence score

### 💬 Expert Chat
1. After image analysis, use the chat interface
2. Ask specific questions about the detected disease
3. Receive AI-powered expert advice on:
   - Treatment recommendations
   - Prevention strategies
   - Disease progression
   - Agricultural best practices

## 🔧 API Documentation

### Endpoints

#### `POST /predict`
Upload an image for disease detection.

**Request**: Multipart form with image file
**Response**: Disease prediction with confidence scores

#### `POST /predict-with-crop`
Upload an image with specified crop type for enhanced accuracy.

**Request**: Multipart form with image file and crop_type
**Response**: Filtered predictions for specified crop

#### `POST /chat`
Get expert advice about detected diseases.

**Request**: JSON with disease info and question
**Response**: AI-generated expert advice

## 🧠 Model Information

### Architecture
- **Base Model**: MobileNetV2 (ImageNet pretrained)
- **Custom Layers**: Dense layers with batch normalization and dropout
- **Input Size**: 160x160x3 RGB images
- **Output**: 15 disease classes with softmax activation

### Training Details
- **Dataset**: Bangladeshi Crops Disease Dataset (Kaggle)
- **Training Strategy**: Transfer learning with fine-tuning
- **Optimization**: Class weight balancing for imbalanced data
- **Regularization**: Dropout and batch normalization

## 📁 Project Structure

```
Crop-Diseases-Identification-for-Langal/
├── app/
│   ├── main.py              # FastAPI backend
│   ├── frontend.py          # Streamlit frontend
│   └── chat.py             # Chat functionality
├── model/
│   ├── crop_disease_model.keras  # Trained model
│   └── model_weights.weights.h5  # Model weights
├── Model_training/
│   ├── training.py          # Model training script
│   ├── download_dataset.py  # Dataset utilities
│   └── dataset_guide.py     # Dataset information
├── requirements.txt         # Python dependencies
└── README.md               # Project documentation
```

## 🛠️ Development

### Model Training
To retrain the model with new data:

```bash
cd Model_training
python download_dataset.py    # Download dataset
python training.py           # Train the model
```

### Adding New Diseases
1. Update the class labels in `training.py`
2. Retrain the model with new dataset
3. Update the frontend disease mappings

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Dataset**: [Bangladeshi Crops Disease Dataset](https://www.kaggle.com/datasets/nafishamoin/bangladeshi-crops-disease-dataset) by Nafisha Moin
- **OpenAI**: For powering the expert advice system
- **TensorFlow Team**: For the excellent deep learning framework
- **FastAPI & Streamlit**: For robust web framework and user interface
- **Agricultural Community**: For domain expertise and feedback

## 📧 Contact

**Maruf** - [GitHub Profile](https://github.com/10Maruf)

Project Link: [https://github.com/10Maruf/Crop-Diseases-Identification-for-Langal](https://github.com/10Maruf/Crop-Diseases-Identification-for-Langal)

---

<div align="center">
  <sub>Built with ❤️ for the agricultural community of Bangladesh</sub>
</div>
