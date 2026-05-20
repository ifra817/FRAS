import cv2
import time
import datetime
import numpy as np
import face_recognition
from utils.capture_utils import (
    open_camera, capture_frame, detect_face, 
    generate_face_embeddings, release_camera
)
from utils.storage_utils import get_all_users, get_all_embeddings_for_user, mark_attendance
from utils.audit_logger import log_security_event
import winsound

def load_known_faces():
    """Load ALL embeddings for each user (including all 3 angles)"""
    print("🔓 Decrypting and caching facial profiles from database...")
    known_users = []
    db_users = get_all_users()
    
    for user_id, name, reg_no in db_users:
        # Get ALL embeddings for this user
        embeddings = get_all_embeddings_for_user(user_id)
        
        if embeddings:
            # Convert all to numpy arrays
            embeddings_np = [
                np.array(emb, dtype=np.float64).flatten() 
                for emb in embeddings
            ]
            known_users.append({
                "id": user_id,
                "name": name,
                "reg_no": reg_no,
                "embeddings": embeddings_np  # List of 3 embeddings
            })
    
    print(f"✅ Loaded {len(known_users)} biometric profiles.")
    total_embeddings = sum(len(u["embeddings"]) for u in known_users)
    print(f"📊 Total embedding templates: {total_embeddings}")
    return known_users


def mark_attendance_workflow():
    print("\n" + "═"*50)
    print("✅ BIOCRYPT - ATTENDANCE VERIFICATION")
    print("═"*50)
    
    known_users = load_known_faces()
    if not known_users:
        print("⚠️ System Alert: No registered students found in database.")
        log_security_event("ATTENDANCE_MARK", status="FAILED", details="No registered users")
        return

    try:
        capture = open_camera()
    except Exception as e:
        print(f"❌ Camera Error: {e}")
        log_security_event("ATTENDANCE_MARK", status="ERROR", details=str(e))
        return

    print("\n🎥 Scanning... Look directly into the lens. Press 'q' to abort.")
    
    # Dynamic threshold based on number of enrolled users
    num_users = len(known_users)
    if num_users <= 5:
        THRESHOLD = 0.50  # Lenient for few users
    elif num_users <= 20:
        THRESHOLD = 0.45  # Medium
    else:
        THRESHOLD = 0.40  # Strict for many users
    
    TIMEOUT_DURATION = 10.0
    
    print(f"🔐 Recognition threshold: {THRESHOLD} ({num_users} enrolled users)")
    
    start_time = time.time()
    attendance_marked = False
    timeout_triggered = False

    while True:
        elapsed_time = time.time() - start_time
        time_left = max(0.0, TIMEOUT_DURATION - elapsed_time)

        if elapsed_time >= TIMEOUT_DURATION:
            timeout_triggered = True
            break

        try:
            frame = capture_frame(capture)
        except Exception:
            break

        face_locations = detect_face(frame)
        live_embeddings = generate_face_embeddings(frame, face_locations)
        display_frame = frame.copy()

        if face_locations and live_embeddings:
            for i, (top, right, bottom, left) in enumerate(face_locations):
                if i >= len(live_embeddings):
                    continue
                
                live_emb = np.array(live_embeddings[i], dtype=np.float64).flatten()
                box_color = (0, 0, 255)
                display_name = f"SCANNING... ({time_left:.1f}s)"

                # Compare against ALL embeddings from ALL users
                best_distance = float('inf')
                best_user = None

                for user in known_users:
                    # Compare live embedding against all 3 stored embeddings
                    for stored_emb in user["embeddings"]:
                        distance = np.linalg.norm(live_emb - stored_emb)
                        
                        if distance < best_distance:
                            best_distance = distance
                            best_user = user

                # Print real-time metrics
                print(f"🔬 Distance: {best_distance:.4f} | Time Left: {time_left:.1f}s ", end="\r")

                # Check if best match is below threshold
                if best_distance < THRESHOLD and best_user:
                    box_color = (0, 255, 0)
                    display_name = f"VERIFIED: {best_user['name']}"
                    
                    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    mark_attendance(best_user['id'], current_time)
                    
                    print(f"\n\n🎉 Welcome {best_user['name']} ({best_user['reg_no']})!")
                    print(f"⏱️ Attendance logged at: {current_time}")
                    print(f"📊 Match confidence: {(1 - best_distance) * 100:.1f}%")
                    
                    # Plays the pleasant Windows "Information" / "Asterisk" chime
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
                    
                    # FIX: Use best_user['id'] instead of id (which is a builtin function)
                    log_security_event("ATTENDANCE_MARK", user_id=best_user['id'], status="SUCCESS")
                    
                    attendance_marked = True
                    break

                cv2.rectangle(display_frame, (left, top), (right, bottom), box_color, 2)
                cv2.rectangle(display_frame, (left, bottom - 25), (right, bottom), box_color, cv2.FILLED)
                cv2.putText(display_frame, display_name, (left + 6, bottom - 6),
                            cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)
        else:
            cv2.putText(display_frame, f"Searching... {time_left:.1f}s", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)

        cv2.imshow("BioCrypt - Scan Face", display_frame)

        if attendance_marked:
            time.sleep(2.0)
            break

        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("\n❌ Scan session terminated by user.")
            log_security_event("ATTENDANCE_MARK", status="CANCELLED", details="User terminated scan")
            break

    release_camera(capture)
    cv2.destroyAllWindows()

    if timeout_triggered and not attendance_marked:
        print("\n\n🛑 " + "═"*45)
        print("🛑 SECURITY TIMEOUT: IDENTITY UNVERIFIED")
        print("🛑 Could not establish biometric match.")
        # Beep at 1000 Hz frequency for 300 milliseconds
        winsound.Beep(1000, 300)
        print("═"*45)
        log_security_event("ATTENDANCE_MARK", status="TIMEOUT", details="No match found within timeout")


if __name__ == '__main__':
    mark_attendance_workflow()
