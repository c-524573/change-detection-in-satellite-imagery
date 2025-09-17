import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import rasterio

def load_image(file):
    with rasterio.open(file) as img:
        r = img.read(1)
        g = img.read(2)
        b = img.read(3)

        image = np.dstack((r, g, b))
        image = image.astype(np.float32)
        image = image / 255
    return image

def change_vector_analysis(img_old, img_new):
    assert img_old.shape == img_new.shape, 'Images: \'img_old\' and \'img_new\' must be the same size.'

    delta = img_new - img_old

    mag = np.sqrt(delta**2)
    mag_norm = (mag - mag.min()) / (mag.max() - mag.min() + 1e-9)

    return mag_norm

def threshold_filter(img, threshold=0.5):
    filtered = np.zeros(img.shape)

    for i in range(img.shape[0]):
        for j in range(img.shape[1]):
            avg = np.sum(img[i, j]) / 3
            if avg > threshold:
                filtered[i, j] = img[i, j]
            else:
                filtered[i, j] = [0, 0, 0]
    
    return filtered

def paint_change(img, delta):
    assert img.shape == delta.shape, 'Images: \'img\' and \'delta\' must be the same size.'

    updated = np.zeros(img.shape)

    for i in range(img.shape[0]):
        for j in range(img.shape[1]):
            if np.sum(delta[i, j]) != 0:
                updated[i, j] = [1, 0, 0]
            else:
                updated[i, j] = img[i, j]
                
    return updated

st.title('Change Detection in Satellite Imagery')

# Input Elements
old_file = st.file_uploader('Upload older image:', accept_multiple_files=False)
new_file = st.file_uploader('Upload newer image:', accept_multiple_files=False)
threshold = st.slider('Select a detection threshold:', max_value=1., min_value=0., value=0.4, step=0.01)

if st.button('Run'):
    img_old = load_image(old_file)
    img_new = load_image(new_file)

    # Calculate
    mag_norm = change_vector_analysis(img_old, img_new)
    delta = threshold_filter(mag_norm, threshold=threshold)
    updated = paint_change(img_old, delta)

    st.image(updated)