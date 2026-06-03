import face_recognition

image = face_recognition.load_image_file("person.jpg.jpg")

encodings = face_recognition.face_encodings(image)

print("Faces Found:", len(encodings))

if len(encodings) > 0:
    print("Face encoding generated successfully!")