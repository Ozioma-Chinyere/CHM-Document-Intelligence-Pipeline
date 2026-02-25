# import necessary libraries
import os
import re
import io
import cv2
import fitz #PyMuPDF - for reading PDF's
import pytesseract # for OCR (Optical Character Recognition)
import pandas as pd
from PIL import Image, UnidentifiedImageError
from docx import Document # for handling DOCX files
import torch
import torchvision
import ultralytics
from ultralytics import YOLO # YOLOv8 for object detection (eg logo detection)
import shutil


#Extract images from a PDF file using PyMuPDF
def extract_images_from_pdf(pdf_path, output_folder):
    """Extract images from a PDF file and save them to the output folder."""
    image_paths = []
    try:
        with fitz.open(pdf_path) as doc:
            for i, page in enumerate(doc):
                images = page.get_images(full=True)
                for img_index, img in enumerate(images):
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    try:
                        img = Image.open(io.BytesIO(image_bytes))
                        img_path = os.path.join(output_folder, f"{os.path.basename(pdf_path)}_page{i+1}_{img_index}.png")
                        img.save(img_path)
                        image_paths.append(img_path)
                    except Exception as e:
                        print(f"Skipping unreadable PDF image in {pdf_path}: {e}")
    except Exception as e:
        print(f"Error processing PDF {pdf_path}: {e}")
    return image_paths


#Extract images from a DOCX file using python-docx
def extract_images_from_docx(docx_path, output_folder):
    """Extract images from a DOCX file and save them to the output folder."""
    image_paths = [] 
    try:
        doc = Document(docx_path)
        rels = doc.part._rels
        for rel in rels.values(): # Cleaner iteration over dictionary values
            if "image" in rel.target_ref:
                img_data = rel.target_part.blob
                img_path = os.path.join(output_folder, f"{os.path.basename(docx_path)}_{len(image_paths)}.png")
                try:
                    with open(img_path, "wb") as f:
                        f.write(img_data)
                    image_paths.append(img_path)
                except Exception as e:
                    print(f"Skipping unreadable DOCX image in {docx_path}: {e}")
    except Exception as e:
        print(f"Error processing DOCX {docx_path}: {e}")
    return image_paths 


# Check for valid image
def is_valid_image(path):    
    """Check if a file exists and is a valid, readable image."""
    if not os.path.isfile(path):
        return False
    try:
        img = cv2.imread(path)
        return img is not None
    except Exception as e:
        return False


# Detect logos using YOLOv8 Model
def detect_logo_in_images(image_paths, model):
    """Detect if any logos are present using a YOLOv8 model. Returns 'N/A' if model is missing."""
    if model is None:
        return "N/A (Model Missing)"

    for img_path in image_paths:
        if not is_valid_image(img_path):
            print(f"Skipping invalid image for YOLO: {img_path}")
            continue
        try:
            results = model(img_path)
            for result in results:
                if len(result.boxes) > 0:
                    return "Yes"
        except Exception as e:
            print(f"Error during YOLO prediction for {img_path}: {e}")
    return "No"


# Use OCR to extract text from image files
def extract_text_from_images(image_paths, verbose=False):
    """Extract text from a list of images using OCR (Tesseract)."""
    text = ""
    for img_path in image_paths:
        try:
            with Image.open(img_path) as img:
                text += pytesseract.image_to_string(img) + " "
        except UnidentifiedImageError:
            print(f"Skipping unreadable image for OCR: {img_path}")
        except Exception as e:
            print(f"OCR error for {img_path}: {e}")
    return text.strip()


# Keyword detection
def detect_keywords(text, keywords):
    """Return 'Yes' if any of the keywords are present in the text, else 'No'."""
    return "Yes" if any(kw.lower() in text.lower() for kw in keywords) else "No"


# Extract name from filename
def extract_name_from_filename(filename):
    """Extract a formatted name from a filename by splitting on delimiters, removing digits and formatting to Title Case"""
    try:
        name_part = os.path.splitext(filename)[0]
        parts = re.split(r"[-_\s\(\)\d]+", name_part)
        parts = [part.strip() for part in parts if part.strip() and not re.match(r'^\d+$', part)]
        if len(parts) >= 2:
            return " ".join(parts[-2:]).title()
        elif len(parts) == 1:
            return parts[0].title()
        return "Unknown"
    except Exception as e:
        print(f"Error extracting name from {filename}: {e}")
        return "Unknown"


# Extract email address from filename
def extract_email_from_filename(filename):
    """Extract the first valid email address from the filename only."""
    try:
        name = os.path.splitext(filename)[0]  # Remove file extension
        match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', name)
        return match.group(0) if match else "Unknown"
    except Exception as e:
        print(f"Error extracting email from {filename}: {e}")
        return "Unknown"


# Detect social media site from filename
def extract_social_media_site(filename):
    filename_lower = filename.lower()
    social_sites = {
        "Facebook": [r"\bfacebook\b", r"\bfb\b", r"\bmeta\b"],
        "Instagram": [r"\binstagram\b", r"\binsta\b"],
        "YouTube": [r"\byoutube\b", r"\byt\b", r"\butube\b"],
        "LinkedIn": [r"\blinkedin\b", r"\bln\b"],
        "TikTok": [r"\btiktok\b", r"\btt\b"],
        "Snapchat": [r"\bsnapchat\b", r"\bsnap\b"]
    }
    for site, patterns in social_sites.items():
        if any(re.search(p, filename_lower) for p in patterns):
            return site
    return "Unknown"



# Clean up extracted images
def cleanup_extracted_images(output_folder):
    """Remove the extracted images folder and its contents."""
    try:
        if os.path.exists(output_folder):
            shutil.rmtree(output_folder)
            print(f"Cleaned up extracted images folder: {output_folder}")
    except Exception as e:
        print(f"Error cleaning up {output_folder}: {e}")


# Process a folder of files
def process_folder(folder_path, model):
    """Process a folder of files to extract information and generate a DataFrame."""
    # Validate inputs
    if not os.path.exists(folder_path):
        raise FileNotFoundError(f"Folder not found: {folder_path}")
    
    results = []
    output_folder = os.path.join(folder_path, "extracted_images")
    os.makedirs(output_folder, exist_ok=True)

    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if not os.path.isfile(file_path):
            continue
        print(f"Processing: {filename}")

        image_paths = []
        full_text = ""

        # Process based on file type
        if filename.lower().endswith(".pdf"):
            image_paths = extract_images_from_pdf(file_path, output_folder)
        elif filename.lower().endswith(".docx"):
            image_paths = extract_images_from_docx(file_path, output_folder)
        elif filename.lower().endswith((".png", ".jpg", ".jpeg", ".heif", ".heic", ".tiff", ".tif")):
            image_paths = [file_path]
        else:
            print(f"Skipping unsupported file: {filename}")
            continue

        # Filter valid images
        image_paths = [p for p in image_paths if is_valid_image(p)]
        if not image_paths:
            print(f"No valid images found for {filename}")
            continue # Skip to the next file

        # Extract text and analyze
        full_text += extract_text_from_images(image_paths)
        sender_name = extract_name_from_filename(filename)
        sender_email = extract_email_from_filename(filename)
        social_site = extract_social_media_site(filename)
        logo_present = detect_logo_in_images(image_paths, model)
        chm_present = detect_keywords(full_text, ["chm"])
        subscribed_present = detect_keywords(
            full_text,
            ["subscribed", "following", "you're friends on facebook", "you are subscribed", 
             "is following", "followers", "friends", "subscriber"]
        )

        results.append({
            "filename": filename,
            "sender": sender_name,
            "sender_email": sender_email,
            "social_media_site": social_site,
            "logo_present": logo_present,
            "chm_present": chm_present,
            "subscribed": subscribed_present,
        })

    # Clean up extracted images
    cleanup_extracted_images(output_folder)

    # Create DataFrame
    final_df = pd.DataFrame(results)
    if final_df.empty:
        print("No valid files processed.")
        return final_df

    # Ensure correct column order
    final_df = final_df[["filename", "sender", "sender_email", "social_media_site", 
                         "logo_present", "chm_present", "subscribed"]]
    return final_df

#  Main execution entry point
if __name__ == "__main__":
    import platform

    # Detect Docker environment
    in_docker = os.path.exists('/.dockerenv')

    if in_docker:
        print("--- Running in DOCKER mode ---")
        folder_path = os.getenv("INPUT_FOLDER", "/app/data")
        output_dir = "/app/output"
        model_path = os.getenv("MODEL_PATH", "/app/model/best.pt")

    else:
        print(f"--- Running in LOCAL DEV mode ({platform.system()}) ---")

	# Default relative paths (work on Windows, Mac, Linux, Jupyter)
    	folder_path = os.getenv("INPUT_FOLDER", os.path.join(".", "test_data"))
    	output_dir = os.getenv("OUTPUT_DIR", os.path.join(".", "results"))
    	model_path = os.getenv("MODEL_PATH", os.path.join(".", "model", "best.pt"))
        
    # Output filename (same for the different platforms)
    output_file_name = os.getenv("OUTPUT_FILE", "final_subscriptions_list.csv")

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Load YOLO model 
    model = None
    try:
        if os.path.exists(model_path):
            model = YOLO(model_path)
            print(f"Loaded custom model from {model_path}")
        else:
            print(f"Warning: Custom model not found at {model_path}.")
            print("Falling back to official yolov8n.pt (generic weights)...")
            model = YOLO("yolov8n.pt")
    except Exception as e:
        print(f"Could not load YOLO model. Logo detection will be skipped. Error: {e}")
        model = None

    # Run processing
    try:
        df = process_folder(folder_path, model)
        output_path = os.path.join(output_dir, output_file_name)
        df.to_csv(output_path, index=False)
        print(f"Results saved to {output_path}")
        print(df)
        print("Processing finished!")
    except Exception as e:
        print(f"Error during processing: {e}")