import cv2
import face_recognition
import os
import numpy as np
from django.conf import settings
from django.contrib.auth.models import User
from my_app.models import Attendance
from datetime import datetime, date

def get_face_image(username):
    """Retrieve the correct face image for the user from media/faces/."""
    face_dir = os.path.join(settings.MEDIA_ROOT, "faces")

    if not os.path.exists(face_dir):
        print(f"Directory {face_dir} does not exist.")
        return None

    allowed_extensions = (".jpg", ".jpeg", ".png")

    for file in os.listdir(face_dir):
        if file.lower().startswith(username.lower()) and file.lower().endswith(allowed_extensions):
            return os.path.join(face_dir, file)

    print(f"No face image found for username: {username}")
    return None


def load_known_faces():
    """Loads all known faces from media/faces/"""
    known_face_encodings = []
    known_face_names = []

    #face_dir = os.path.join(settings.MEDIA_ROOT, "faces")
    face_dir = settings.FACE_RECOGNITION_DIR
    print(f"Looking for faces in directory: {face_dir}")

    if not os.path.exists(face_dir):
        print(f"Directory {face_dir} does not exist. Creating it now...")
        os.makedirs(face_dir, exist_ok=True)
        return known_face_encodings, known_face_names

    files = os.listdir(face_dir)
    print(f"Files in directory: {files}")

    if not files:
        print("Directory is empty. Please add face images to the directory.")
        return known_face_encodings, known_face_names

    for filename in files:
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            image_path = os.path.join(face_dir, filename)
            print(f"Processing file: {image_path}")
            try:
                img = face_recognition.load_image_file(image_path)
                encodings = face_recognition.face_encodings(img)
                if encodings:
                    username = filename.split(".")[0].replace("_face", "").lower()  # ✅ FIXED
                    known_face_encodings.append(encodings[0])
                    known_face_names.append(username)
                    print(f"Face encoding loaded for {username} from {filename}")
                else:
                    print(f"No face found in {filename}. Ensure the image contains a clear, single face.")
            except Exception as e:
                print(f"Error processing {filename}: {e}")
        else:
            print(f"Skipping non-image file: {filename}")

    print(f"Loaded {len(known_face_encodings)} known faces")
    return known_face_encodings, known_face_names

def mark_attendance(employee):
    """Mark check-in/check-out attendance"""

    today = date.today()
    current_time = datetime.now().time()

    attendance, created = Attendance.objects.get_or_create(employee=employee, date=today)

    if not attendance.check_in_time:
        attendance.check_in_time = current_time
        status = "Check-in recorded"
    elif not attendance.check_out_time:
        attendance.check_out_time = current_time
        status = "Check-out recorded"
    else:
        status = "Attendance already recorded"

    attendance.save()
    return status

def recognize_face_from_frame(frame):
    """Recognize a face from a given frame and mark attendance"""
    known_face_encodings, known_face_names = load_known_faces()

    if not known_face_encodings:
        print("No known faces loaded.")
        return "Error", "No known faces available for recognition"

    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small_frame)
    if not face_locations:
        print("No faces detected in the frame.")
        return "Unknown", "No face detected in the frame"

    try:
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        print(f"Encodings length: {len(face_encodings)}")
    except TypeError as e:
        print(f"Error in face_encodings: {e}")
        return None, "Face recognition failed"

    face_encoding = face_encodings[0]
    matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
    name = "Unknown"

    if any(matches):
        face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
        best_match_index = np.argmin(face_distances)
        if matches[best_match_index]:
            name = known_face_names[best_match_index]

            # Retrieve user image before marking attendance
            image_path = get_face_image(name)
            if not image_path:
                return name, "User image not found in database"

            try:
                user = User.objects.get(username__iexact=name)
                status = mark_attendance(user)
                return name, status
            except User.DoesNotExist:
                return name, "User not found"

    return name, "Face not recognized"

'''import cv2
import face_recognition
import os
import numpy as np
from django.conf import settings
from django.contrib.auth.models import User
from my_app.models import Attendance
from datetime import datetime, date


def get_face_image(username):
    """Retrieve the correct face image for the user from media/faces/."""
    face_dir = os.path.join(settings.MEDIA_ROOT, "faces")

    if not os.path.exists(face_dir):
        print(f"Directory {face_dir} does not exist.")
        return None

    allowed_extensions = (".jpg", ".jpeg", ".png")

    for file in os.listdir(face_dir):
        if file.lower().startswith(username.lower()) and file.lower().endswith(allowed_extensions):
            return os.path.join(face_dir, file)

    print(f"No face image found for username: {username}")
    return None


def load_known_faces():
    known_face_encodings = []
    known_face_names = []
    
    face_dir = os.path.join(settings.MEDIA_ROOT, "faces")
    print(f"Looking for faces in directory: {face_dir}")
    
    if not os.path.exists(face_dir):
        print(f"Directory {face_dir} does not exist. Creating it now...")
        os.makedirs(face_dir, exist_ok=True)
        print(f"Directory {face_dir} created.")
        return known_face_encodings, known_face_names
    
    files = os.listdir(face_dir)
    print(f"Files in directory: {files}")
    
    if not files:
        print("Directory is empty. Please add .jpg files to the directory.")
        return known_face_encodings, known_face_names
    
    for filename in files:
        if filename.lower().endswith(".jpg"):
            image_path = os.path.join(face_dir, filename)
            print(f"Processing file: {image_path}")
            try:
                img = face_recognition.load_image_file(image_path)
                encodings = face_recognition.face_encodings(img)
                if encodings:
                    username = filename.split(".")[0].replace("_face", "").lower() 
                    known_face_encodings.append(encodings[0])
                    known_face_names.append(username)
                    print(f"Face encoding loaded for {username} from {filename}")
                else:
                    print(f"No face found in {filename}. Ensure the image contains a clear, single face.")
            except Exception as e:
                print(f"Error processing {filename}: {e}")
        else:
            print(f"Skipping non-JPG file: {filename}")
    
    print(f"Loaded {len(known_face_encodings)} known faces")
    return known_face_encodings, known_face_names

def mark_attendance(employee):
    today = date.today()
    current_time = datetime.now().time()

    attendance, created = Attendance.objects.get_or_create(employee=employee, date=today)

    if not attendance.check_in:
        attendance.check_in = current_time
        status = "Check-in recorded"
    elif not attendance.check_out:
        attendance.check_out = current_time
        status = "Check-out recorded"
    else:
        status = "Attendance already recorded"

    attendance.save()
    return status

def recognize_face_from_frame(frame):
    known_face_encodings, known_face_names = load_known_faces()
    
    if not known_face_encodings:
        print("No known faces loaded.")
        return "Error", "No known faces available for recognition"
    
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    
    face_locations = face_recognition.face_locations(rgb_small_frame)
    if not face_locations:
        print("No faces detected in the frame.")
        return "Unknown", "No face detected in the frame"
    
    try:
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        print(f"Encodings length: {len(face_encodings)}")
    except TypeError as e:
        print(f"Error in face_encodings: {e}")
        return None, "Face recognition failed"
    
    face_encoding = face_encodings[0]
    matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
    name = "Unknown"
    
    if any(matches):
        face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
        best_match_index = np.argmin(face_distances)
        if matches[best_match_index]:
            name = known_face_names[best_match_index]
            try:
                user = User.objects.get(username__iexact=name)
                status = mark_attendance(user)
                return name, status
            except User.DoesNotExist:
                return name, "User not found"
    
    return name, "Face not recognized" 
'''