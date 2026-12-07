
import cv2
import numpy as np


def detect_faces(image_array):
    """
    Detect faces in an uploaded RGB image.
    Returns the image with face rectangles and the face count.
    """

    if image_array is None:
        raise ValueError("No image provided.")

    image = np.asarray(image_array)

    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Please provide a valid RGB image.")

    # Convert RGB image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    # Load OpenCV Haar Cascade model
    cascade_path = (
        cv2.data.haarcascades
        + "haarcascade_frontalface_default.xml"
    )

    face_cascade = cv2.CascadeClassifier(cascade_path)

    if face_cascade.empty():
        raise RuntimeError("Could not load face detection model.")

    # Detect faces
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    # Draw rectangles
    result = image.copy()

    for (x, y, w, h) in faces:
        cv2.rectangle(
            result,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            3
        )

    return result, len(faces)



