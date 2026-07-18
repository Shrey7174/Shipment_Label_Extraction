# Prozo Agentic AI: Shipment Label Extraction

An end-to-end Agentic AI system designed to eliminate manual data entry at warehouse scanning stations. This application processes batch uploads of messy, real-world parcel images, extracts core shipment data (AWB, Weight, Dimensions) using a hybrid CV/LLM pipeline, and gracefully handles edge cases with an honest status taxonomy.

---

##  System Architecture

### Technology Stack
* **Frontend:** Next.js 14 (App Router), React, TailwindCSS, TypeScript
* **Backend:** FastAPI, Python 3.11, SQLite, SQLAlchemy, Pydantic
* **Computer Vision:** OpenCV (Headless), EasyOCR
* **Agentic Extraction:** Google Gemini 1.5 Flash (GenerativeAI SDK)
* **Infrastructure:** Docker, Docker Compose

### The Processing Pipeline
1. **Upload & Queue:** The frontend streams images to the backend. FastAPI creates a batch record in SQLite and spawns a background task, returning control to the user instantly.

2. **Preprocessing (OpenCV):** Images are converted to grayscale and passed through an `adaptiveThreshold` filter to normalize uneven warehouse lighting and shadows.

3. **Detection (EasyOCR):** The preprocessed image is scanned to extract raw text and calculate a composite confidence score.

4. **Agentic Parsing (Gemini 1.5 Flash):** Unstructured OCR output is passed to the LLM with a strict Pydantic `response_schema`. The AI acts as a semantic parser, mapping fuzzy text (e.g., "Delhivery" vs "DeIhivery") to strict JSON keys without relying on brittle Regular Expressions.

---

##  Quick Start (Under 15 Minutes)

### Prerequisites
* Docker and Docker Compose installed.
* A free [Google Gemini API Key](https://aistudio.google.com/).

### Installation & Run Steps
1. **Clone or Unzip the repository:**
   ```bash
   cd prozo-shipment-label-extraction
   ```

2. Set up Environment Variables:
Copy the example environment file and insert your Gemini API Key.
    ```
    cp .env.example .env
    ```
    - Edit .env and replace your_google_genai_api_key_here with your actual key.

3. Build and Start the Containers:
    ```
        docker compose up --build
    ```
    - (Note: The first build will take a few minutes to download PyTorch and EasyOCR).

 4.   Access the Application:

        -  Frontend Dashboard: http://localhost:3000

        -  Backend API Docs (Swagger): http://localhost:8000/docs

## Design Decisions & Tradeoffs

- Why EasyOCR + Gemini? Traditional OCR + Regex fails spectacularly on Indian logistics labels because every courier uses a different layout, and packages are often photographed at odd angles. EasyOCR handles the rotation natively. Gemini 1.5 Flash handles the semantic structuring.

-  Why FastAPI BackgroundTasks instead of Celery? To strictly adhere to the "15-minute local setup" constraint. Forcing an evaluator to spin up Redis and Celery workers creates unnecessary infrastructure overhead for a local review.

-  Why Adaptive Thresholding? Global thresholding washes out text if half a parcel is in a shadow. Adaptive thresholding binarizes the image relative to local pixel regions, preserving text across varying light conditions.

-  HTTP Polling vs WebSockets: The frontend polls the backend every 3 seconds for batch progress. While WebSockets are more elegant, short-polling keeps the backend entirely stateless, which is safer and easier to deploy on free-tier platforms.