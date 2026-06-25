import webbrowser
import cv2
import face_recognition
import numpy as np
import json

from datetime import date
from db import get_connection

# ---------------- LOAD USERS ----------------

conn = get_connection()
cursor = conn.cursor()

cursor.execute("""
    SELECT
        name,
        department,
        face_encoding,
        employee_type,
        end_date
    FROM users
""")

users = cursor.fetchall()

cursor.close()
conn.close()

# ---------------- STORE ENCODINGS ----------------

known_encodings = []
known_names = []
known_departments = []
known_employee_types = []
known_end_dates = []

for user in users:

    name, department, encoding_str, employee_type, end_date = user

    known_encodings.append(
        np.array(json.loads(encoding_str))
    )

    known_names.append(name)

    known_departments.append(department)

    known_employee_types.append(employee_type)

    known_end_dates.append(end_date)

print(f"Loaded {len(known_names)} users")

# ---------------- START WEBCAM ----------------

cart_opened = False

camera = cv2.VideoCapture(0)

if not camera.isOpened():

    print("Camera could not be opened")
    exit()

while True:

    success, frame = camera.read()

    if not success:
        print("Could not read frame")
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

        label = "Unknown"

        # Default White
        box_color = (255, 255, 255)

        distances = face_recognition.face_distance(
            known_encodings,
            face_encoding
        )

        if len(distances) > 0:

            best_match = np.argmin(
                distances
            )

            best_distance = distances[
                best_match
            ]

            print(
                "Best Match Distance:",
                round(best_distance, 4)
            )

            if best_distance < 0.60:

                name = known_names[
                    best_match
                ]

                department = known_departments[
                    best_match
                ]

                employee_type = known_employee_types[
                    best_match
                ]

                end_date = known_end_dates[
                    best_match
                ]

                expired = False

                # ---------------- CONTRACT CHECK ----------------

                if (
                    employee_type == "Casual"
                    and end_date is not None
                ):

                    if date.today() > end_date:

                        expired = True

                # ---------------- EXPIRED ----------------

                if expired:

                    name = "ACCESS DENIED"
                    department = "CONTRACT EXPIRED"

                    label = (
                        "ACCESS DENIED - CONTRACT EXPIRED"
                    )

                    # RED
                    box_color = (0, 0, 255)

                    print(
                        "EMPLOYEE CONTRACT EXPIRED"
                    )

                # ---------------- ACTIVE ----------------

                else:

                    if employee_type == "Permanent":

                        # GREEN
                        box_color = (0, 255, 0)

                        label = (
                            f"{name} - "
                            f"{department} "
                            f"[PERMANENT]"
                        )

                    else:

                        # BLUE
                        box_color = (255, 0, 0)

                        label = (
                            f"{name} - "
                            f"{department} "
                            f"[CASUAL]"
                        )

                    if not cart_opened:

                        try:

                            url = (
                                f"http://127.0.0.1:8000/start_cart/{name}"
                            )

                            print(
                                "OPENING:",
                                url
                            )

                            webbrowser.open_new_tab(
                                url
                            )

                            cart_opened = True

                            print(
                                "CART OPENED"
                            )

                        except Exception as e:

                            print(
                                "BROWSER ERROR:",
                                e
                            )

        cv2.rectangle(
            frame,
            (left, top),
            (right, bottom),
            box_color,
            2
        )

        cv2.putText(
            frame,
            label,
            (left, top - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            box_color,
            2
        )

    cv2.imshow(
        "Face Recognition System",
        frame
    )

    if cv2.waitKey(1) == 27:
        break

camera.release()
cv2.destroyAllWindows()