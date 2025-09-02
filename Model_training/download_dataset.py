import kagglehub
import os
import shutil
from pathlib import Path

def download_and_organize_dataset():
    """Download dataset from Kaggle and organize it for training"""
    print("🔄 Downloading dataset from Kaggle...")
    
    try:
        # Download latest version
        path = kagglehub.dataset_download("nafishamoin/bangladeshi-crops-disease-dataset")
        print(f"✅ Dataset downloaded to: {path}")
        
        # The dataset structure might be different, let's explore it
        print("\n📁 Exploring downloaded dataset structure...")
        def explore_directory(dir_path, max_depth=3, current_depth=0):
            if current_depth > max_depth:
                return
            
            try:
                items = os.listdir(dir_path)
                for item in sorted(items)[:10]:  # Show first 10 items
                    item_path = os.path.join(dir_path, item)
                    indent = "  " * current_depth
                    if os.path.isdir(item_path):
                        print(f"{indent}📁 {item}/")
                        explore_directory(item_path, max_depth, current_depth + 1)
                    else:
                        print(f"{indent}📄 {item}")
                if len(items) > 10:
                    print(f"{indent}... and {len(items) - 10} more items")
            except Exception as e:
                print(f"Error exploring {dir_path}: {e}")
        
        explore_directory(path)
        
        # Look for the actual data directory
        data_source = None
        possible_paths = [
            os.path.join(path, "CropDisease", "Crop___DIsease"),
            os.path.join(path, "CropDisease"),
            os.path.join(path, "Crop___DIsease"),
            path
        ]
        
        for possible_path in possible_paths:
            if os.path.exists(possible_path):
                # Check if this directory contains our expected classes
                try:
                    subdirs = [d for d in os.listdir(possible_path) 
                              if os.path.isdir(os.path.join(possible_path, d))]
                    if any("Corn" in d or "Potato" in d or "Rice" in d or "Wheat" in d for d in subdirs):
                        data_source = possible_path
                        print(f"✅ Found data at: {data_source}")
                        break
                except:
                    continue
        
        if not data_source:
            print("❌ Could not find the crop disease data in expected locations")
            print("Please check the dataset structure manually")
            return path, None
        
        # Create local data directory
        local_data_dir = "./data"
        if os.path.exists(local_data_dir):
            print(f"🗑️  Removing existing data directory...")
            shutil.rmtree(local_data_dir)
        
        print(f"📁 Creating organized dataset at: {local_data_dir}")
        os.makedirs(local_data_dir, exist_ok=True)
        
        # Copy and organize data
        copied_classes = []
        for item in os.listdir(data_source):
            source_path = os.path.join(data_source, item)
            if os.path.isdir(source_path):
                dest_path = os.path.join(local_data_dir, item)
                print(f"📋 Copying {item}...")
                shutil.copytree(source_path, dest_path)
                
                # Count images
                image_count = len([f for f in os.listdir(dest_path) 
                                 if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
                copied_classes.append((item, image_count))
                print(f"   ✅ {image_count} images copied")
        
        print(f"\n🎉 Dataset organized successfully!")
        print(f"📊 Summary:")
        total_images = 0
        for class_name, count in copied_classes:
            print(f"   {class_name}: {count} images")
            total_images += count
        print(f"   Total: {total_images} images across {len(copied_classes)} classes")
        
        return path, local_data_dir
        
    except Exception as e:
        print(f"❌ Error downloading/organizing dataset: {e}")
        return None, None

def main():
    print("🚀 Kaggle Dataset Downloader for Crop Disease Model")
    print("=" * 55)
    
    # Check if kagglehub is installed
    try:
        import kagglehub
    except ImportError:
        print("❌ kagglehub not installed. Installing...")
        import subprocess
        subprocess.check_call(["pip", "install", "kagglehub"])
        import kagglehub
        print("✅ kagglehub installed successfully")
    
    # Download and organize dataset
    download_path, local_data_path = download_and_organize_dataset()
    
    if local_data_path:
        print(f"\n✅ Ready for training!")
        print(f"📁 Dataset organized at: {os.path.abspath(local_data_path)}")
        print(f"\n📋 Next steps:")
        print(f"1. Run: python training.py")
        print(f"2. Wait for training to complete")
        print(f"3. Model will be saved as '../model/crop_disease_model.keras'")
    else:
        print(f"\n⚠️  Dataset downloaded to: {download_path}")
        print(f"But automatic organization failed. Please organize manually.")

if __name__ == "__main__":
    main()
