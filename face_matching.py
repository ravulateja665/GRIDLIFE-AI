
import cv2
from pathlib import Path

# Model file locations
BASE_DIR = Path(__file__).resolve().parent
YUNET_MODEL = BASE_DIR / "models" / "face_detection_yunet_2023mar.onnx"
SFACE_MODEL = BASE_DIR / "models" / "face_recognition_sface_2021dec.onnx"

# Similarity threshold: starting value; validate with your own data
SIMILARITY_THRESHOLD = 0.363


def get_face_feature(image_path, detector, recognizer):
    image = cv2.imread(str(image_path))

    if image is None:
        return None

    height, width = image.shape[:2]
    detector.setInputSize((width, height))

    _, faces = detector.detect(image)

    if faces is None or len(faces) != 1:
        return None

    aligned_face = recognizer.alignCrop(image, faces[0])
    feature = recognizer.feature(aligned_face)

    return feature


def recognize_person(query_image_path, users):
    # Check model files
    if not YUNET_MODEL.exists():
        return None, f"YuNet model not found: {YUNET_MODEL}"

    if not SFACE_MODEL.exists():
        return None, f"SFace model not found: {SFACE_MODEL}"

    try:
        detector = cv2.FaceDetectorYN.create(
            str(YUNET_MODEL),
            "",
            (320, 320),
            0.9,
            0.3,
            5000
        )

        recognizer = cv2.FaceRecognizerSF.create(
            str(SFACE_MODEL),
            ""
        )

        query_feature = get_face_feature(
            query_image_path, detector, recognizer
        )

        if query_feature is None:
            return None, "Could not find exactly one clear face in the uploaded image."

        best_user = None
        best_score = -1

        for user in users:
            # Expected database tuple:
            # (id, name, city, photo_path, consent)
            user_id, name, city, photo_path, consent = user

            if not consent or not photo_path:
                continue

            if not Path(photo_path).exists():
                continue

            known_feature = get_face_feature(
                photo_path, detector, recognizer
            )

            if known_feature is None:
                continue

            score = recognizer.match(
                query_feature,
                known_feature,
                cv2.FaceRecognizerSF_FR_COSINE
            )

            if score > best_score:
                best_score = score
                best_user = user

        if best_user is not None and best_score >= SIMILARITY_THRESHOLD:
            return best_user, (
                f"Possible match: {best_user[1]} "
                f"(similarity: {best_score:.3f}). "
                "This is not proof of identity."
            )

        return None, (
            f"No sufficiently similar registered face found. "
            f"Best similarity: {best_score:.3f}"
            if best_score >= 0 else
            "No usable registered face images were available."
        )

    except Exception as error:
        return None, f"Face recognition error: {error}"
