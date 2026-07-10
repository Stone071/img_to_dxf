###########################################################
# pipeline.py
# 
# This program provides a pipeline for running preprocess_image.py
# followed by img_to_dxf.py
#
# Zachary Stone, July 2026
###########################################################
from pathlib import Path

def getImagesInDir(searchDir):
    IMAGE_TYPES = ['.png','.jpg','.jpeg','.bmp']
    p = Path(searchDir)
    # must x.is_file() to ignore subdirectories
    files = [x for x in p.iterdir() if x.is_file()]
    imgs = []
    for file in files:
        if (file.suffix in IMAGE_TYPES):
            imgs.append(file)
    return imgs

# Just return the names of the images
def getImageNames(searchDir):
    filePaths = getImagesInDir(searchDir)
    fileNames = []
    for fullPath in filePaths:
        fileNames.append(fullPath.name)
    return fileNames