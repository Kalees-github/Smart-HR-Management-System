import cv2
import face_recognition
import os
import numpy as np

def capture_face(username):
    cam = cv2.VideoCapture(0)
    cv2.namedWindow("Capture Face")
    
    while True:
        ret, frame = cam.read()
        if not ret:
            break
        cv2.imshow("Capture Face", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('s'):
            file_path = f"media/faces/{username}.jpg"
            cv2.imwrite(file_path, frame)
            break

    cam.release()
    cv2.destroyAllWindows()
    return file_path

'''import cv2
import os

def capture_face(username):
    cam = cv2.VideoCapture(0)
    cv2.namedWindow("Capture Face")
    
    while True:
        ret, frame = cam.read()
        if not ret:
            break
        cv2.imshow("Capture Face", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('s'):
            file_path = f"media/faces/{username}.jpg"
            cv2.imwrite(file_path, frame)
            break

    cam.release()
    cv2.destroyAllWindows()
    return file_path
'''