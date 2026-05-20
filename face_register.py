import sqlite3
import cv2
import time
import numpy as np
from utils.capture_utils import (
    open_camera, capture_frame, detect_face, 
    generate_face_embeddings, release_camera
)
from utils.storage_utils import createStudent, save_embeddings, cursor, conn
from utils.audit_logger import log_security_event

def register_new_face():
    """Main registration workflow with error handling and audit logging"""
    print("\n" + "═"*50)
    print("📝 BIOCRYPT - STUDENT REGISTRATION (3-ANGLE CAPTURE)")
    print("═"*50)

    name = input("👤 Enter Student Full Name: ").strip()
    reg_no = input("🎓 Enter Registration Number: ").strip()

    if not name or not reg_no:
        print("❌ Error: All fields are required. Registration aborted.")
        log_security_event("REGISTRATION", status="FAILED", details="Missing required fields")
        return

    # Check for duplicates
    cursor.execute('SELECT id FROM Students WHERE registrationNo = ?', (reg_no,))
    if cursor.fetchone():
        print(f"❌ Error: A student with registration number '{reg_no}' already exists!")
        log_security_event("REGISTRATION", status="FAILED", details=f"Duplicate registration number: {reg_no}")
        return

    # Register student first
    student_internal_id = None
    try:
        createStudent(name, reg_no)
        student_internal_id = cursor.lastrowid
        print(f"\n✅ Student profile created (ID: {student_internal_id})")
    except sqlite3.Error as db_error:
        print(f"❌ Database Transaction Failure: {db_error}")
        log_security_event("REGISTRATION", status="FAILED", details=f"DB Error during profile creation: {db_error}")
        return

    print(f"📷 Now capturing biometric data from 3 angles...\n")

    embeddings_list = []
    registration_cancelled = False
    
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
            print(f"\n❌ Registration canceled at angle {angle_num}/3")
            # Delete student since registration incomplete
            try:
                cursor.execute('DELETE FROM Students WHERE id = ?', (student_internal_id,))
                conn.commit()
                registration_cancelled = True
                log_security_event("REGISTRATION", user_id=student_internal_id, status="CANCELLED", 
                                 details=f"User cancelled at angle {angle_num}")
            except sqlite3.Error as e:
                print(f"⚠️ Cleanup error: {e}")
                log_security_event("REGISTRATION", user_id=student_internal_id, status="FAILED", 
                                 details=f"Cleanup error: {e}")
            return
        
        embeddings_list.append(captured_embedding)
        print(f"✅ Angle {angle_num}/3 captured successfully!")

    # Save all 3 embeddings
    try:
        print("\n💾 Encrypting and storing biometric templates...")
        for angle_num, embedding in enumerate(embeddings_list, start=1):
            save_embeddings(student_internal_id, embedding, angle_number=angle_num)
        
        print(f"\n" + "═"*50)
        print(f"🎉 SUCCESS!")
        print(f"Student: {name}")
        print(f"Reg No: {reg_no}")
        print(f"ID: {student_internal_id}")
        print(f"✅ 3-angle biometric template stored securely")
        print(f"🔐 All embeddings encrypted with Fernet AES-128")
        print(f"📊 Total templates: {len(embeddings_list)} (3 angles)")
        print("═"*50)
        
        # Log successful registration
        log_security_event("REGISTRATION", user_id=student_internal_id, status="SUCCESS", 
                         details=f"User: {name}, RegNo: {reg_no}, Templates: 3")
        
    except sqlite3.Error as db_error:
        print(f"\n❌ Failed to save embeddings: {db_error}")
        print(f"   Attempting cleanup...")
        try:
            cursor.execute('DELETE FROM Students WHERE id = ?', (student_internal_id,))
            conn.commit()
        except:
            pass
        
        log_security_event("REGISTRATION", user_id=student_internal_id, status="FAILED", 
                         details=f"Failed to save embeddings: {db_error}")


def capture_single_angle(angle_num):
    """
    Capture face from one angle and return embedding.
    
    Args:
        angle_num: Angle number (1, 2, or 3)
    
    Returns:
        embedding array or None if cancelled/failed
    """
    try:
        capture = open_camera()
    except Exception as e:
        print(f"❌ Camera Error: {e}")
        return None

    embeddings = None
    stable_start = None
    stable_duration = 2.0  # Hold face steady for 2 seconds
    max_capture_time = 20.0  # Max 20 seconds per angle

    print("🔍 Looking for face... Hold steady for 2 seconds")

    start_time = time.time()

    while True:
        # Check timeout
        elapsed = time.time() - start_time
        if elapsed > max_capture_time:
            print(f"⏱️ Timeout: Could not capture face in {max_capture_time}s")
            release_camera(capture)
            return None

        try:
            frame = capture_frame(capture)
        except Exception as e:
            print(f"❌ Frame capture error: {e}")
            release_camera(capture)
            return None

        face_locations = detect_face(frame)
        
        # Display feedback with countdown
        display_frame = frame.copy()
        
        if face_locations:
            # Draw face box
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Show stability countdown
            if stable_start is None:
                stable_start = time.time()
                print("✅ Face detected! Hold steady...")
            else:
                time_remaining = max(0, stable_duration - (time.time() - stable_start))
                
                # Draw countdown on frame
                cv2.putText(display_frame, f"Hold steady: {time_remaining:.1f}s", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                if time.time() - stable_start >= stable_duration:
                    # Face has been stable for 2 seconds - capture it
                    embeddings = generate_face_embeddings(frame, face_locations)
                    if embeddings:
                        print("✅ Face embedding extracted successfully")
                        release_camera(capture)
                        cv2.destroyAllWindows()
                        return embeddings[0]
                    else:
                        print("⚠️ Embedding extraction failed. Retrying...")
                        stable_start = None
        else:
            # No face detected
            stable_start = None
            cv2.putText(display_frame, "No face detected - move into frame", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # Display window
        cv2.imshow(f"BioCrypt - Angle {angle_num}/3", display_frame)

        # Allow cancellation
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print(f"❌ Angle {angle_num} capture canceled by user")
            release_camera(capture)
            cv2.destroyAllWindows()
            return None
        elif key == ord('s'):
            # Secret key to skip (for testing)
            print("⚠️ WARNING: Skipping via 's' key (testing only)")
            release_camera(capture)
            cv2.destroyAllWindows()
            return np.random.rand(128)  # Dummy embedding for testing

    release_camera(capture)
    cv2.destroyAllWindows()
    return None


if __name__ == '__main__':
    register_new_face()