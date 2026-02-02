"""
Validation script to check if all dependencies are installed correctly.
Run this before running main.py to verify your setup.
"""

import sys
import importlib


def check_python_version():
    """Verify Python 3.8+ is installed."""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} (need 3.8+)")
        return False


def check_package(package_name, import_name=None):
    """Check if a package is installed and importable."""
    if import_name is None:
        import_name = package_name
    
    print(f"Checking {package_name}...", end=" ")
    try:
        module = importlib.import_module(import_name)
        version = getattr(module, '__version__', 'unknown')
        print(f"✓ {version}")
        return True
    except ImportError:
        print(f"✗ Not installed")
        return False


def check_camera():
    """Attempt to access camera."""
    print("Checking camera access...", end=" ")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            cap.release()
            print("✓ Camera available")
            return True
        else:
            print("✗ Camera not accessible")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def check_imports():
    """Verify all custom modules can be imported."""
    print("\nChecking custom modules...")
    
    modules_to_check = [
        ('src.utils', 'src/utils.py'),
        ('src.mouse_controller', 'src/mouse_controller.py'),
        ('src.gesture_engine', 'src/gesture_engine.py'),
    ]
    
    all_ok = True
    for module_name, file_path in modules_to_check:
        print(f"  Importing {module_name}...", end=" ")
        try:
            importlib.import_module(module_name)
            print("✓")
        except ImportError as e:
            print(f"✗ Error: {e}")
            all_ok = False
    
    return all_ok


def main():
    """Run all checks."""
    print("="*60)
    print("GESTURE CONTROL SYSTEM - VALIDATION")
    print("="*60)
    print()
    
    checks = [
        ("Python Version", check_python_version()),
        ("OpenCV", check_package("opencv-python", "cv2")),
        ("MediaPipe", check_package("mediapipe")),
        ("PyAutoGUI", check_package("pyautogui")),
        ("NumPy", check_package("numpy")),
        ("Camera Access", check_camera()),
    ]
    
    print("\n" + "="*60)
    
    # Check custom imports
    custom_ok = check_imports()
    checks.append(("Custom Modules", custom_ok))
    
    # Summary
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    
    all_passed = True
    for check_name, passed in checks:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{check_name:.<40} {status}")
        if not passed:
            all_passed = False
    
    print("="*60)
    
    if all_passed:
        print("\n✓ All checks passed! You're ready to run:")
        print("  python main.py")
        return 0
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        print("\nCommon solutions:")
        print("  1. Run: pip install -r requirements.txt")
        print("  2. Check camera permissions (Windows: Settings > Privacy > Camera)")
        print("  3. Ensure virtual environment is activated")
        return 1


if __name__ == "__main__":
    sys.exit(main())
