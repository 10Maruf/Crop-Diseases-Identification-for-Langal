import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
import os

# Configuration (same as in training.py)
IMG_HEIGHT = 160
IMG_WIDTH = 160
NUM_CLASSES = 15

def create_basic_model():
    """Create a basic model with the same architecture as the training script"""
    print("Creating basic model architecture...")
    
    # Create base model (MobileNetV2)
    base_model = MobileNetV2(
        weights='imagenet',  # Use pre-trained ImageNet weights
        include_top=False,
        input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)
    )
    
    # Freeze early layers (same as training script)
    for layer in base_model.layers[:-30]:
        layer.trainable = False
    
    # Create the model with the same architecture as training.py
    model = models.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        
        # Dense layers with same configuration
        layers.Dense(1024),
        layers.BatchNormalization(),
        layers.Activation('relu'),
        layers.Dropout(0.5),
        
        layers.Dense(512),
        layers.BatchNormalization(),
        layers.Activation('relu'),
        layers.Dropout(0.4),
        
        layers.Dense(NUM_CLASSES, activation='softmax')
    ])
    
    # Compile the model
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    print("Model architecture created successfully!")
    return model

def save_basic_model():
    """Create and save a basic model"""
    try:
        # Create the model
        model = create_basic_model()
        
        # Create directory if it doesn't exist
        save_dir = '../model'
        os.makedirs(save_dir, exist_ok=True)
        
        # Save the model
        model_path = os.path.join(save_dir, 'crop_disease_model.keras')
        model.save(model_path)
        
        print(f"\nBasic model saved successfully at: {model_path}")
        print("Note: This model uses ImageNet pre-trained weights.")
        print("For actual crop disease detection, you would need to train it with crop disease data.")
        
        # Print model summary
        print("\nModel Summary:")
        model.summary()
        
        return model_path
        
    except Exception as e:
        print(f"Error creating/saving model: {str(e)}")
        raise

if __name__ == "__main__":
    print("Creating basic crop disease model...")
    save_basic_model()
    print("\nBasic model creation completed!")
