import os
import cv2
import numpy as np

# Filepaths
fileName = input("Filename: ")
sourcePath = "originals/"+fileName
fileNameNoExt, extension = os.path.splitext(fileName)
savePath = "blurred/"+fileNameNoExt+"_blurred.png"

# Load image
image = cv2.imread(sourcePath)
if image is None:
    print(f"Could not find file at {sourcePath}. Exiting")
    exit()
paint_mask = np.zeros(image.shape[:2], dtype=np.float32)  # float for blending
drawing = False

def nothing():
    pass

def paint(event, x, y, flags, param):
    global drawing, paint_mask
    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        apply_feathered_brush(x, y)
    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False

def apply_feathered_brush(x, y):
    global paint_mask
    h, w = paint_mask.shape

    # Bounding box of brush
    y1, y2 = int(max(0, y-brush_radius-feather)), int(min(h, y+brush_radius+feather))
    x1, x2 = int(max(0, x-brush_radius-feather)), int(min(w, x+brush_radius+feather))

    yy, xx = np.ogrid[y1:y2, x1:x2]
    dist = np.sqrt((xx - x)**2 + (yy - y)**2)

    # Create feathered circle mask
    mask = np.zeros((y2-y1, x2-x1), dtype=np.float32)
    mask[dist <= brush_radius] = 1.0
    feather_zone = (dist > brush_radius) & (dist <= brush_radius+feather)
    mask[feather_zone] = 1.0 - (dist[feather_zone] - brush_radius) / feather

    # Blend max so multiple strokes accumulate
    paint_mask[y1:y2, x1:x2] = np.maximum(paint_mask[y1:y2, x1:x2], mask)

# Setup window
cv2.namedWindow("Painter", cv2.WINDOW_NORMAL)
cv2.setMouseCallback("Painter", paint)
cv2.createTrackbar("Brush Size", "Painter", 0, 100, nothing)

while True:
    # Get the brush size
    brushSize = cv2.getTrackbarPos("Brush Size", "Painter")
    # Brush settings
    brush_radius = brushSize
    feather = 1.5*brush_radius # size of feathered edge

    # Blur whole image
    blurred = cv2.GaussianBlur(image, (25, 25), 15)

    # Convert mask to 3 channels
    alpha = cv2.merge([paint_mask, paint_mask, paint_mask])

    # Blend sharp and blurred
    combined = (alpha * image + (1 - alpha) * blurred).astype(np.uint8)

    cv2.imshow("Painter", combined)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC to quit
        break
    elif key == ord("s"):  # save
        cv2.imwrite(savePath, combined)
        print("Saved to: ",savePath)

cv2.destroyAllWindows()
