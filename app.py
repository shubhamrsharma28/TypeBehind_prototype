# print("$ Jai SIya Ram $")

"""
Architecture Design: TypeBehind (text behind subject prototype)
----------------------------------------------------------------
1. input layer:
  - user uploads an image (png, jpg, jpeg) via streamlit
  - original image is converted to rgba while keeping exact dimensions

2. subject segmentation layer:
  - rembg extracts the main foreground subject with a transparent alpha mask
  - cached with st.cache_data so repeat runs stay fast

3. interactive multi-layer canvas (html5 + js):
  - encodes original image and segmented subject as base64 pngs
  - manages an array of independent text box objects with their own style and coordinates
  - renders a 3-layer stack: original -> all text boxes -> foreground subject
  - supports add/delete, click to select, drag to move and corner handle to resize

4. styling toolbar:
  - live inputs inside the canvas ui update only the currently selected text box
  - loads stylish, bold and cursive google fonts for crisp rendering

5. output layer:
  - exports the final composited canvas as lossless png at full original resolution
"""

import base64
import io
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image


st.set_page_config(page_title="TypeBehind - Text Behind Subject", layout="wide")


# cache segmentation output so ui interactions stay fast
@st.cache_data(show_spinner=False)
def extract_subject(image_bytes):
    from rembg import remove, new_session
    session = new_session("u2netp")
    output_bytes = remove(image_bytes, session=session)
    return Image.open(io.BytesIO(output_bytes)).convert("RGBA")


def img_to_base64(pil_img):
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


st.title("TypeBehind — Text Behind Subject")
st.caption("Upload an image, add multiple text boxes behind the subject and download at full resolution.")

uploaded_file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    image_bytes = uploaded_file.getvalue()
    original_img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    orig_w, orig_h = original_img.size

    with st.spinner("Detecting main subject (first run downloads the model)..."):
        subject_img = extract_subject(image_bytes)

    bg_b64 = img_to_base64(original_img)
    fg_b64 = img_to_base64(subject_img)

    col1, col2 = st.columns([0.85, 1.5])
    with col1:
        st.subheader("Before")
        st.image(original_img, use_container_width=True)

    with col2:
        st.subheader("After (Click any text box to select • Drag to move)")

        default_size = max(36, int(orig_w * 0.14))
        canvas_height = min(620, max(380, int(480 * (orig_h / max(orig_w, 1)))))

        html_code = f"""
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Anton&family=Bebas+Neue&family=Cinzel:wght@700&family=Dancing+Script:wght@700&family=Great+Vibes&family=Montserrat:wght@800&family=Pacifico&family=Playfair+Display:ital,wght@0,700;1,700&display=swap" rel="stylesheet">

        <div style="font-family: system-ui, -apple-system, sans-serif; color: #e5e7eb; background: #111827; border-radius: 10px; padding: 12px;">
          <div style="text-align: center; background: #0b1120; border-radius: 8px; padding: 8px;">
            <canvas id="editor" style="max-width: 100%; max-height: {canvas_height}px; border-radius: 6px; cursor: grab; touch-action: none;"></canvas>
          </div>

          <div style="margin-top: 12px; display: flex; flex-wrap: wrap; gap: 8px; align-items: center;">
            <button id="addBoxBtn" style="padding: 7px 12px; border-radius: 6px; border: none; background: #10b981; color: white; cursor: pointer; font-size: 13px; font-weight: 600;">
              + Add Text Box
            </button>
            <button id="deleteBoxBtn" style="padding: 7px 12px; border-radius: 6px; border: none; background: #ef4444; color: white; cursor: pointer; font-size: 13px;">
              Delete Selected
            </button>
            <button id="toggleBoxBtn" style="padding: 7px 12px; border-radius: 6px; border: 1px solid #4b5563; background: #1f2937; color: #f9fafb; cursor: pointer; font-size: 13px;">
              Hide Guide Box
            </button>
            <button id="downloadBtn" style="margin-left: auto; padding: 7px 14px; border-radius: 6px; border: none; background: #2563eb; color: white; cursor: pointer; font-size: 13px; font-weight: 600;">
              Download Full PNG ({orig_w}&times;{orig_h})
            </button>
          </div>

          <div id="controls" style="margin-top: 12px; display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 10px; background: #1f2937; padding: 10px; border-radius: 8px;">
            <div>
              <label style="font-size: 11px; color: #9ca3af; display: block; margin-bottom: 3px;">Selected Text</label>
              <input id="textInput" type="text" style="width: 100%; padding: 5px; border-radius: 4px; border: 1px solid #374151; background: #111827; color: white; font-size: 13px;">
            </div>
            <div>
              <label style="font-size: 11px; color: #9ca3af; display: block; margin-bottom: 3px;">Font</label>
              <select id="fontSelect" style="width: 100%; padding: 5px; border-radius: 4px; border: 1px solid #374151; background: #111827; color: white; font-size: 13px;">
                <option value="Anton">Anton</option>
                <option value="Bebas Neue">Bebas Neue</option>
                <option value="Montserrat">Montserrat</option>
                <option value="Playfair Display">Playfair Display</option>
                <option value="Cinzel">Cinzel</option>
                <option value="Great Vibes">Great Vibes</option>
                <option value="Pacifico">Pacifico</option>
                <option value="Dancing Script">Dancing Script</option>
                <option value="Impact">Impact</option>
                <option value="Arial Black">Arial Black</option>
                <option value="Georgia">Georgia</option>
              </select>
            </div>
            <div>
              <label style="font-size: 11px; color: #9ca3af; display: block; margin-bottom: 3px;">Color</label>
              <input id="colorInput" type="color" style="width: 100%; height: 28px; border: none; background: none; cursor: pointer;">
            </div>
            <div>
              <label style="font-size: 11px; color: #9ca3af; display: block; margin-bottom: 3px;">Stroke Width</label>
              <input id="strokeInput" type="range" min="0" max="20" value="0" style="width: 100%;">
            </div>
            <div>
              <label style="font-size: 11px; color: #9ca3af; display: block; margin-bottom: 3px;">Stroke Color</label>
              <input id="strokeColorInput" type="color" style="width: 100%; height: 28px; border: none; background: none; cursor: pointer;">
            </div>
            <div>
              <label style="font-size: 11px; color: #9ca3af; display: block; margin-bottom: 3px;">Shadow</label>
              <div style="display: flex; gap: 6px; align-items: center;">
                <input id="shadowCheck" type="checkbox" checked>
                <input id="shadowOffsetInput" type="range" min="0" max="30" value="6" style="width: 100%;">
              </div>
            </div>
          </div>
        </div>

        <script>
          const canvas = document.getElementById("editor");
          const ctx = canvas.getContext("2d");

          const bgImg = new Image();
          const fgImg = new Image();

          const origW = {orig_w};
          const origH = {orig_h};
          canvas.width = origW;
          canvas.height = origH;

          // store each text box as an independent layer object
          let boxes = [
            {{
              id: 1,
              text: "Meet",
              font: "Anton",
              color: "#FFFFFF",
              size: {default_size},
              x: origW * 0.25,
              y: origH * 0.28,
              strokeWidth: 0,
              strokeColor: "#000000",
              addShadow: true,
              shadowOffset: 5,
              shadowColor: "#000000"
            }},
            {{
              id: 2,
              text: "the",
              font: "Great Vibes",
              color: "#FDE68A",
              size: Math.round({default_size} * 0.9),
              x: origW * 0.25,
              y: origH * 0.48,
              strokeWidth: 0,
              strokeColor: "#000000",
              addShadow: true,
              shadowOffset: 4,
              shadowColor: "#000000"
            }},
            {{
              id: 3,
              text: "Elegance",
              font: "Playfair Display",
              color: "#FFFFFF",
              size: Math.round({default_size} * 0.85),
              x: origW * 0.25,
              y: origH * 0.66,
              strokeWidth: 0,
              strokeColor: "#000000",
              addShadow: true,
              shadowOffset: 5,
              shadowColor: "#000000"
            }}
          ];

          let nextId = 4;
          let selectedId = 1;
          let showBox = true;
          let dragging = false;
          let resizing = false;
          let dragStartX = 0;
          let dragStartY = 0;
          let startX = 0;
          let startY = 0;
          let startSize = 0;

          const textInput = document.getElementById("textInput");
          const fontSelect = document.getElementById("fontSelect");
          const colorInput = document.getElementById("colorInput");
          const strokeInput = document.getElementById("strokeInput");
          const strokeColorInput = document.getElementById("strokeColorInput");
          const shadowCheck = document.getElementById("shadowCheck");
          const shadowOffsetInput = document.getElementById("shadowOffsetInput");

          function getSelected() {{
            return boxes.find((b) => b.id === selectedId) || null;
          }}

          function syncControls() {{
            const b = getSelected();
            if (!b) return;
            textInput.value = b.text;
            fontSelect.value = b.font;
            colorInput.value = b.color;
            strokeInput.value = b.strokeWidth;
            strokeColorInput.value = b.strokeColor;
            shadowCheck.checked = b.addShadow;
            shadowOffsetInput.value = b.shadowOffset;
          }}

          function getFontString(b) {{
            const weight = ["Great Vibes", "Pacifico", "Anton", "Bebas Neue"].includes(b.font) ? "400" : "700";
            return `${{weight}} ${{b.size}}px "${{b.font}}", sans-serif`;
          }}

          function getBounds(b) {{
            ctx.font = getFontString(b);
            const metrics = ctx.measureText(b.text || " ");
            const w = Math.max(metrics.width, 40) + b.strokeWidth * 2;
            const h = b.size + b.strokeWidth * 2;
            return {{
              left: b.x - w / 2,
              right: b.x + w / 2,
              top: b.y - h / 2,
              bottom: b.y + h / 2,
              w,
              h
            }};
          }}

          function draw(includeGuides = true) {{
            ctx.clearRect(0, 0, origW, origH);

            // layer 1: original background
            ctx.drawImage(bgImg, 0, 0, origW, origH);

            // layer 2: draw all text boxes in order
            boxes.forEach((b) => {{
              ctx.save();
              ctx.font = getFontString(b);
              ctx.textAlign = "center";
              ctx.textBaseline = "middle";

              if (b.addShadow) {{
                ctx.fillStyle = b.shadowColor;
                ctx.fillText(b.text, b.x + b.shadowOffset, b.y + b.shadowOffset);
              }}
              if (b.strokeWidth > 0) {{
                ctx.lineWidth = b.strokeWidth;
                ctx.strokeStyle = b.strokeColor;
                ctx.lineJoin = "round";
                ctx.strokeText(b.text, b.x, b.y);
              }}
              ctx.fillStyle = b.color;
              ctx.fillText(b.text, b.x, b.y);
              ctx.restore();
            }});

            // layer 3: foreground subject cutout
            ctx.drawImage(fgImg, 0, 0, origW, origH);

            // draw guide box only for the selected text box
            const sel = getSelected();
            if (includeGuides && showBox && sel) {{
              const bd = getBounds(sel);
              ctx.save();
              ctx.strokeStyle = "#3b82f6";
              ctx.lineWidth = Math.max(2, origW * 0.0025);
              ctx.setLineDash([Math.max(6, origW * 0.008), Math.max(4, origW * 0.006)]);
              ctx.strokeRect(bd.left, bd.top, bd.w, bd.h);
              ctx.setLineDash([]);

              const hr = Math.max(10, origW * 0.012);
              ctx.fillStyle = "#3b82f6";
              ctx.beginPath();
              ctx.arc(bd.right, bd.bottom, hr, 0, Math.PI * 2);
              ctx.fill();
              ctx.strokeStyle = "#ffffff";
              ctx.lineWidth = Math.max(2, origW * 0.002);
              ctx.stroke();
              ctx.restore();
            }}
          }}

          function getCanvasPoint(e) {{
            const rect = canvas.getBoundingClientRect();
            return {{
              x: (e.clientX - rect.left) * (canvas.width / rect.width),
              y: (e.clientY - rect.top) * (canvas.height / rect.height)
            }};
          }}

          canvas.addEventListener("pointerdown", (e) => {{
            const pt = getCanvasPoint(e);
            const pad = Math.max(18, origW * 0.02);

            // check corner resize handle of currently selected box first
            const sel = getSelected();
            if (sel && showBox) {{
              const bd = getBounds(sel);
              if (Math.hypot(pt.x - bd.right, pt.y - bd.bottom) <= pad) {{
                resizing = true;
                dragStartX = pt.x;
                dragStartY = pt.y;
                startSize = sel.size;
                canvas.style.cursor = "nwse-resize";
                return;
              }}
            }}

            // hit-test boxes from top to bottom to select and drag
            for (let i = boxes.length - 1; i >= 0; i--) {{
              const b = boxes[i];
              const bd = getBounds(b);
              if (
                pt.x >= bd.left - pad && pt.x <= bd.right + pad &&
                pt.y >= bd.top - pad && pt.y <= bd.bottom + pad
              ) {{
                selectedId = b.id;
                dragging = true;
                dragStartX = pt.x;
                dragStartY = pt.y;
                startX = b.x;
                startY = b.y;
                canvas.style.cursor = "grabbing";
                syncControls();
                draw();
                return;
              }}
            }}
          }});

          window.addEventListener("pointermove", (e) => {{
            if (!dragging && !resizing) return;
            const sel = getSelected();
            if (!sel) return;
            const pt = getCanvasPoint(e);

            if (dragging) {{
              sel.x = startX + (pt.x - dragStartX);
              sel.y = startY + (pt.y - dragStartY);
              draw();
            }} else if (resizing) {{
              const delta = (pt.x - dragStartX) + (pt.y - dragStartY);
              sel.size = Math.max(18, Math.min(origW * 0.9, startSize + delta * 0.6));
              draw();
            }}
          }});

          window.addEventListener("pointerup", () => {{
            dragging = false;
            resizing = false;
            canvas.style.cursor = "grab";
          }});

          // bind toolbar inputs to selected text box
          textInput.addEventListener("input", () => {{
            const b = getSelected();
            if (b) {{ b.text = textInput.value; draw(); }}
          }});
          fontSelect.addEventListener("change", () => {{
            const b = getSelected();
            if (b) {{ b.font = fontSelect.value; document.fonts.ready.then(() => draw()); }}
          }});
          colorInput.addEventListener("input", () => {{
            const b = getSelected();
            if (b) {{ b.color = colorInput.value; draw(); }}
          }});
          strokeInput.addEventListener("input", () => {{
            const b = getSelected();
            if (b) {{ b.strokeWidth = Number(strokeInput.value); draw(); }}
          }});
          strokeColorInput.addEventListener("input", () => {{
            const b = getSelected();
            if (b) {{ b.strokeColor = strokeColorInput.value; draw(); }}
          }});
          shadowCheck.addEventListener("change", () => {{
            const b = getSelected();
            if (b) {{ b.addShadow = shadowCheck.checked; draw(); }}
          }});
          shadowOffsetInput.addEventListener("input", () => {{
            const b = getSelected();
            if (b) {{ b.shadowOffset = Number(shadowOffsetInput.value); draw(); }}
          }});

          document.getElementById("addBoxBtn").addEventListener("click", () => {{
            const newBox = {{
              id: nextId++,
              text: "NEW TEXT",
              font: "Montserrat",
              color: "#FFFFFF",
              size: {default_size},
              x: origW * 0.5,
              y: origH * 0.5,
              strokeWidth: 0,
              strokeColor: "#000000",
              addShadow: true,
              shadowOffset: 5,
              shadowColor: "#000000"
            }};
            boxes.push(newBox);
            selectedId = newBox.id;
            syncControls();
            draw();
          }});

          document.getElementById("deleteBoxBtn").addEventListener("click", () => {{
            if (boxes.length === 0) return;
            boxes = boxes.filter((b) => b.id !== selectedId);
            selectedId = boxes.length > 0 ? boxes[boxes.length - 1].id : null;
            syncControls();
            draw();
          }});

          const toggleBoxBtn = document.getElementById("toggleBoxBtn");
          toggleBoxBtn.addEventListener("click", () => {{
            showBox = !showBox;
            toggleBoxBtn.textContent = showBox ? "Hide Guide Box" : "Show Guide Box";
            draw();
          }});

          document.getElementById("downloadBtn").addEventListener("click", () => {{
            draw(false);
            const link = document.createElement("a");
            link.download = "TypeBehind_Magic_Output.png";
            link.href = canvas.toDataURL("image/png");
            link.click();
            draw(true);
          }});

          let loaded = 0;
          function onImgLoad() {{
            loaded += 1;
            if (loaded === 2) {{
              syncControls();
              document.fonts.ready.then(() => draw());
            }}
          }}

          bgImg.onload = onImgLoad;
          fgImg.onload = onImgLoad;
          bgImg.src = "data:image/png;base64,{bg_b64}";
          fgImg.src = "data:image/png;base64,{fg_b64}";
        </script>
        """

        components.html(html_code, height=canvas_height + 170)
else:
    st.info("Upload a portrait, animal, car or product photo to get started.")