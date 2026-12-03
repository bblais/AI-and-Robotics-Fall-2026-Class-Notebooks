#!/usr/bin/env python
# coding: utf-8

# In[1]:


import cv2
import numpy as np

CARD_WIDTH = 200
CARD_HEIGHT = 300

def order_points(pts):
    """Orders 4 contour points: top-left, top-right, bottom-right, bottom-left."""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def extract_warped_card(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Threshold to isolate the bright white card from the darker background
    _, thresh = cv2.threshold(blur, 160, 255, cv2.THRESH_BINARY)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None

    # Grab the largest contour by area
    largest = max(contours, key=cv2.contourArea)
    peri = cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, 0.02 * peri, True)

    if len(approx) != 4:
        return None

    pts = order_points(approx.reshape(4, 2))
    dst = np.array([
        [0, 0],
        [CARD_WIDTH - 1, 0],
        [CARD_WIDTH - 1, CARD_HEIGHT - 1],
        [0, CARD_HEIGHT - 1]
    ], dtype="float32")

    matrix = cv2.getPerspectiveTransform(pts, dst)
    warped = cv2.warpPerspective(gray, matrix, (CARD_WIDTH, CARD_HEIGHT))
    return warped


# In[2]:


def extract_corner_regions(warped_gray):
    # Crop the top-left index zone
    corner = warped_gray[5:95, 4:38]

    # Invert binary threshold so dark ink becomes white (255) on black (0)
    _, corner_bin = cv2.threshold(corner, 140, 255, cv2.THRESH_BINARY_INV)

    rank_roi = corner_bin[0:45, :]
    suit_roi = corner_bin[45:90, :]

    return crop_to_content(rank_roi, (32, 40)), crop_to_content(suit_roi, (32, 32))

def crop_to_content(binary_roi, target_size):
    """Tightly bounds white pixels (ink) and resizes to match template dimensions."""
    coords = cv2.findNonZero(binary_roi)
    if coords is None:
        return np.zeros((target_size[1], target_size[0]), dtype=np.uint8)
    x, y, w, h = cv2.boundingRect(coords)
    cropped = binary_roi[y:y+h, x:x+w]
    return cv2.resize(cropped, target_size)


# In[9]:


import os
import glob

def load_templates(folder):
    templates = {}
    for path in glob.glob(os.path.join(folder, "*.jpg")):
        name = os.path.splitext(os.path.basename(path))[0]
        templates[name] = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    return templates

def match_best(roi, templates):
    best_name = None
    best_score = -1.0
    for name, tmpl in templates.items():
        res = cv2.matchTemplate(roi, tmpl, cv2.TM_CCOEFF_NORMED)
        score = res[0][0]
        if score > best_score:
            best_score = score
            best_name = name
    return best_name, best_score

# --- Main Execution ---
rank_templates = load_templates("card_recognizer/templates/ranks")
suit_templates = load_templates("card_recognizer/templates/suits")

img = cv2.imread("test_images/3C/photo_1.jpg")
warped = extract_warped_card(img)

if warped is not None:
    rank_roi, suit_roi = extract_corner_regions(warped)
    rank, r_conf = match_best(rank_roi, rank_templates)
    suit, s_conf = match_best(suit_roi, suit_templates)
    print(f"Detected: {rank} of {suit} (conf: {r_conf:.2f}, {s_conf:.2f})")


# In[10]:


rank_templates


# In[ ]:




