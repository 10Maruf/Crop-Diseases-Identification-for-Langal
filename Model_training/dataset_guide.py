"""
Guide for creating the .keras file using Method 1 (Full Training)

This script will help you understand what you need to train the model and create the .keras file.
"""

import os

def check_dataset_structure(data_dir):
    """Check if dataset has the correct structure"""
    expected_classes = [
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
    
    print("=== Dataset Structure Check ===")
    print(f"Looking for dataset at: {os.path.abspath(data_dir)}")
    
    if not os.path.exists(data_dir):
        print(f"❌ Dataset directory NOT FOUND: {data_dir}")
        print("\n📋 WHAT YOU NEED TO DO:")
        print("1. Download a crop disease dataset (like PlantVillage dataset)")
        print("2. Create a 'data' folder in the Model_training directory")
        print("3. Organize images in subfolders by disease class")
        print(f"4. Expected folder structure:")
        print(f"   {data_dir}/")
        for class_name in expected_classes:
            print(f"     ├── {class_name}/")
            print(f"     │   ├── image1.jpg")
            print(f"     │   ├── image2.jpg")
            print(f"     │   └── ...")
        print("\n🔗 Dataset suggestions:")
        print("   - PlantVillage Dataset (Kaggle)")
        print("   - Plant Disease Recognition Dataset")
        print("   - Any crop disease image dataset with these classes")
        return False
    
    print(f"✅ Dataset directory found: {data_dir}")
    
    # Check each class folder
    missing_classes = []
    found_classes = []
    
    for class_name in expected_classes:
        class_path = os.path.join(data_dir, class_name)
        if os.path.exists(class_path):
            num_images = len([f for f in os.listdir(class_path) 
                            if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
            found_classes.append((class_name, num_images))
            print(f"✅ {class_name}: {num_images} images")
        else:
            missing_classes.append(class_name)
            print(f"❌ {class_name}: folder missing")
    
    if missing_classes:
        print(f"\n❌ Missing {len(missing_classes)} class folders:")
        for class_name in missing_classes:
            print(f"   - {class_name}")
        return False
    
    total_images = sum(count for _, count in found_classes)
    print(f"\n✅ All classes found! Total images: {total_images}")
    
    if total_images < 100:
        print("⚠️  WARNING: Very few images. Consider getting more data for better results.")
    
    return True

def main():
    print("🚀 Crop Disease Model Training Guide")
    print("=" * 50)
    
    data_dir = "./data"
    
    if check_dataset_structure(data_dir):
        print("\n🎉 Dataset is ready!")
        print("\n📋 NEXT STEPS:")
        print("1. Install required packages:")
        print("   pip install tensorflow matplotlib scikit-learn pillow")
        print("\n2. Run the training script:")
        print("   python training.py")
        print("\n3. Wait for training to complete (this may take hours)")
        print("\n4. The .keras file will be saved to '../model/crop_disease_model.keras'")
        
        print("\n⏱️  ESTIMATED TIME:")
        print("   - Small dataset (< 1000 images): 30-60 minutes")
        print("   - Medium dataset (1000-5000 images): 1-3 hours") 
        print("   - Large dataset (> 5000 images): 3+ hours")
        
    else:
        print("\n📥 HOW TO GET THE DATASET:")
        print("\n1. Go to Kaggle and search for 'PlantVillage' or 'crop disease' datasets")
        print("2. Download and extract to the 'data' folder")
        print("3. Make sure the folder structure matches the expected format")
        print("\nOR")
        print("1. Use your own crop disease images")
        print("2. Organize them into the expected class folders")
        print("3. Each folder should contain 50+ images for decent results")

if __name__ == "__main__":
    main()
