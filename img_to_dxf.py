import os
import cv2
import numpy as np
import ezdxf

# Filepaths
fileName = input("Filename: ")
fileNameNoExt, extension = os.path.splitext(fileName)
sourcePath = "blurred/"+fileNameNoExt+"_blurred.png"
savePath = "dxf/"+fileNameNoExt+".dxf"

# Load the image
image = cv2.imread(sourcePath)
if image is None:
    print(f"Could not find file at {sourcePath}. Exiting")
    exit()
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

def nothing(x):
    pass

# Create windows
cv2.namedWindow("Adjustments", cv2.WINDOW_NORMAL)
cv2.namedWindow("Edges", cv2.WINDOW_NORMAL)
cv2.namedWindow("Closed", cv2.WINDOW_NORMAL)
cv2.namedWindow("Contour", cv2.WINDOW_NORMAL)

# Sliders
cv2.createTrackbar("Canny Th1", "Adjustments", 50, 500, nothing)
cv2.createTrackbar("Canny Th2", "Adjustments", 150, 500, nothing)
cv2.createTrackbar("Blur ksize", "Adjustments", 5, 30, nothing)   # must be odd
cv2.createTrackbar("Morph ksize", "Adjustments", 5, 30, nothing)
cv2.createTrackbar("Simplify %", "Adjustments", 0, 100, nothing)   # 0 = full detail, 100 = max simplification

leaf_contour = None

while True:
    # Get slider values
    th1 = cv2.getTrackbarPos("Canny Th1", "Adjustments")
    th2 = cv2.getTrackbarPos("Canny Th2", "Adjustments")
    blur_k = cv2.getTrackbarPos("Blur ksize", "Adjustments")
    morph_k = cv2.getTrackbarPos("Morph ksize", "Adjustments")
    simplify_pct = cv2.getTrackbarPos("Simplify %", "Adjustments")

    # Ensure odd blur kernel
    if blur_k % 2 == 0:
        blur_k += 1
    if blur_k < 1:
        blur_k = 1

    # Blur + edge detection
    blurred = cv2.GaussianBlur(gray, (blur_k, blur_k), 0)
    edges = cv2.Canny(blurred, th1, th2)

    # Morph close
    kernel = np.ones((max(1,morph_k), max(1,morph_k)), np.uint8)
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

    # Find contours
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

    contour_image = image.copy()
    if contours:
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        leaf_contour = contours[0]

        # Simplify contour if requested
        if simplify_pct > 0:
            peri = cv2.arcLength(leaf_contour, True)
            epsilon = (simplify_pct / 100000.0) * peri
            leaf_contour = cv2.approxPolyDP(leaf_contour, epsilon, True)

        cv2.drawContours(contour_image, [leaf_contour], -1, (0, 255, 0), 2)

    # Show previews
    cv2.imshow("Edges", edges)
    cv2.imshow("Closed", closed)
    cv2.imshow("Contour", contour_image)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC to quit
        break
    elif key == ord("s") and leaf_contour is not None:
        # Save to DXF
        doc = ezdxf.new(dxfversion="R2010")
        doc.header['$INSUNITS'] = 4  # mm
        msp = doc.modelspace()
        points = [(int(p[0][0]), int(p[0][1])) for p in leaf_contour]
        msp.add_lwpolyline(points, close=True)
        doc.saveas(savePath)
        print(f"DXF saved to {savePath}")

cv2.destroyAllWindows()
