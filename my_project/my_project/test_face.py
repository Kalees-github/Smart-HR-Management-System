import face_recognition

# Path to the image
image_path = "C:/Users/kalees/my_project/media/faces/kalees.jpg"

# Load the image and detect faces
img = face_recognition.load_image_file(image_path)
encodings = face_recognition.face_encodings(img)
print(f"Number of faces detected: {len(encodings)}")