# TypeBehind

TypeBehind is a depth-aware image text layering prototype built as a feature extension concept for TypeInPic. It lets users upload an image, automatically detect the main foreground subject and place multiple independently styled text boxes directly behind that subject with full-resolution PNG export.

## Key Features

- **Automatic Subject Segmentation:** Uses `rembg` (`u2netp`) to separate the main foreground subject from the background with a transparent alpha mask.
- **Caching for Smooth Editing:** Caches the segmented subject mask using `st.cache_data` so text edits never re-run the ML model.
- **Multiple Independent Text Boxes:** Add, select, delete, drag and resize multiple text layers directly on the image canvas.
- **Live Browser Rendering:** Uses an interactive HTML5 Canvas and JavaScript toolbar for instant, zero-lag updates inside Streamlit.
- **Stylish Typography:** Supports Google Fonts including bold poster fonts (`Anton`, `Bebas Neue`, `Montserrat`), editorial fonts (`Playfair Display`, `Cinzel`) and cursive script fonts (`Great Vibes`, `Pacifico`, `Dancing Script`).
- **Full Styling Controls:** Customize font family, color, stroke width, stroke color and drop shadow per text box.
- **Lossless Export:** Downloads the final composited image as a PNG at the original image dimensions without selection guides.

## Architecture Design

TypeBehind uses a hybrid Python backend and browser-side HTML5 Canvas architecture so heavy ML inference runs only once while visual editing stays real-time.

```text
+-------------------------------------------------------------------+
|                        User (Web Browser)                         |
+---------------------------------+---------------------------------+
                                  |
                  Upload Image    |    Drag, Resize, Style, Export
                                  v
+-------------------------------------------------------------------+
|                   Streamlit Frontend & State                      |
|  - Accepts PNG, JPG, JPEG uploads                                 |
|  - Converts image to RGBA preserving original width x height      |
|  - Displays Before preview and embeds interactive HTML5 Canvas    |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|              Subject Segmentation Layer (Python)                  |
|  - rembg (new_session("u2netp")) via ONNX Runtime                 |
|  - Extracts foreground subject with alpha transparency            |
|  - Cached in memory with @st.cache_data                           |
+---------------------------------+---------------------------------+
                                  |
                    Base64 Encoded BG + FG PNGs
                                  v
+-------------------------------------------------------------------+
|             Interactive Multi-Layer Canvas (HTML5/JS)             |
|  - Layer 1 (Bottom): Original background image                    |
|  - Layer 2 (Middle): Array of independent text box objects        |
|  - Layer 3 (Top):    Segmented foreground subject cutout          |
|  - Loads Google Fonts & handles pointer events (move/resize)      |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                          Output Layer                             |
|  - Redraws canvas without guide box and exports full-res PNG      |
+-------------------------------------------------------------------+
```

## Data Flow Diagram (DFD)

### Level 0 (Context Diagram)

```text
  [ User ] ---( Original Image + Text Actions )---> ( TypeBehind System )
  [ User ] <--( Live Preview + Full-Res PNG )-----  ( TypeBehind System )
```

### Level 1 (Detailed Data Flow)

```text
1. [User]
     |
     | (1) Uploads PNG/JPG/JPEG image
     v
2. (Image Ingestion & Validation)
     |
     | (2) Raw image bytes + RGBA original image
     v
3. (Subject Segmentation Process - rembg / u2netp) <---> [Cache Store: st.cache_data]
     |
     | (3) Transparent foreground subject PNG
     v
4. (Base64 Encoder)
     |
     | (4) Encoded background + foreground data URIs
     v
5. (HTML5 Canvas Compositor & Toolbar) <---(5) Text, Font, Color, Drag, Resize--- [User]
     |
     | (6) Real-time 3-layer preview (BG -> Text Layers -> FG)
     | (7) Clean canvas redraw (guides hidden)
     v
6. (PNG Export) ---> [User Downloads typebehind_output.png at Original Resolution]
```

## Tech Stack

- **UI & Server:** Streamlit
- **Segmentation Model:** `rembg` (`u2netp` on `onnxruntime`)
- **Image Processing:** Pillow (`PIL`)
- **Interactive Editor:** HTML5 Canvas, vanilla JavaScript and Google Fonts

## Setup & Installation

1. Install the required packages:
```bash
   pip install streamlit rembg onnxruntime pillow
```

2. Run the app:
```bash
   python -m streamlit run app.py
```

3. Upload a portrait, animal, car or product image. On the first run, `rembg` downloads the lightweight `u2netp` model (~4.5 MB) once and caches it locally.

## Project Structure

```text
TypeBehind/
├── app.py
└── README.md
```

## How It Fits TypeInPic

- **Complements Existing OCR Editing:** TypeInPic currently focuses on editing or replacing existing text inside images. TypeBehind adds depth-aware creative text placement behind subjects.
- **Creator Use Cases:** Opens repeat workflows for YouTube thumbnails, Instagram Reels covers, posters and product banners.
- **Fast Prototyping:** Demonstrates how combining lightweight segmentation with client-side canvas compositing keeps server compute low and editing latency near zero.