import cv2
import face_recognition
import numpy as np
import json

from db import get_connection

# ---------------- LOAD USERS FROM DATABASE ----------------

conn = get_connection()
cursor = conn.cursor()

cursor.execute(
    "SELECT name, department, face_encoding FROM users"
)

users = cursor.fetchall()

cursor.close()
conn.close()

# ---------------- STORE ENCODINGS ----------------

known_encodings = []
known_names = []
known_departments = []

for user in users:

    name, department, encoding_str = user

    known_encodings.append(
        np.array(json.loads(encoding_str))
    )

    known_names.append(name)

    known_departments.append(
        department
    )

# ---------------- START WEBCAM ----------------

camera = cv2.VideoCapture(0)

while True:

    success, frame = camera.read()

    if not success:
        break

    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    face_locations = face_recognition.face_locations(
        rgb_frame
    )

    face_encodings = face_recognition.face_encodings(
        rgb_frame,
        face_locations
    )

    for face_encoding, face_location in zip(
        face_encodings,
        face_locations
    ):

        top, right, bottom, left = face_location

        name = "Unknown"
        department = ""

        distances = face_recognition.face_distance(
            known_encodings,
            face_encoding
        )

        if len(distances) > 0:

            best_match = np.argmin(
                distances
            )

            if distances[best_match] < 0.45:

                name = known_names[
                    best_match
                ]

                department = known_departments[
                    best_match
                ]

        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"{name} - {department}",
            (left, top - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    cv2.imshow(
        "Face Recognition",
        frame
    )

    if cv2.waitKey(1) == 27:
        break

camera.release()
cv2.destroyAllWindows()