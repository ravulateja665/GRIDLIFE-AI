
import AI_PERSON_IDENTIFICATION.face_recognition as face_recognition
import numpy as np
from pathlib import Path


def get_face_encoding(image_path):
    """
    Generate a face encoding from a photograph.
    Returns None if exactly one face is not detected.
    """
    try:
        image = face_recognition.load_image_file(image_path)

        encodings = face_recognition.face_encodings(image)

        if len(encodings) != 1:
            return None

        return encodings[0]

    except Exception as error:
        print("Encoding error:", error)
        return None


def recognize_person(query_image_path, users, tolerance=0.50):
    """
    Compare an uploaded photograph against consented
    registered user photographs.

    users: database records containing
    (id, name, city, photo_path, consent)
    """

    query_encoding = get_face_encoding(query_image_path)

    if query_encoding is None:
        return None, "Please upload a photograph containing exactly one detectable face."

    known_encodings = []
    known_users = []

    for user in users:
        user_id, name, city, photo_path, consent = user

        if consent != 1:
            continue

        if not Path(photo_path).is_file():
            continue

        encoding = get_face_encoding(photo_path)

        if encoding is not None:
            known_encodings.append(encoding)
            known_users.append(user)

    if not known_encodings:
        return None, "No valid consented registered face profiles found."

    distances = face_recognition.face_distance(
        known_encodings,
        query_encoding
    )

    best_index = int(np.argmin(distances))
    best_distance = float(distances[best_index])

    if best_distance <= tolerance:
        return known_users[best_index], (
            f"Possible match found. Face distance: {best_distance:.3f}"
        )

    return None, "No Match Found."
