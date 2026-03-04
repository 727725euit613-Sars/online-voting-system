import cv2
import os
import numpy as np
import mediapipe as mp
from deepface import DeepFace

# ================================
# SETTINGS
# ================================
TEMP_IMAGE = "temp_capture.jpg"
THRESHOLD = 0.35  # ArcFace cosine threshold


# ================================
# CAPTURE IMAGE FROM CAMERA
# ================================
def capture_image():

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera not working")
        return None

    print("Press SPACE to capture image")
    print("Press ESC to exit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.imshow("Camera", frame)

        key = cv2.waitKey(1)

        if key == 32:  # SPACE key
            cv2.imwrite(TEMP_IMAGE, frame)
            print("Image captured")
            break

        if key == 27:  # ESC
            cap.release()
            cv2.destroyAllWindows()
            return None

    cap.release()
    cv2.destroyAllWindows()

    return TEMP_IMAGE


# ================================
# CHECK IF FACE EXISTS (MediaPipe)
# ================================
def detect_face(image_path):

    mp_face = mp.solutions.face_detection
    face_detection = mp_face.FaceDetection()

    img = cv2.imread(image_path)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    results = face_detection.process(rgb)

    if results.detections:
        return True
    else:
        return False


# ================================
# GENERATE EMBEDDING (ArcFace)
# ================================
def generate_embedding(image_path):

    try:
        embedding = DeepFace.represent(
            img_path=image_path,
            model_name="ArcFace",
            enforce_detection=True
        )[0]["embedding"]

        return np.array(embedding)

    except Exception as e:
        print("Embedding error:", e)
        return None


# ================================
# COMPARE EMBEDDINGS
# ================================
def compare_embeddings(emb1, emb2):

    emb1 = np.array(emb1)
    emb2 = np.array(emb2)

    cosine_similarity = np.dot(emb1, emb2) / (
        np.linalg.norm(emb1) * np.linalg.norm(emb2)
    )

    distance = 1 - cosine_similarity

    return distance


# ================================
# VERIFY FACE
# ================================
def verify_face(stored_embedding):

    image_path = capture_image()

    if image_path is None:
        return False

    if not detect_face(image_path):
        print("No face detected")
        return False

    new_embedding = generate_embedding(image_path)

    if new_embedding is None:
        return False

    distance = compare_embeddings(new_embedding, stored_embedding)

    print("Distance:", distance)

    if distance < THRESHOLD:
        return True
    else:
        return False