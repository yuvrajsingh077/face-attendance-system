#!/usr/bin/env python3
"""
Face Authentication Attendance System - Installation Verifier
Checks if all dependencies are installed correctly
"""

import sys

def check_python_version():
    """Check Python version"""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python 3.8+ required (found {version.major}.{version.minor}.{version.micro})")
        return False

def check_dependencies():
    """Check if all required packages are installed"""
    packages = [
        ('flask', 'Flask'),
        ('flask_cors', 'Flask-CORS'),
        ('cv2', 'OpenCV'),
        ('face_recognition', 'face_recognition'),
        ('numpy', 'NumPy'),
        ('PIL', 'Pillow'),
        ('dlib', 'dlib'),
        ('sklearn', 'scikit-learn'),
        ('pandas', 'pandas'),
    ]
    
    print("\nChecking dependencies:")
    all_installed = True
    
    for module_name, display_name in packages:
        try:
            __import__(module_name)
            print(f"  ✓ {display_name}")
        except ImportError:
            print(f"  ✗ {display_name} - NOT INSTALLED")
            all_installed = False
    
    return all_installed

def check_camera():
    """Check if camera is available"""
    print("\nChecking camera access...", end=" ")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ Camera detected")
            cap.release()
            return True
        else:
            print("⚠ No camera detected (optional for server)")
            return True  # Not critical
    except Exception as e:
        print(f"⚠ Could not check camera: {e}")
        return True  # Not critical

def check_face_recognition():
    """Test face recognition functionality"""
    print("\nTesting face recognition...", end=" ")
    try:
        import face_recognition
        import numpy as np
        
        # Create a dummy image
        dummy_image = np.zeros((200, 200, 3), dtype=np.uint8)
        
        # Try to detect faces (should find none, but should not crash)
        face_locations = face_recognition.face_locations(dummy_image)
        print("✓ Face recognition working")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def check_directory_structure():
    """Check if directory structure is correct"""
    print("\nChecking directory structure...", end=" ")
    import os
    
    required_dirs = [
        'backend',
        'frontend',
        'docs',
    ]
    
    all_exist = True
    for dir_name in required_dirs:
        if not os.path.exists(dir_name):
            print(f"\n  ✗ Missing directory: {dir_name}")
            all_exist = False
    
    if all_exist:
        print("✓ All directories present")
    
    return all_exist

def main():
    """Run all checks"""
    print("=" * 60)
    print("Face Authentication Attendance System")
    print("Installation Verification")
    print("=" * 60)
    
    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'Camera': check_camera(),
        'Face Recognition': check_face_recognition(),
        'Directory Structure': check_directory_structure(),
    }
    
    print("\n" + "=" * 60)
    print("Verification Summary")
    print("=" * 60)
    
    for check_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{check_name}: {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All checks passed! System ready to run.")
        print("\nTo start the system:")
        print("  cd backend")
        print("  python app.py")
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        print("\nTo install dependencies:")
        print("  pip install -r requirements.txt")
    print("=" * 60)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
