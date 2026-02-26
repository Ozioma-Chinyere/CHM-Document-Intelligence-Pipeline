# CHM DOCUMENT INTELLIGENCE PIPELINE

**Note on Confidentiality:**
 >This repository contains a public-safe version of a real document intelligence pipeline developed during my internship. The original YOLOv8 model weights and specific training data are not included because they were trained on confidential internal documents. This version includes the full pipeline architecture, logic, and instructions for training your own model.

## Description

The **CHM Document Intelligence Pipeline** is a Python-based automated system designed to process various document formats to extract metadata and detect non-compliance with registration requirements. It utilizes Computer Vision (YOLOv8) for image/logo detection and OCR for text-based analysis.

Supported input file formats: PDF, DOCX, PNG, JPG, HEIF, and TIFF. 

## Why This Project Matters
This pipeline automates manual document review, reduces processing time, and ensures consistent compliance checks at scale. 
It demonstrates practical integration of OCR, computer vision, and analysis in a real-world workflow.



## Features:
* **Multi-Format Support:** Processes PDF, DOCX, and common image formats (PNG, JPG, HEIF, TIFF).

* **Automated Preprocessing:** 
Temporary image extraction from documents with automatic cleanup to optimize disk space.

* **Intelligent Metadata Extraction:**  
  * Sender name and email extraction from filenames using Regex.
  * Social media platform identification via filename patterns.
	

* **Document Analysis:**
	*	Keyword detection for "chm" and subscription-related terms.
	*	**Visual Logo Identification:** Uses YOLOv8 to detect specific graphical markers.

* **Structured Output:** Generates a comprehensive final_subscriptions_list.csv for downstream analysis.


## How it Works
The pipeline follows a modular sequence to transform unstructured documents into structured data:

  1. **Document Decomposition:** Extracts embedded images from PDF and DOCX files using PyMuPDF and python-docx.

  2. **Image Validation:** Filters and validates image integrity using OpenCV to ensure processing stability.

  3. **OCR Processing:** Leverages Tesseract OCR to convert visual text into searchable string data.

  4. **Computer Vision Inference:** Runs the YOLOv8 model to identify specific logos or graphical markers.

  5. **Heuristic Metadata Extraction:** Uses Regex patterns to extract sender names, emails, and social media origins directly from filenames.

  6. **Logic & Keyword Analysis:** Scans extracted text for specific compliance keywords and subscription status.

  7. **Data Serialization:** Aggregates all findings into a structured CSV output for easy auditing and integration.

## Environment-Aware Architecture
The pipeline programmatically detects whether it is running in a Docker container or a local Windows environment. This allows for zero-config deployment by automatically selecting the correct paths for the Tesseract OCR engine and data directories. The script automatically switches between Docker paths (`/app/data`, `/app/output`) and local development paths (`./test_data`, `./results`) without requiring manual configuration.

### Visualizing Results
The pipeline transforms unstructured files into a structured CSV for auditing: 
#### Sample Input File Types


![alt text](images/input_file_icons.png)

![alt text](images/down_arrow_image.png)

#### Output Format
![alt text](images/output_csv_image.png)



## Project Structure

```
CHM_DOCUMENT_INTELLIGENCE_PIPELINE/
├── .dockerignore
├── .gitignore
├── .gitattributes     <-- [Enforces LF line endings across platforms]
├── Dockerfile
├── main.py
├── requirements.txt
├── model/
│   └── README_MODEL.md      <-- [Weights removed for confidentiality]
├── images/                  <-- [Icons for README visualization]
├── LICENSE
└── README.md
```

## Prerequisites

Ensure you have the following installed:
- [Docker Desktop](https://www.docker.com/get-started) (Recommended for easiest deployment)
- **Python 3.11** (runtime environment is handled within the Docker image)
- Necessary dependencies (specified in `requirements.txt`, will be installed by Docker)
- The **Tesseract OCR Engine** and English language pack are automatically installed within the Docker image.

## Model Setup

Because the original model was trained on sensitive data, the best.pt file is excluded from this repo. To use this pipeline:

  1.  Train your own YOLOv8 model. You can follow the [Official Ultralytics Training Guide.](https://docs.ultralytics.com/modes/train/)

  2.  Place your trained best.pt file inside the model/ directory.

  ### Graceful Degradation
If a custom YOLO model is not found, the pipeline automatically falls back to the public `yolov8n.pt` model.  
If no model can be loaded, logo detection is skipped while all other processing steps continue normally.


## Docker Instructions

### 1. Building the Docker Image

Navigate to the directory containing the `Dockerfile` in your terminal and run:
```
docker build -t chm_document_intelligence_pipeline_image . 
```

### 2. Running the Docker Container and Processing the Documents

Place the documents for processing in a local directory on your machine. Then, run the following command, replacing the placeholder paths with your actual local paths:
```
docker run \
 -v "/path/to/your/local/input:/app/data" \
-v "/path/to/your/local/output:/app/output" \
-e MODEL_PATH="/app/model/best.pt" \ chm_document_intelligence_pipeline_image
```

Where:

* **`-v "/path/to/your/local/input:/app/data"`**: Mounts the local directory containing your input documents to the `/app/data` directory inside the container. 
Replace **`/path/to/your/local/input`** with the actual path to your input data (e.g., `C:/Users/YourName/Documents/input_files` on Windows or `/Users/YourName/Documents/input_files` on macOS/Linux).
* **`-v "/path/to/your/local/output:/app/output"`**: Mounts a local directory where the output final_subscriptions_list.csv file will be saved. 
Replace **`/path/to/your/local/output`** with the actual path where you want the output (e.g., `C:/Users/YourName/Documents/output_results` on Windows or `/Users/YourName/Documents/output_results` on macOS/Linux).
* `-e MODEL_PATH="/app/model/best.pt"`: Points to the model weights file. (Defaults to `/app/model/best.pt` if not provided.)
*chm_document_intelligence_pipeline_image: The name you gave to your Docker image during the build process.

## Running Locally (Without Docker)

You may run the pipeline directly using Python:

`python main.py`

 By default, the pipeline looks for:

  - `./test_data/` as the input folder  
  - `./results/` as the output folder  

These folders are not included in the repository.  
These folders must be created manually before running the script locally


  You may override these paths using environment variables:

  **`INPUT_FOLDER=/path/to/your/data`**

  **`OUTPUT_DIR=/path/to/output`**

  **`MODEL_PATH=/path/to/best.pt`**

### 3. Accessing the Results

Once processing is complete, you will find `final_subscriptions_list.csv` in the local directory you mounted to `/app/output`. (e.g., `/path/to/your/local/output`).


## Notes

* Ensure that `best.pt` is situated in `CHM_DOCUMENT_INTELLIGENCE_PIPELINE/model/` subdirectory before building the Docker image.
* You can customize environment variables during `docker run` to adjust input/output locations or model paths if needed.
* If running locally without Docker, Python 3.11 is recommended.


