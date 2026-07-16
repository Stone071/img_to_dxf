###########################################################
# pipeline.py
# 
# This program provides a pipeline for running preprocess_image.py
# followed by img_to_dxf.py
#
# Zachary Stone, July 2026
###########################################################
import preprocess_image as pp
import img_to_dxf as i2d

def main():
    sourcePath, savePath = pp.fileIoSetup()
    imgSaved = pp.main(sourcePath, savePath)
    if imgSaved:
        nextSource = savePath
        nextSave = savePath.parent.parent / "dxf" / f"{savePath.stem.replace("_blurred","_contour")}.dxf"
        i2d.main(nextSource, nextSave)
    else:
        print("\nNo image saved from preprocess_image.py. Exiting...\n")
    
if __name__ == "__main__":
    main()