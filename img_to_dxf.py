###########################################################
# img_to_dxf.py
# 
# This program performs adjustable edge detection and saves
# the output as a dxf.
#
# Zachary Stone, October 2025
###########################################################
from pathlib import Path
import cv2
import numpy as np
import ezdxf
import common_funcs

def nothing(x):
    pass

def printUserInstructions(instructionSet):
    if (instructionSet == 1):
        print("Please select an available file\n" \
            f"Available Files: {common_funcs.getImageNames(WORKING_DIR / "blurred")}")
    elif (instructionSet == 2):
        print("Opening adjustments window:\n" \
            "Use sliders in the adjustments window to adjust inputs until the contour\n" \
            "in the image is clearly detected. then press 's' to save the dxf, and 'q' to quit.\n")

def saveAsDxf(contour, savePath):
    # Save to DXF
    doc = ezdxf.new(dxfversion="R2010")
    doc.header['$INSUNITS'] = 4  # mm
    msp = doc.modelspace()
    points = [(int(p[0][0]), int(p[0][1])) for p in contour]
    msp.add_lwpolyline(points, close=True)
    doc.saveas(savePath)
    print(f"DXF saved to {savePath}")

def fileIoSetup():
    global WORKING_DIR
    # Grab the current working directory
    WORKING_DIR = Path(__file__).resolve().parent
    # Print welcome
    print("\n### Running img_to_dxf.py ###\n")

    printUserInstructions(1)
    # Get file input
    fileName = input("Filename: ")
    sourcePath = WORKING_DIR / "blurred" / fileName
    newFileName = f"{sourcePath.stem.replace("_blurred","_contour")}.dxf"
    saveDir = WORKING_DIR / "dxf"
    savePath = saveDir / newFileName
    # Ensure the directories for the savepath exist
    Path(saveDir).mkdir(parents=True, exist_ok=True)

    return sourcePath, savePath

def main(sourcePath, savePath):
    # Load the origImg
    print("Loading image...")
    origImg = cv2.imread(sourcePath.as_posix())
    if origImg is None:
        print(f"Could not find file at {sourcePath}. Exiting")
        exit()
    grayImg = cv2.cvtColor(origImg, cv2.COLOR_BGR2GRAY)

    printUserInstructions(2)
    # Create windows
    cv2.namedWindow("Adjustments", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Edges", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Closed", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Contour", cv2.WINDOW_NORMAL)

    # Sliders in Adjustments window
    cv2.createTrackbar("Canny Threshold 1", "Adjustments", 110, 500, nothing)
    cv2.createTrackbar("Canny Threshold 2", "Adjustments", 25, 500, nothing)
    cv2.createTrackbar("Blur Kernel Size", "Adjustments", 5, 30, nothing)   # must be odd
    cv2.createTrackbar("Morph Kernel Size", "Adjustments", 5, 30, nothing)
    cv2.createTrackbar("Edge Simplification %", "Adjustments", 25, 100, nothing)   # 0 = full detail, 100 = max simplification

    greatestContour = None
    prevCannyThresh1 = None
    prevCannyThresh2 = None
    prevBlurKernelSize = None
    prevMorphKernelSize = None
    prevEdgeSimpPct = None

    while True:
        # Get slider values
        cannyThresh1 = cv2.getTrackbarPos("Canny Threshold 1", "Adjustments")
        cannyThresh2 = cv2.getTrackbarPos("Canny Threshold 2", "Adjustments")
        blurKernelSize = cv2.getTrackbarPos("Blur Kernel Size", "Adjustments")
        morphKernelSize = cv2.getTrackbarPos("Morph Kernel Size", "Adjustments")
        simplifyPercent = cv2.getTrackbarPos("Edge Simplification %", "Adjustments")

        # Only recompute if the inputs have changed
        if ((cannyThresh1 != prevCannyThresh1)
            or (cannyThresh2 != prevCannyThresh2)
            or (blurKernelSize != prevBlurKernelSize)
            or (morphKernelSize != prevMorphKernelSize)
            or (simplifyPercent != prevEdgeSimpPct)):
                
            # Ensure odd blur kernel size
            if blurKernelSize % 2 == 0:
                blurKernelSize += 1
            if blurKernelSize < 1:
                blurKernelSize = 1

            # Blur + edge detection
            blurredImg = cv2.GaussianBlur(grayImg, (blurKernelSize, blurKernelSize), 0)
            cannyEdges = cv2.Canny(blurredImg, cannyThresh1, cannyThresh2)

            # Morph close
            morphKernel = np.ones((max(1,morphKernelSize), max(1,morphKernelSize)), np.uint8)
            morphClosedEdges = cv2.morphologyEx(cannyEdges, cv2.MORPH_CLOSE, morphKernel)

            # Find contours
            foundContours, _ = cv2.findContours(morphClosedEdges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

            if foundContours:
                contourBackground = origImg.copy()
                foundContours = sorted(foundContours, key=cv2.contourArea, reverse=True)
                greatestContour = foundContours[0]

                # Simplify contour if requested
                if simplifyPercent > 0:
                    peri = cv2.arcLength(greatestContour, True)
                    epsilon = (simplifyPercent / 100000.0) * peri
                    greatestContour = cv2.approxPolyDP(greatestContour, epsilon, True)

                cv2.drawContours(contourBackground, [greatestContour], -1, (0, 255, 0), 2)

            # Show previews
            cv2.imshow("Edges", cannyEdges)
            cv2.imshow("Closed", morphClosedEdges)
            cv2.imshow("Contour", contourBackground)

            # Record values used for this computation
            prevCannyThresh1 = cannyThresh1
            prevCannyThresh2 = cannyThresh2
            prevBlurKernelSize = blurKernelSize
            prevMorphKernelSize = morphKernelSize
            prevEdgeSimpPct = simplifyPercent

        # Handle key inputs
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):  # q to quit
            break
        elif key == ord("s") and greatestContour is not None:
            saveAsDxf(greatestContour, savePath)
            imgSaved = True

    cv2.destroyAllWindows()
    return imgSaved

if __name__ == "__main__":
    sourcePath, savePath = fileIoSetup()
    main(sourcePath, savePath)