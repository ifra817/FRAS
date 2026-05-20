import sqlite3
import cv2
import time
import numpy as np
from utils.capture_utils import (
    open_camera, capture_frame, detect_face, 
    generate_face_embeddings, release_camera
)
from utils.storage_utils import createStudent, save_embeddings, cursor, conn

def register_new_face():
    print("\n" + "═"*50)
    print("📝 BIOCRYPT - STUDENT REGISTRATION (3-ANGLE CAPTURE)")
    print("═"*50)

    name = input("👤 Enter Student Full Name: ").strip()
    reg_no = input("🎓 Enter Registration Number: ").strip()

    if not name or not reg_no:
        print("❌ Error: All fields are required. Registration aborted.")
        return

    # Check for duplicates
    cursor.execute('SELECT id FROM Students WHERE registrationNo = ?', (reg_no,))
    if cursor.fetchone():
        print(f"❌ Error: A student with registration number '{reg_no}' already exists!")
        return

    # Register student first
    try:
        createStudent(name, reg_no)
        student_internal_id = cursor.lastrowid
    except sqlite3.Error as db_error:
        print(f"❌ Database Transaction Failure: {db_error}")
        return

    print(f"\n✅ Student profile created. Now capturing biometric data...")
    print("📷 You will be asked to capture face from 3 different angles.\n")

    embeddings_list = []
    
    # Capture from 3 angles
    angles = [
        (1, "FRONT (Look straight into camera)"),
        (2, "LEFT (Turn head 45° to the left)"),
        (3, "RIGHT (Turn head 45° to the right)")
    ]

    for angle_num, instruction in angles:
        print(f"\n{'─'*50}")
        print(f"📸 ANGLE {angle_num}/3: {instruction}")
        print(f"{'─'*50}")
        print("Press 'q' anytime to cancel registration")
        
        captured_embedding = capture_single_angle(angle_num)
        
        if captured_embedding is None:
            print(f"\n❌ Registration canceled at angle {angle_num}")
            # Delete student since registration incomplete
            cursor.execute('DELETE FROM Students WHERE id = ?', (student_internal_id,))
            conn.commit()
            return
        
        embeddings_list.append(captured_embedding)
        print(f"✅ Angle {angle_num} captured successfully!")

    # Save all 3 embeddings
    try:
        print("\n💾 Encrypting and storing biometric templates...")
        for angle_num, embedding in enumerate(embeddings_list, start=1):
            save_embeddings(student_internal_id, embedding, angle_number=angle_num)
        
        print(f"\n🎉 Success! {name} enrolled with 3-angle biometric template.")
        print(f"📊 Total embeddings stored: {len(embeddings_list)}")
        
    except sqlite3.Error as db_error:
        print(f"❌ Failed to save embeddings: {db_error}")
        cursor.execute('DELETE FROM Students WHERE id = ?', (student_internal_id,))
        conn.commit()


def capture_single_angle(angle_num):
    """
    Capture face from one angle and return embedding
    Returns: embedding array or None if cancelled
    """
    try:
        capture = open_camera()
    except Exception as e:
        print(f"❌ Camera Error: {e}")
        return None

    embeddings = None
    stable_start = None
    stable_duration = 2.0  # Hold face steady for 2 seconds

    print("🔍 Looking for face... Hold steady for 2 seconds")

    while True:
        try:
            frame = capture_frame(capture)
        except Exception:
            break

        face_locations = detect_face(frame)
        
        # Display feedback
        display_frame = frame.copy()
        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.imshow(f"BioCrypt - Angle {angle_num}/3", display_frame)

        # Check for stable face
        if face_locations and embeddings is None:
            if stable_start is None:
                stable_start = time.time()
                print("✅ Face detected! Keep steady...")
            elif time.time() - stable_start >= stable_duration:
                # Face has been stable for 2 seconds - capture it
                embeddings = generate_face_embeddings(frame, face_locations)
                if embeddings:
                    print("✅ Embedding extracted successfully")
                    break
                else:
                    print("⚠️ Extraction failed. Retrying...")
                    stable_start = None
        else:
            stable_start = None  # Reset if face disappears

        # Allow cancellation
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print(f"❌ Angle {angle_num} capture canceled by user")
            release_camera(capture)
            return None

    release_camera(capture)

    return embeddings[0] if embeddings else None


if __name__ == '__main__':
    register_new_face()