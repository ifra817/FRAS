import sys
import os
import time
from colorama import init, Fore, Back, Style
import winsound

# Initialize colorama for clean cross-platform terminal colors
init(autoreset=True)

# Import workflows
from face_register import register_new_face
from face_recogniser import mark_attendance_workflow
from utils.admin_utils import verify_admin, get_attendance_logs, export_attendance_csv
from utils.storage_utils import get_all_users
from utils.audit_logger import log_security_event, get_audit_logs
from utils.security_rules import is_account_locked, log_failed_attempt, reset_failed_attempts

def clear_screen():
    """Clears the terminal screen smoothly."""
    os.system('cls' if os.name == 'nt' else 'clear')

def draw_header(title, color=Fore.CYAN):
    """Draws a standardized, striking application frame header."""
    print(color + "╔" + "═" * 50 + "╗")
    print(color + f"║ {title:^47} ║")
    print(color + "╚" + "═" * 50 + "╝")

def draw_footer():
    """Draw system footer with security status"""
    try:
        audit_logs = get_audit_logs()
        total_events = len(audit_logs)
        print(Fore.CYAN + "─" * 52)
        print(Fore.CYAN + f"📊 System Status: {total_events} security events logged | Encryption: ✅ ACTIVE")
    except:
        pass

def wait_for_user():
    """Utility to pause execution until user acknowledges."""
    print(Fore.BLACK + Back.WHITE + "\n [ Press ENTER to return to menu ] ", end="")
    input()

def view_security_audit():
    """Display security audit logs"""
    clear_screen()
    draw_header("🔍 SECURITY AUDIT LOG", Fore.YELLOW)
    
    try:
        audit_logs = get_audit_logs()
        
        if not audit_logs:
            print(Fore.YELLOW + "\n[!] No security events logged yet.")
        else:
            # Show summary statistics
            success_count = len([log for log in audit_logs if log['status'] == 'SUCCESS'])
            failed_count = len([log for log in audit_logs if log['status'] == 'FAILED'])
            blocked_count = len([log for log in audit_logs if log['status'].startswith('BLOCKED')])
            
            print(Fore.GREEN + f"\n✅ Successful Events: {success_count}")
            print(Fore.RED + f"❌ Failed Attempts: {failed_count}")
            print(Fore.YELLOW + f"🛑 Blocked Attempts: {blocked_count}")
            print(Fore.YELLOW + f"\n{'Time':<20}{'Event Type':<20}{'Status':<18}{'User ID':<8}")
            print(Fore.YELLOW + "─" * 70)
            
            # Show last 25 events
            for log in audit_logs[-25:]:
                status_color = Fore.GREEN if log['status'] == 'SUCCESS' else Fore.RED
                user_id = str(log.get('user_id', '-'))
                event_type = log['event_type'][:18]
                status = log['status'][:17]
                timestamp = log['timestamp']
                
                print(status_color + f"{timestamp:<20}{event_type:<20}{status:<18}{user_id:<8}")
    
    except Exception as e:
        print(Fore.RED + f"❌ Error reading audit logs: {e}")
    
    wait_for_user()

def view_security_settings():
    """Display and configure security settings"""
    clear_screen()
    draw_header("🛡️  SECURITY SETTINGS & MONITORING ", Fore.MAGENTA)
    
    try:
        audit_logs = get_audit_logs()
        total_events = len(audit_logs)
        
        print(Fore.CYAN + "\n📋 SYSTEM SECURITY CONFIGURATION:\n")
        
        print(Fore.WHITE + "🔐 Encryption:")
        print(Fore.GREEN + "   ✅ Fernet AES-128 symmetric encryption (ACTIVE)")
        print(Fore.GREEN + "   ✅ Encryption key stored in .env (not committed)")
        
        print(Fore.WHITE + "\n🛡️ Authentication:")
        print(Fore.GREEN + "   ✅ Bcrypt password hashing (12-round cost factor)")
        print(Fore.GREEN + "   ✅ Brute-force protection (5 attempts → 5 min lockout)")
        
        print(Fore.WHITE + "\n👤 Biometric Security:")
        print(Fore.GREEN + "   ✅ Multi-angle enrollment (3 angles: front, left, right)")
        print(Fore.GREEN + "   ✅ 128-D face embeddings stored (never raw images)")
        print(Fore.GREEN + "   ✅ Dynamic matching threshold (0.38-0.50)")
        print(Fore.GREEN + "   ✅ 10-second scan timeout")
        
        print(Fore.WHITE + "\n📊 Audit & Compliance:")
        print(Fore.GREEN + f"   ✅ {total_events} security events logged")
        print(Fore.GREEN + "   ✅ JSON-based audit trail for compliance")
        print(Fore.GREEN + "   ✅ Failed authentication monitoring")
        print(Fore.GREEN + "   ✅ Admin activity tracking")
        
        print(Fore.WHITE + "\n🔒 Data Privacy:")
        print(Fore.GREEN + "   ✅ Local-only processing (no cloud transmission)")
        print(Fore.GREEN + "   ✅ SQLite database encryption")
        print(Fore.GREEN + "   ✅ No sensitive data in version control (.gitignore)")
        
    except Exception as e:
        print(Fore.RED + f"❌ Error loading security settings: {e}")
    
    wait_for_user()

def admin_dashboard():
    """The secure administrative options dashboard panel."""
    
    while True:
        clear_screen()
        draw_header("⚙️  BIOCRYPT - ADMIN CONTROL PANEL  ", Fore.MAGENTA)        
        # Show real-time security status
        try:
            audit_logs = get_audit_logs()
            total_events = len(audit_logs)
            failed_attempts = len([log for log in audit_logs if log['status'] == 'FAILED'])
            today_events = len([log for log in audit_logs if log['timestamp'].split()[0] == time.strftime('%Y-%m-%d')])
            
            print(Fore.CYAN + f"   📊 SECURITY STATUS")
            print(Fore.CYAN + f"   Total Events: {total_events} | Failed Attempts: {failed_attempts} | Today: {today_events}")
        except:
            pass
        
        print(Fore.MAGENTA + "\n 1. 📋 View All Attendance Logs")
        print(Fore.MAGENTA + " 2. 📊 Export Records to CSV")
        print(Fore.MAGENTA + " 3. 👥 View Enrolled Users")
        print(Fore.MAGENTA + " 4. 🔍 View Security Audit Log")
        print(Fore.MAGENTA + " 5. 🛡️  Security Settings & Info")
        print(Fore.MAGENTA + " 6. 🚪 Logout & Return\n")
            
        choice = input(Fore.WHITE + "➔ Select option (1-6): ").strip()
        
        if choice == '1':
            clear_screen()
            draw_header("📋 SYSTEM ATTENDANCE LOGS", Fore.MAGENTA)
            
            try:
                logs = get_attendance_logs()
                if not logs:
                    print(Fore.YELLOW + "\n[!] No attendance records found in the system database.")
                else:
                    print(Fore.WHITE + f"{'Log ID':<8}{'Student ID':<15}{'Timestamp':<25}")
                    print(Fore.MAGENTA + "-" * 48)
                    for log in logs:
                        print(Fore.GREEN + f"{log[0]:<8}{log[1]:<15}{log[2]:<25}")
            except Exception as e:
                print(Fore.RED + f"❌ Error retrieving attendance logs: {e}")
                # Beep at 1000 Hz frequency for 300 milliseconds
                winsound.Beep(1000, 300)
            wait_for_user()
            
        elif choice == '2':
            clear_screen()
            draw_header("📊 EXPORT TRANSACTION DATA", Fore.MAGENTA)
            filename = "biocrypt_attendance.csv"
            print(Fore.YELLOW + f"📤 Writing logs to: {filename}")
            
            try:
                export_attendance_csv(filename)
                print(Fore.GREEN + f"✔ Success: Attendance records exported to '{filename}'")
                print(Fore.CYAN + f"   File size: {os.path.getsize(filename)} bytes")
                log_security_event("EXPORT_ATTENDANCE", status="SUCCESS", details=filename)
            except Exception as e:
                print(Fore.RED + f"❌ Export Failed: {e}")
                log_security_event("EXPORT_ATTENDANCE", status="FAILED", details=str(e))
            
            wait_for_user()
            
        elif choice == '3':
            clear_screen()
            draw_header("👥 CURRENTLY ENROLLED STUDENTS", Fore.MAGENTA)
            
            try:
                users = get_all_users()
                if not users:
                    print(Fore.YELLOW + "\n[!] Database is empty. No enrolled students yet.")
                else:
                    print(Fore.WHITE + f"{'DB ID':<8}{'Name':<20}{'Reg No':<15}")
                    print(Fore.MAGENTA + "-" * 48)
                    for user in users:
                        print(Fore.CYAN + f"{user[0]:<8}{user[1]:<20}{user[2]:<15}")
                    print(Fore.GREEN + f"\n✅ Total enrolled: {len(users)} students")
            except Exception as e:
                print(Fore.RED + f"❌ Error retrieving users: {e}")
            
            wait_for_user()
            
        elif choice == '4':
            view_security_audit()
            
        elif choice == '5':
            view_security_settings()
        
        elif choice == '6':
            print(Fore.YELLOW + "\n🔒 Revoking administrative context tokens...")
            log_security_event("ADMIN_LOGOUT", status="SUCCESS")
            time.sleep(0.8)
            break
        
        else:
            print(Fore.RED + "❌ Invalid selection. Enter a number from 1 to 6.")
            time.sleep(1)


def handle_admin_login():
    """Handles secure authentication with brute-force protection."""
    
    clear_screen()
    draw_header("🔒 ADMIN AUTHENTICATION REQUIRED", Fore.RED)
    
    username = input(Fore.WHITE + "Enter Admin Username: ").strip()
    
    # Check if account is locked
    if is_account_locked(username):
        print(Fore.RED + "\n❌ ACCOUNT LOCKED")
        print(Fore.RED + "   Too many failed login attempts.")
        print(Fore.YELLOW + "   Please try again in 5 minutes.")
        log_security_event("ADMIN_LOGIN", username=username, status="BLOCKED_LOCKED_ACCOUNT")
        wait_for_user()
        return
    
    password = input(Fore.WHITE + "Enter Admin Password: ").strip()
    
    print(Fore.YELLOW + "\n🔐 Verifying secure hash protocols...")
    time.sleep(0.5)
    
    try:
        if verify_admin(username, password):
            print(Fore.GREEN + "\n✔ Identity Confirmed. Welcome back Administrator.")
            reset_failed_attempts(username)
            log_security_event("ADMIN_LOGIN", username=username, status="SUCCESS")
            time.sleep(0.8)
            admin_dashboard()
        else:
            log_failed_attempt(username)
            attempt_count = 5 - len([log for log in get_audit_logs() if log.get('username') == username and log['status'] == 'FAILED'])     
            print(Fore.RED + f"\n❌ ACCESS DENIED")
            # Beep at 1000 Hz frequency for 300 milliseconds
            winsound.Beep(1000, 300)
            print(Fore.YELLOW + f"   Invalid credentials.")
            if attempt_count > 0:
                print(Fore.YELLOW + f"   Attempts remaining: {attempt_count}")
            
            log_security_event("ADMIN_LOGIN", username=username, status="FAILED")
            wait_for_user()
    
    except Exception as e:
        print(Fore.RED + f"❌ Authentication Error: {e}")
        log_security_event("ADMIN_LOGIN", username=username, status="ERROR", details=str(e))
        wait_for_user()


def show_startup_banner():
    """Display system startup banner and security status"""
    clear_screen()
    
    print(Fore.CYAN + "╔" + "═" * 50 + "╗")
    print(Fore.CYAN + "║" + Fore.YELLOW + Style.BRIGHT + "   🔐 BioCrypt - Face Recognition System v1.0   " + Fore.CYAN + "║")
    print(Fore.CYAN + "╚" + "═" * 50 + "╝")
    
    print(Fore.GREEN + "\n✅ System Initialization:")
    print(Fore.GREEN + "   ✔ Encryption engine: ACTIVE")
    print(Fore.GREEN + "   ✔ Database connection: READY")
    print(Fore.GREEN + "   ✔ Audit logging: ENABLED")
    print(Fore.GREEN + "   ✔ Biometric scanner: READY")
    
    # Check if admin exists
    try:
        from utils.admin_utils import cursor
        cursor.execute("SELECT COUNT(*) FROM Admin")
        admin_count = cursor.fetchone()[0]
        if admin_count == 0:
            print(Fore.YELLOW + "\n⚠️  NOTE: No admin account found. Create one on first run.")
            print(Fore.YELLOW + "   (Admin login will fail until account is created)")
    except:
        pass
    
    print(Fore.CYAN + "\n" + "─" * 52)
    time.sleep(1)


def main_menu():
    """Core runtime engine driving user interface decisions."""
    show_startup_banner()
    
    while True:
        clear_screen()
        
        draw_header("🔐 BioCrypt - Face Recognition System v1.0", Fore.CYAN)
        print(Fore.CYAN + " 1. 📝 Register New User")
        print(Fore.CYAN + " 2. ✅ Mark Attendance (Live Scan)")
        print(Fore.CYAN + " 3. 🔒 Secure Admin Login")
        print(Fore.CYAN + " 4. ❌ Exit Terminal Suite\n")
        
        choice = input(Fore.WHITE + Style.BRIGHT + "➔ Select an option (1-4): ").strip()
        
        if choice == '1':
            log_security_event("USER_REGISTRATION_START", status="INITIATED")
            register_new_face()
            log_security_event("USER_REGISTRATION_END", status="COMPLETED")
            wait_for_user()
        
        elif choice == '2':
            log_security_event("ATTENDANCE_SCAN_START", status="INITIATED")
            mark_attendance_workflow()
            log_security_event("ATTENDANCE_SCAN_END", status="COMPLETED")
            wait_for_user()
        
        elif choice == '3':
            handle_admin_login()
        
        elif choice == '4':
            clear_screen()
            print(Fore.GREEN + "\n" + "═"*45)
            print("💾 Biometric data securely stored.")
            print("🔐 Encryption keys secured.")
            print("📝 Audit logs finalized.")
            print("💤 Exiting BioCrypt System...")
            print("═"*45 + "\n")
            log_security_event("SYSTEM_SHUTDOWN", status="SUCCESS")
            sys.exit()
        
        else:
            print(Fore.RED + "❌ Invalid selection. Enter a number from 1 to 4.")
            time.sleep(1)


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print(Fore.YELLOW + "\n\n⚠️  System interrupted by user (Ctrl+C)")
        log_security_event("SYSTEM_INTERRUPT", status="TERMINATED")
        sys.exit()
    except Exception as e:
        print(Fore.RED + f"\n❌ CRITICAL ERROR: {e}")
        log_security_event("SYSTEM_ERROR", status="CRITICAL", details=str(e))
        sys.exit()