# Installation Instructions for Crop Disease Detection System

## Successfully Installed Packages ✅

The following packages have been successfully installed:

### Core ML & AI Packages:

- **Keras**: 3.11.3 (for deep learning)
- **scikit-learn**: 1.7.1 (for ML utilities)
- **matplotlib**: 3.10.5 (for plotting)
- **numpy**: 2.0.2 (for numerical operations)
- **pandas**: 2.3.2 (for data manipulation)

### Web Framework & API:

- **FastAPI**: 0.115.8 (backend API framework)
- **Streamlit**: 1.49.0 (frontend web interface)
- **uvicorn**: 0.34.0 (ASGI server)
- **pydantic**: 2.11.7 (data validation)

### Image Processing:

- **Pillow**: 11.1.0 (image processing)

### AI Services:

- **OpenAI**: 1.102.0 (for AI chat functionality)

### Utility Packages:

- **python-dotenv**: 1.0.1 (environment variables)
- **python-multipart**: 0.0.20 (file uploads)
- **requests**: 2.32.5 (HTTP requests)

## TensorFlow Installation Issue ⚠️

**Issue**: TensorFlow installation failed due to Windows Long Path limitations.

**Solutions**:

### Option 1: Enable Windows Long Path Support (Recommended)

1. Open Group Policy Editor (gpedit.msc) as Administrator
2. Navigate to: Computer Configuration > Administrative Templates > System > Filesystem
3. Enable "Enable Win32 long paths"
4. Restart your computer
5. Run: `python -m pip install tensorflow`

### Option 2: Use Alternative TensorFlow Installation

```bash
# Try CPU-only version
python -m pip install tensorflow-cpu

# Or use conda (if you have it)
conda install tensorflow
```

### Option 3: Use Google Colab or Cloud Environment

- Upload your project to Google Colab for training
- Use cloud services like AWS, GCP, or Azure for model training

## Environment Setup

1. **Create .env file**:

   ```bash
   copy .env.example .env
   ```

2. **Add your OpenAI API key** to `.env`:
   ```
   OPENAI_API_KEY=your_actual_api_key_here
   ```

## Running the Project

### Backend (FastAPI):

```bash
cd app
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (Streamlit):

```bash
cd app
python -m streamlit run frontend.py
```

## Next Steps

1. **Fix TensorFlow installation** using one of the options above
2. **Get an OpenAI API key** from https://platform.openai.com/
3. **Download or train the ML model** (crop_disease_model.keras)
4. **Test the system** with sample crop images

## Project Structure

```
Archive/
├── app/
│   ├── main.py          # FastAPI backend
│   ├── frontend.py      # Streamlit frontend
│   └── chat.py          # AI chat functionality
├── Model_training/
│   └── training.py      # Model training script
├── model/               # (Create this folder for model files)
├── requirements.txt     # Package dependencies
├── .env.example        # Environment template
└── README.md           # Project documentation
```

The project is now ready to run once TensorFlow is properly installed and the model file is available!
