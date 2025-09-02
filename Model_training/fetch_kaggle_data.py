"""
Quick dataset fetcher that updates the training script to use Kaggle data directly
"""
import kagglehub
import os

def setup_kaggle_dataset():
    """Download and setup dataset path for training"""
    print("🔄 Setting up Kaggle dataset...")
    
    # Download dataset
    path = kagglehub.dataset_download("nafishamoin/bangladeshi-crops-disease-dataset")
    print(f"✅ Dataset available at: {path}")
    
    # Find the actual data directory
    possible_paths = [
        os.path.join(path, "CropDisease", "Crop___DIsease"),
        os.path.join(path, "CropDisease"),
        os.path.join(path, "Crop___DIsease"),
        path
    ]
    
    data_path = None
    for p in possible_paths:
        if os.path.exists(p):
            try:
                subdirs = [d for d in os.listdir(p) if os.path.isdir(os.path.join(p, d))]
                if any("Corn" in d or "Potato" in d or "Rice" in d or "Wheat" in d for d in subdirs):
                    data_path = p
                    break
            except:
                continue
    
    if data_path:
        print(f"✅ Data found at: {data_path}")
        
        # Update training.py to use this path
        training_file = "training.py"
        if os.path.exists(training_file):
            with open(training_file, 'r') as f:
                content = f.read()
            
            # Replace the data_dir line
            updated_content = content.replace(
                "data_dir = './data'",
                f"data_dir = r'{data_path}'"
            )
            
            with open(training_file, 'w') as f:
                f.write(updated_content)
            
            print(f"✅ Updated training.py to use Kaggle dataset")
            print(f"📁 Data directory: {data_path}")
            return data_path
        else:
            print(f"❌ training.py not found")
            return None
    else:
        print(f"❌ Could not locate crop disease data")
        return None

if __name__ == "__main__":
    result = setup_kaggle_dataset()
    if result:
        print(f"\n🚀 Ready to train! Run: python training.py")
    else:
        print(f"\n❌ Setup failed. Please check manually.")
