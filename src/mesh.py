import cv2
import numpy as np
import mediapipe as mp

def normalize_landmarks(raw_landmarks):

        lm = np.array([[p.x, -p.y] for p in raw_landmarks])
    
        left_eye , right_eye = lm[33] , lm[263]
    
        center = (left_eye + right_eye) / 2
        lm = lm - center
   
        x_range = max(lm[:,0]) - min(lm[:,0])
        y_range = max(lm[:,1]) - min(lm[:,1])

        lm = lm / [x_range , y_range]
        
        return lm

def init_face_mesh(static_image_mode=True):

    face_mesh = mp.solutions.face_mesh.FaceMesh(
        static_image_mode=static_image_mode,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    return face_mesh
    
def get_landmarks(face_mesh , image , draw=False):

    mp_face_mesh = mp.solutions.face_mesh
    mp_drawing = mp.solutions.drawing_utils

    line_spec = mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2)
   
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(image)
    normalized_landmarks = np.array([])

    if results.multi_face_landmarks:

        if draw:

            for face_landmarks in results.multi_face_landmarks:
                mp_drawing.draw_landmarks(
                    image=image,
                    landmark_list=face_landmarks,
                    connections=mp_face_mesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=line_spec
                )
        
        landmarks = results.multi_face_landmarks[0].landmark
        normalized_landmarks = normalize_landmarks(landmarks)

    return image , normalized_landmarks
