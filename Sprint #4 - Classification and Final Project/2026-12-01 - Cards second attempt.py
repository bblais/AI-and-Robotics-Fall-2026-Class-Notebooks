#!/usr/bin/env python
# coding: utf-8

# # First attempt (doesn't work)
# 
# > gemini 4 hydrogen model
# > I have images of cards organized in the attached folder structure. first step is I want to read all the images, crop to where the cards are and resize them to a common size.

# In[1]:


import math
from pathlib import Path
import cv2
import numpy as np
import matplotlib.pyplot as plt

INPUT_DIR = Path("my_cards_2")
TARGET_WIDTH = 480
TARGET_HEIGHT = 670

def order_points(pts):
    """Orders 4 corner points: top-left, top-right, bottom-right, bottom-left."""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]

    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def extract_and_resize_card(image_path, width, height):
    img = cv2.imread(str(image_path))
    if img is None:
        return None

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None

    largest_contour = max(contours, key=cv2.contourArea)
    peri = cv2.arcLength(largest_contour, True)
    approx = cv2.approxPolyDP(largest_contour, 0.02 * peri, True)

    if len(approx) == 4:
        pts = order_points(approx.reshape(4, 2))
        dst = np.array([
            [0, 0],
            [width - 1, 0],
            [width - 1, height - 1],
            [0, height - 1]
        ], dtype="float32")

        matrix = cv2.getPerspectiveTransform(pts, dst)
        return cv2.warpPerspective(img, matrix, (width, height))

    x, y, w, h = cv2.boundingRect(largest_contour)
    cropped = img[y:y+h, x:x+w]
    return cv2.resize(cropped, (width, height), interpolation=cv2.INTER_AREA)

def preview_in_memory(cols=10):
    image_paths = sorted(INPUT_DIR.rglob("*.jpg"))
    results = []  # Holds tuples of (label, rgb_image_array)

    for img_path in image_paths:
        processed = extract_and_resize_card(img_path, TARGET_WIDTH, TARGET_HEIGHT)
        label = f"{img_path.parent.name}/{img_path.name}"

        if processed is not None:
            rgb = cv2.cvtColor(processed, cv2.COLOR_BGR2RGB)
            results.append((label, rgb))
        else:
            print(f"Failed to detect card: {label}")

    if not results:
        print("No images processed.")
        return

    rows = math.ceil(len(results) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 1.5, rows * 2.1))
    axes = axes.flatten()

    for i, (label, img_rgb) in enumerate(results):
        axes[i].imshow(img_rgb)
        axes[i].set_title(label, fontsize=8, pad=3)
        axes[i].axis("off")

    for j in range(len(results), len(axes)):
        axes[j].axis("off")

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    preview_in_memory(cols=10)


# # Using RBG values along a slice in the middle to crop
# 
# > gemini hydrogen 4 model
# > that didn't work. let's try another. I can do: R,G,B=[im[400,:,_] for _ in range(3)] and look to see when the RGB are all within, say, 20 of each other coming in from the start of the array, then again coming in from the end of the array to find where it goes white. then trim between those two locations.

# In[2]:


from pathlib import Path
import cv2
import numpy as np
import matplotlib.pyplot as plt

INPUT_DIR = Path("my_cards_2")
TARGET_WIDTH = 200
TARGET_HEIGHT = 280
IMAGES_PER_FOLDER = 2

def order_points(pts):
    """Orders 4 corner points: top-left, top-right, bottom-right, bottom-left."""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]

    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect


def find_span(line_rgb, max_spread=20, min_brightness=110, run_length=10):
    """
    Scans inward from both ends of a 1D pixel line (shape: N x 3).
    Finds the first and last indices where a consecutive run of `run_length` pixels
    have R, G, B within `max_spread` of each other and brightness >= `min_brightness`.
    """
    # Convert to int16 to avoid uint8 overflow/underflow during subtraction
    pixels = line_rgb.astype(np.int16)

    # Spread between highest and lowest RGB channel at each pixel
    spread = np.ptp(pixels, axis=1)  # max(R,G,B) - min(R,G,B)
    brightness = pixels.mean(axis=1)

    is_white = (spread <= max_spread) & (brightness >= min_brightness)

    # Require `run_length` consecutive white pixels so wood specks don't trigger early
    kernel = np.ones(run_length, dtype=int)
    valid_runs = np.convolve(is_white.astype(int), kernel, mode="same") >= run_length

    indices = np.where(valid_runs)[0]
    if len(indices) == 0:
        return 0, len(line_rgb)

    # Pad back out by half the run_length so we don't clip the outer border
    pad = run_length // 2
    start = max(0, indices[0] - pad)
    end = min(len(line_rgb), indices[-1] + pad)
    return start, end

def process_image(img, width, height):
    """Crops using horizontal and vertical RGB-spread scans, then resizes."""
    h, w, _ = img.shape

    # Scan horizontally across a middle row (e.g., y = 400 or h // 2)
    sample_y = min(400, h // 2)
    x_start, x_end = find_span(img[sample_y, :, :], max_spread=20, min_brightness=110)

    # Scan vertically along the horizontal midpoint of the detected card
    sample_x = (x_start + x_end) // 2
    y_start, y_end = find_span(img[:, sample_x, :], max_spread=20, min_brightness=110)

    # Safety check in case a scan collapses
    if (x_end - x_start) < 50 or (y_end - y_start) < 50:
        return None

    cropped = img[y_start:y_end, x_start:x_end]
    return cv2.resize(cropped, (width, height), interpolation=cv2.INTER_AREA)



def compare_first_n_per_folder(n=2, pairs_per_row=4):
    # Collect the first `n` images from each sorted subfolder (2C, 2D, 2H...)
    subfolders = sorted([f for f in INPUT_DIR.iterdir() if f.is_dir()])
    comparisons = []  # Holds (label, orig_rgb, proc_rgb)

    for folder in subfolders:
        images = sorted(folder.glob("*.jpg"))[:n]
        for img_path in images:
            orig_bgr = cv2.imread(str(img_path))
            if orig_bgr is None:
                continue

            proc_bgr = process_image(orig_bgr, TARGET_WIDTH, TARGET_HEIGHT)
            label = f"{folder.name}/{img_path.name}"

            orig_rgb = cv2.cvtColor(orig_bgr, cv2.COLOR_BGR2RGB)
            proc_rgb = (
                cv2.cvtColor(proc_bgr, cv2.COLOR_BGR2RGB)
                if proc_bgr is not None
                else np.zeros((TARGET_HEIGHT, TARGET_WIDTH, 3), dtype=np.uint8)
            )
            comparisons.append((label, orig_rgb, proc_rgb))

    if not comparisons:
        print("No images found.")
        return

    # Each comparison takes 2 columns: [Original | Processed]
    total_cols = pairs_per_row * 2
    total_rows = int(np.ceil(len(comparisons) / pairs_per_row))

    fig, axes = plt.subplots(
        total_rows, total_cols,
        figsize=(total_cols * 1.8, total_rows * 2.2)
    )
    axes = np.atleast_2d(axes)

    for idx, (label, orig_rgb, proc_rgb) in enumerate(comparisons):
        row = idx // pairs_per_row
        col_orig = (idx % pairs_per_row) * 2
        col_proc = col_orig + 1

        axes[row, col_orig].imshow(orig_rgb)
        axes[row, col_orig].set_title(f"{label} (Orig)", fontsize=7, pad=2)
        axes[row, col_orig].axis("off")

        axes[row, col_proc].imshow(proc_rgb)
        axes[row, col_proc].set_title("Cropped", fontsize=7, pad=2)
        axes[row, col_proc].axis("off")

    # Hide unused subplot slots on the final row
    for empty_idx in range(len(comparisons), total_rows * pairs_per_row):
        row = empty_idx // pairs_per_row
        col_orig = (empty_idx % pairs_per_row) * 2
        axes[row, col_orig].axis("off")
        axes[row, col_orig + 1].axis("off")

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    compare_first_n_per_folder(n=IMAGES_PER_FOLDER, pairs_per_row=4)


# In[7]:


from pylab import *


# In[8]:


fname='my_cards_2/7C/photo_1.jpg'
im=imread(fname)
imshow(im)


# In[9]:


im.shape


# In[10]:


R,G,B=[im[400,:,_] for _ in range(3)]


# In[11]:


plot(R,'r')
plot(G,'g')
plot(B,'b')


# In[14]:


orig_bgr = cv2.imread(str(fname))
proc_bgr = process_image(orig_bgr, TARGET_WIDTH, TARGET_HEIGHT)
orig_rgb = cv2.cvtColor(orig_bgr, cv2.COLOR_BGR2RGB)
proc_rgb = cv2.cvtColor(proc_bgr, cv2.COLOR_BGR2RGB)
subplot(1,2,1)
imshow(orig_rgb)
subplot(1,2,2)
imshow(proc_rgb)


# In[ ]:





# In[ ]:





# # Put it together with classifying (nearest neighbor)
# 
# > Model gemini 4 hydrogen
# > 
# > the current code is below, and it crops well. now I want to use the first two (cropped) images as a data set to classify future (cropped) images. I want to be able to take a picture, crop the image so it just shows the card, and then classify. use the rest of the images as a test set -- and give a percent error since the folders have the card names.
# 
# 

# In[5]:


from pathlib import Path
import cv2
import numpy as np

INPUT_DIR = Path("my_cards_2")
TARGET_WIDTH = 200
TARGET_HEIGHT = 280
TRAIN_PER_FOLDER = 2

def find_span(line_rgb, max_spread=20, min_brightness=110, run_length=10):
    pixels = line_rgb.astype(np.int16)
    spread = np.ptp(pixels, axis=1)
    brightness = pixels.mean(axis=1)
    is_white = (spread <= max_spread) & (brightness >= min_brightness)

    kernel = np.ones(run_length, dtype=int)
    valid_runs = np.convolve(is_white.astype(int), kernel, mode="same") >= run_length

    indices = np.where(valid_runs)[0]
    if len(indices) == 0:
        return 0, len(line_rgb)

    pad = run_length // 2
    start = max(0, indices[0] - pad)
    end = min(len(line_rgb), indices[-1] + pad)
    return start, end

def process_image(img, width=TARGET_WIDTH, height=TARGET_HEIGHT):
    """Crops using horizontal and vertical RGB-spread scans, then resizes."""
    h, w, _ = img.shape
    sample_y = min(400, h // 2)
    x_start, x_end = find_span(img[sample_y, :, :], max_spread=20, min_brightness=110)

    sample_x = (x_start + x_end) // 2
    y_start, y_end = find_span(img[:, sample_x, :], max_spread=20, min_brightness=110)

    if (x_end - x_start) < 50 or (y_end - y_start) < 50:
        return None

    cropped = img[y_start:y_end, x_start:x_end]
    return cv2.resize(cropped, (width, height), interpolation=cv2.INTER_AREA)

def extract_features(card_bgr):
    """
    Creates a normalized edge + color feature vector resistant to glare.
    """
    # 1. Edge structure (captures rank & suit shapes regardless of lighting)
    gray = cv2.cvtColor(card_bgr, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    norm_gray = clahe.apply(gray)

    # Downsample slightly to tolerate minor 1-2px crop shifts
    small_gray = cv2.resize(norm_gray, (100, 140), interpolation=cv2.INTER_AREA)
    gx = cv2.Sobel(small_gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(small_gray, cv2.CV_32F, 0, 1, ksize=3)
    edges = cv2.magnitude(gx, gy)
    edges /= (np.linalg.norm(edges) + 1e-6)

    # 2. Red-vs-Black ink signal (distinguishes Hearts/Diamonds from Spades/Clubs)
    b, g, r = cv2.split(cv2.resize(card_bgr, (100, 140), interpolation=cv2.INTER_AREA))
    redness = (r.astype(np.float32) - b.astype(np.float32))
    redness /= (np.linalg.norm(redness) + 1e-6)

    return np.concatenate([edges.flatten(), 0.5 * redness.flatten()])

def build_reference_set(input_dir=INPUT_DIR, n_train=TRAIN_PER_FOLDER):
    """Loads the first `n_train` images per folder into memory as templates."""
    subfolders = sorted([f for f in input_dir.iterdir() if f.is_dir()])
    ref_features = []
    ref_labels = []

    for folder in subfolders:
        train_paths = sorted(folder.glob("*.jpg"))[:n_train]
        for img_path in train_paths:
            img = cv2.imread(str(img_path))
            cropped = process_image(img)
            if cropped is None:
                continue

            # Store both upright (0 deg) and flipped (180 deg) templates
            for angle in (None, cv2.ROTATE_180):
                oriented = cropped if angle is None else cv2.rotate(cropped, angle)
                ref_features.append(extract_features(oriented))
                ref_labels.append(folder.name)

    return np.array(ref_features), np.array(ref_labels)

def predict_card(cropped_bgr, ref_features, ref_labels):
    """Classifies a single cropped card against the in-memory reference templates."""
    feat = extract_features(cropped_bgr)
    # Euclidean distance to all reference templates
    dists = np.linalg.norm(ref_features - feat, axis=1)
    best_idx = np.argmin(dists)
    return ref_labels[best_idx], dists[best_idx]

def classify_new_photo(image_path, ref_features, ref_labels):
    """End-to-end helper for a newly taken photo."""
    img = cv2.imread(str(image_path))
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")

    cropped = process_image(img)
    if cropped is None:
        raise RuntimeError("Could not detect card boundaries in photo.")

    label, distance = predict_card(cropped, ref_features, ref_labels)
    return label, distance, cropped

def evaluate_test_set(input_dir=INPUT_DIR, n_train=TRAIN_PER_FOLDER):
    ref_features, ref_labels = build_reference_set(input_dir, n_train)
    print(f"Loaded {len(ref_labels)} reference templates across {len(set(ref_labels))} classes.")

    subfolders = sorted([f for f in input_dir.iterdir() if f.is_dir()])
    total_tested = 0
    errors = 0
    misclassified = []

    for folder in subfolders:
        test_paths = sorted(folder.glob("*.jpg"))[n_train:]
        true_label = folder.name

        for img_path in test_paths:
            img = cv2.imread(str(img_path))
            cropped = process_image(img)
            if cropped is None:
                print(f"Crop failed on {true_label}/{img_path.name}")
                continue

            pred_label, dist = predict_card(cropped, ref_features, ref_labels)
            total_tested += 1

            if pred_label != true_label:
                errors += 1
                misclassified.append((f"{true_label}/{img_path.name}", pred_label, dist))

    error_rate = (errors / total_tested * 100) if total_tested > 0 else 0.0
    print(f"\nTested: {total_tested} images | Errors: {errors} | Percent Error: {error_rate:.2f}%")

    if misclassified:
        print("\nMisclassified examples:")
        for path_str, pred, dist in misclassified:
            print(f"  {path_str} -> Predicted: {pred} (dist: {dist:.3f})")

    return ref_features, ref_labels

if __name__ == "__main__":
    # 1. Build dataset from first 2 images and evaluate on the rest
    ref_X, ref_y = evaluate_test_set()

    # 2. Example usage for classifying any future photo:
    # predicted_card, dist, cropped_img = classify_new_photo("path/to/new_photo.jpg", ref_X, ref_y)
    # print(f"New photo classified as: {predicted_card}")


# In[ ]:




