#!/usr/bin/env python
# coding: utf-8

# # Using CV2 qr code with 2 QR codes
# 
# doesn't work well (better solution below with zbar)

# In[1]:


import cv2
import numpy as np


def order_corners(pts: np.ndarray) -> np.ndarray:
    """Orders 4 corner points as [Top-Left, Top-Right, Bottom-Right, Bottom-Left]."""
    rect = np.zeros((4, 2), dtype=np.float32)
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]  # Top-Left
    rect[2] = pts[np.argmax(s)]  # Bottom-Right

    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]  # Top-Right
    rect[3] = pts[np.argmax(diff)]  # Bottom-Left
    return rect


def detect_two_qrs(gray: np.ndarray) -> list[np.ndarray]:
    """Detects multiple QR codes, trying 1x and 2x upscaled images if needed."""
    detector = cv2.QRCodeDetector()

    for scale in (1.0, 2.0, 3.0):
        if scale == 1.0:
            scaled = gray
        else:
            scaled = cv2.resize(
                gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC
            )

        retval, decoded_info, points, _ = detector.detectAndDecodeMulti(scaled)
        if retval and points is not None and len(points) >= 2:
            # Rescale coordinates back to original image resolution
            return [pts.astype(np.float32) / scale for pts in points[:2]]

    raise ValueError(
        f"Expected 2 QR codes, found fewer. Try installing 'pyzbar' for harder angles."
    )


def calibrate_two_qr_board(
    image_path: str,
    qr_size_mm: float = 20.0,
    tl_margin_mm: tuple[float, float] = (2.0, 2.0),
    br_margin_mm: tuple[float, float] = (2.0, 2.0),
    board_size_mm: tuple[float, float] = (215.9, 279.4),  # US Letter
    output_width_px: int = 1000,
) -> np.ndarray:
    """Calibrates and crops the board using two opposite-corner QR codes

    (Top-Left and Bottom-Right) via an 8-point homography.
    """
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Could not load {image_path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 1. Detect both QR codes (with automatic upscaling for small stickers)
    raw_qrs = detect_two_qrs(gray)

    # 2. Order corners of each QR code and refine to sub-pixel accuracy
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.001)
    ordered_qrs = []
    for pts in raw_qrs:
        ordered = order_corners(pts)
        refined = cv2.cornerSubPix(gray, ordered, (5, 5), (-1, -1), criteria)
        ordered_qrs.append(refined)

    # 3. Identify which QR is Top-Left vs Bottom-Right by center (x + y)
    ordered_qrs.sort(key=lambda q: q[:, 0].mean() + q[:, 1].mean())
    tl_qr_src, br_qr_src = ordered_qrs[0], ordered_qrs[1]

    # Stack all 8 source corner points
    src_pts = np.vstack([tl_qr_src, br_qr_src])

    # 4. Build matching 8 target corner points in physical-to-pixel coordinates
    px_per_mm = output_width_px / board_size_mm[0]
    out_w = output_width_px
    out_h = int(round(board_size_mm[1] * px_per_mm))
    qr_px = qr_size_mm * px_per_mm

    # Top-Left QR target box
    x_tl = tl_margin_mm[0] * px_per_mm
    y_tl = tl_margin_mm[1] * px_per_mm
    tl_qr_dst = np.array(
        [
            [x_tl, y_tl],
            [x_tl + qr_px, y_tl],
            [x_tl + qr_px, y_tl + qr_px],
            [x_tl, y_tl + qr_px],
        ],
        dtype=np.float32,
    )

    # Bottom-Right QR target box (measured inward from bottom-right edge)
    x_br = (board_size_mm[0] - br_margin_mm[0] - qr_size_mm) * px_per_mm
    y_br = (board_size_mm[1] - br_margin_mm[1] - qr_size_mm) * px_per_mm
    br_qr_dst = np.array(
        [
            [x_br, y_br],
            [x_br + qr_px, y_br],
            [x_br + qr_px, y_br + qr_px],
            [x_br, y_br + qr_px],
        ],
        dtype=np.float32,
    )

    dst_pts = np.vstack([tl_qr_dst, br_qr_dst])

    # 5. Compute 8-point homography and warp/crop to exact board bounds
    H, _ = cv2.findHomography(src_pts, dst_pts, method=0)
    return cv2.warpPerspective(img, H, (out_w, out_h))



# In[2]:


from pylab import *
import os


# In[3]:


from glob import glob
fnames=glob('qr_test_boards/*.jpeg')
print(fnames)


# In[4]:


for fname in fnames:
    base,smallname=os.path.split(fname)
    # Measure your actual sticker size and paper dimensions with a ruler once:
    try:
        result = calibrate_two_qr_board(
            image_path=fname,
            qr_size_mm=20.0,  # Side length of each QR sticker
            tl_margin_mm=(2.0, 2.0),  # Top-left sticker offset from top/left paper edges
            br_margin_mm=(
                2.0,
                2.0,
            ),  # Bottom-right sticker offset from bottom/right paper edges
            board_size_mm=(215.9, 279.4),  # Paper width x height in mm
            output_width_px=1000,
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


# # Using zbar/pyzbar
# 
# If OpenCV still misses one of the two codes on certain angles: Install pyzbar (pip install pyzbar + brew install zbar on macOS or apt install libzbar0 on Linux)—pyzbar.decode() finds both QR codes in IMG_2193.jpg on the first pass without needing upscaling.  pyzbar works on Windows, and unlike macOS or Linux, the Windows wheel (pip install pyzbar) already bundles the required libzbar-64.dll and libiconv.dll files inside the package.
# 
# 

# In[5]:


import cv2
import numpy as np
from pyzbar.pyzbar import ZBarSymbol, decode


def order_corners(pts: np.ndarray) -> np.ndarray:
    """Orders 4 corner points as [Top-Left, Top-Right, Bottom-Right, Bottom-Left]."""
    rect = np.zeros((4, 2), dtype=np.float32)

    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]  # Top-Left
    rect[2] = pts[np.argmax(s)]  # Bottom-Right

    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]  # Top-Right
    rect[3] = pts[np.argmax(diff)]  # Bottom-Left

    return rect


def detect_two_qrs_pyzbar(gray: np.ndarray) -> list[np.ndarray]:
    """Detects QR codes using pyzbar and returns their 4-point polygons."""
    results = decode(gray, symbols=[ZBarSymbol.QRCODE])
    if len(results) < 2:
        raise ValueError(f"Expected 2 QR codes, found {len(results)}.")

    qr_polygons = []
    for item in results:
        pts = np.array([[p.x, p.y] for p in item.polygon], dtype=np.float32)
        if len(pts) == 4:
            qr_polygons.append(pts)

    if len(qr_polygons) < 2:
        raise ValueError("Could not extract 4-corner polygons for both QR codes.")

    return qr_polygons[:2]


def calibrate_two_qr_board(
    image_path: str,
    qr_size_mm: float = 20.0,
    tl_margin_mm: tuple[float, float] = (2.0, 2.0),
    br_margin_mm: tuple[float, float] = (2.0, 2.0),
    board_size_mm: tuple[float, float] = (215.9, 279.4),  # US Letter
    output_width_px: int = 1000,
) -> np.ndarray:
    """Calibrates and crops a game board using two opposite-corner QR codes

    (Top-Left and Bottom-Right) detected via pyzbar.
    """
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Could not load {image_path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 1. Detect both QR codes with pyzbar
    raw_qrs = detect_two_qrs_pyzbar(gray)

    # 2. Order corners and refine to sub-pixel precision
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.001)
    ordered_qrs = []
    for pts in raw_qrs:
        ordered = order_corners(pts)
        refined = cv2.cornerSubPix(gray, ordered, (5, 5), (-1, -1), criteria)
        ordered_qrs.append(refined)

    # 3. Sort QR codes so index 0 is Top-Left and index 1 is Bottom-Right
    ordered_qrs.sort(key=lambda q: q[:, 0].mean() + q[:, 1].mean())
    tl_qr_src, br_qr_src = ordered_qrs[0], ordered_qrs[1]

    # Combine all 8 source corner points
    src_pts = np.vstack([tl_qr_src, br_qr_src])

    # 4. Calculate target pixel coordinates from physical board dimensions
    px_per_mm = output_width_px / board_size_mm[0]
    out_w = output_width_px
    out_h = int(round(board_size_mm[1] * px_per_mm))
    qr_px = qr_size_mm * px_per_mm

    # Top-Left QR target box
    x_tl = tl_margin_mm[0] * px_per_mm
    y_tl = tl_margin_mm[1] * px_per_mm
    tl_qr_dst = np.array(
        [
            [x_tl, y_tl],
            [x_tl + qr_px, y_tl],
            [x_tl + qr_px, y_tl + qr_px],
            [x_tl, y_tl + qr_px],
        ],
        dtype=np.float32,
    )

    # Bottom-Right QR target box
    x_br = (board_size_mm[0] - br_margin_mm[0] - qr_size_mm) * px_per_mm
    y_br = (board_size_mm[1] - br_margin_mm[1] - qr_size_mm) * px_per_mm
    br_qr_dst = np.array(
        [
            [x_br, y_br],
            [x_br + qr_px, y_br],
            [x_br + qr_px, y_br + qr_px],
            [x_br, y_br + qr_px],
        ],
        dtype=np.float32,
    )

    dst_pts = np.vstack([tl_qr_dst, br_qr_dst])

    # 5. Compute 8-point homography and warp/crop to exact board dimensions
    H, _ = cv2.findHomography(src_pts, dst_pts, method=0)
    return cv2.warpPerspective(img, H, (out_w, out_h))


# In[6]:


for fname in fnames:
    base,smallname=os.path.split(fname)
    # Measure your actual sticker size and paper dimensions with a ruler once:
    try:
        result = calibrate_two_qr_board(
            image_path=fname,
            qr_size_mm=20.0,  # Side length of each QR sticker
            tl_margin_mm=(2.0, 2.0),  # Top-left sticker offset from top/left paper edges
            br_margin_mm=(
                2.0,
                2.0,
            ),  # Bottom-right sticker offset from bottom/right paper edges
            board_size_mm=(215.9, 279.4),  # Paper width x height in mm
            output_width_px=1000,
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




