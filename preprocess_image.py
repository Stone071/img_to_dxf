###########################################################
# preprocess_image.py
# 
# This program gives the user an interface for painting
# the edges of an object in an image which they wish to
# capture.
#
# Zachary Stone, October 2025
###########################################################
from pathlib import Path
import cv2
import numpy as np
import common_funcs

def nothing(arg):
    pass

def paint(event, x, y, flags, param):
    global IS_DRAWING, PAINT_MASK
    if event == cv2.EVENT_LBUTTONDOWN:
        IS_DRAWING = True
    elif event == cv2.EVENT_MOUSEMOVE and IS_DRAWING:
        applyFeatheredBrush(x, y)
    elif event == cv2.EVENT_LBUTTONUP:
        IS_DRAWING = False

def applyFeatheredBrush(x, y):
    global PAINT_MASK
    h, w = PAINT_MASK.shape

    # Bounding box of brush
    y1, y2 = int(max(0, y-BRUSH_RAD-FEATHERING_RAD)), int(min(h, y+BRUSH_RAD+FEATHERING_RAD))
    x1, x2 = int(max(0, x-BRUSH_RAD-FEATHERING_RAD)), int(min(w, x+BRUSH_RAD+FEATHERING_RAD))

    yy, xx = np.ogrid[y1:y2, x1:x2]
    dist = np.sqrt((xx - x)**2 + (yy - y)**2)

    # Create feathered circle mask
    mask = np.zeros((y2-y1, x2-x1), dtype=np.float32)
    mask[dist <= BRUSH_RAD] = 1.0
    featherZone = (dist > BRUSH_RAD) & (dist <= BRUSH_RAD+FEATHERING_RAD)
    mask[featherZone] = 1.0 - (dist[featherZone] - BRUSH_RAD) / FEATHERING_RAD

    # Blend max so multiple strokes accumulate
    PAINT_MASK[y1:y2, x1:x2] = np.maximum(PAINT_MASK[y1:y2, x1:x2], mask)

def printUserInstructions(instructionSet):
    if (instructionSet == 1):
        print("Please select an available file\n" \
              f"Available Files: {common_funcs.getImageNames(WORKING_DIR / "originals")}")
    elif (instructionSet == 2):
        print("Opening OutlinePainter:\n" \
        "Use the slider at the bottom of the window to select a brush size,\n" \
        "then paint the edges of the object you would like to capture.\n" \
        "To save the output, press 's'. To exit the painter, press 'q'.\n")

def fileIoSetup():
    global WORKING_DIR
    # Grab the current working directory
    WORKING_DIR = Path(__file__).resolve().parent
    # Print welcome
    print("\n### Running preprocess_image.py ###\n")
    printUserInstructions(1)

    # Get file input
    fileName = input("Filename: ")
    sourcePath = WORKING_DIR / "originals" / fileName
    newFileName = f"{sourcePath.stem}_blurred.png"
    saveDir = WORKING_DIR / "blurred"
    savePath = saveDir / newFileName
    # Ensure the directories for the savepath exist
    Path(saveDir).mkdir(parents=True, exist_ok=True)

    return sourcePath, savePath

def main(sourcePath, savePath):
    global IS_DRAWING, PAINT_MASK, FEATHERING_RAD, BRUSH_RAD
    imgSaved = False

    # Load image
    print("\nLoading original image...\n")
    origImage = cv2.imread(sourcePath.as_posix())
    if origImage is None:
        print(f"Could not find file at {sourcePath}. Exiting")
        exit()
    PAINT_MASK = np.zeros(origImage.shape[:2], dtype=np.float32)  # float for blending
    IS_DRAWING = False

    printUserInstructions(2)

    # Setup window
    cv2.namedWindow("OutlinePainter", cv2.WINDOW_NORMAL)
    cv2.setMouseCallback("OutlinePainter", paint)
    cv2.createTrackbar("Brush Size", "OutlinePainter", 10, 100, nothing)
    # Blur whole image
    blurredImg = cv2.GaussianBlur(origImage, (25, 25), 15)

    while True:
        # Get the brush size
        BRUSH_RAD = cv2.getTrackbarPos("Brush Size", "OutlinePainter")
        # Size of feathered edge
        FEATHERING_RAD = 1.5*BRUSH_RAD

        # Convert mask to 3 channels
        alpha = cv2.merge([PAINT_MASK, PAINT_MASK, PAINT_MASK])

        # Blend original image and blurredImg
        combined = (alpha * origImage + (1 - alpha) * blurredImg).astype(np.uint8)

        cv2.imshow("OutlinePainter", combined)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):  # q to quit
            break
        elif key == ord('s'):  # s to save
            cv2.imwrite(savePath.as_posix(), combined)
            imgSaved = True
            print(f"Saved to: {savePath}")

    # Exit the painter
    cv2.destroyAllWindows()
    # Return
    return imgSaved


if __name__=="__main__":
    sourcePath, savePath = fileIoSetup()
    main(sourcePath, savePath)