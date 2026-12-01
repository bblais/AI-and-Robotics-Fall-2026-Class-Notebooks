#!/usr/bin/env python
# coding: utf-8

# In[5]:


import cv2
import numpy as np


def order_corners(pts: np.ndarray) -> np.ndarray:
    """Orders 4 corner points consistently as:

    [Top-Left, Top-Right, Bottom-Right, Bottom-Left]
    based on image (x, y) coordinates.
    """
    rect = np.zeros((4, 2), dtype=np.float32)

    s = pts.sum(axis=1)  # x + y
    rect[0] = pts[np.argmin(s)]  # Top-Left: smallest x + y
    rect[2] = pts[np.argmax(s)]  # Bottom-Right: largest x + y

    diff = np.diff(pts, axis=1)  # y - x
    rect[1] = pts[np.argmin(diff)]  # Top-Right: smallest y - x
    rect[3] = pts[np.argmax(diff)]  # Bottom-Left: largest y - x

    return rect


def calibrate_and_crop_board(
    image_path: str,
    qr_size_mm: float = 20.0,
    qr_margin_mm: tuple[float, float] = (2.0, 2.0),
    board_size_mm: tuple[float, float] = (215.9, 279.4),
    output_width_px: int = 1000,
) -> np.ndarray:
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Could not load {image_path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    detector = cv2.QRCodeDetector()
    data, points, _ = detector.detectAndDecode(gray)
    if points is None:
        raise ValueError("QR code not detected.")

    # 1. Enforce exact [TL, TR, BR, BL] corner order
    src_pts = order_corners(points[0].astype(np.float32))

    # 2. Sub-pixel corner refinement
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.001)
    src_pts = cv2.cornerSubPix(gray, src_pts, (5, 5), (-1, -1), criteria)

    # 3. Map to target pixel coordinates
    px_per_mm = output_width_px / board_size_mm[0]
    out_w = output_width_px
    out_h = int(round(board_size_mm[1] * px_per_mm))

    x0 = qr_margin_mm[0] * px_per_mm
    y0 = qr_margin_mm[1] * px_per_mm
    qr_px = qr_size_mm * px_per_mm

    dst_pts = np.array(
        [
            [x0, y0],  # Top-Left
            [x0 + qr_px, y0],  # Top-Right
            [x0 + qr_px, y0 + qr_px],  # Bottom-Right
            [x0, y0 + qr_px],  # Bottom-Left
        ],
        dtype=np.float32,
    )

    # 4. Warp and crop
    M = cv2.getPerspectiveTransform(src_pts, dst_pts)
    return cv2.warpPerspective(img, M, (out_w, out_h))



# In[11]:


from pylab import *
import os


# In[10]:


from glob import glob
fnames=glob('qr_test_boards/*.jpeg')
print(fnames)


# In[16]:


for fname in fnames:
    base,smallname=os.path.split(fname)
    # Measure your actual sticker size and paper dimensions with a ruler once:
    try:
        result = calibrate_and_crop_board(
            image_path=fname,
            qr_size_mm=16.0,  # Width of the QR sticker
            qr_margin_mm=(2.0, 2.0),  # Distance from paper's top-left edge to sticker
            board_size_mm=(215.9, 279.4),  # Width x Height of the paper/board
            output_width_px=1000,  # Output will always be 1000 x 1294 px
        )
        cv2.imwrite(f"calibrated_{smallname}", result)
    except ValueError:
        print(fname,"no QR")
        result=ones((10,10))


    figure()
    subplot(1,2,1)
    imshow(result)

    subplot(1,2,2)
    im=imread(fname)
    imshow(im)


    title(fname)


# In[ ]:




