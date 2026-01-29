# Testing Guide - Face Authentication Attendance System

## Table of Contents
1. [Test Environment Setup](#test-environment-setup)
2. [Unit Testing](#unit-testing)
3. [Integration Testing](#integration-testing)
4. [Manual Testing Procedures](#manual-testing-procedures)
5. [Performance Testing](#performance-testing)
6. [Security Testing](#security-testing)
7. [Edge Case Testing](#edge-case-testing)
8. [Test Results Template](#test-results-template)

---

## Test Environment Setup

### Prerequisites
- System fully installed and running
- Camera/webcam available
- Test images prepared (see below)
- Multiple browsers available

### Required Test Materials

1. **Test Images**
   - 5 frontal face photos (good quality)
   - 3 side angle photos (30°, 45°, 60°)
   - 2 low-light photos
   - 2 bright/overexposed photos
   - 1 blurry photo
   - 2 photos with glasses
   - 1 photo with mask
   - 2 printed photos (for spoof testing)

2. **Test Users**
   - User A: Male, glasses, facial hair
   - User B: Female, no glasses
   - User C: Male, no facial hair
   - User D: Similar appearance to User C (optional)

---

## Unit Testing

### Test 1: Image Quality Checker

**Purpose:** Verify image quality validation

**Test Cases:**

```python
# Test case 1: Valid image
Input: 640x480 image, brightness=120, sharp
Expected: (True, "Image quality OK")

# Test case 2: Too dark
Input: Image with brightness=30
Expected: (False, "Image too dark")

# Test case 3: Too bright
Input: Image with brightness=230
Expected: (False, "Image too bright")

# Test case 4: Too small
Input: 150x150 image
Expected: (False, "Image too small")

# Test case 5: Blurry
Input: Out-of-focus image
Expected: (False, "Image too blurry")

# Test case 6: No face
Input: Image with no face
Expected: (False, "No face detected")

# Test case 7: Multiple faces
Input: Image with 2+ faces
Expected: (False, "Multiple faces detected")
```

**How to Test:**
```bash
cd backend
python3 -c "
from app import check_image_quality
import cv2

# Load test image
img = cv2.imread('test_images/good_image.jpg')
result = check_image_quality(img)
print(result)
"
```

### Test 2: Spoof Detection

**Purpose:** Verify anti-spoofing mechanisms

**Test Cases:**

```python
# Test case 1: Real face
Input: Live camera feed
Expected: (False, spoof_score < 0.5)

# Test case 2: Printed photo
Input: Photo of a photo
Expected: (True, spoof_score > 0.5)

# Test case 3: Screen display
Input: Photo of phone screen showing face
Expected: Should detect edges, possibly flag as spoof
```

**How to Test:**
```bash
python3 -c "
from app import detect_print_attack
import cv2

# Test with real face
real_img = cv2.imread('test_images/real_face.jpg')
result1 = detect_print_attack(real_img)
print(f'Real face: {result1}')

# Test with printed photo
print_img = cv2.imread('test_images/printed_photo.jpg')
result2 = detect_print_attack(print_img)
print(f'Printed photo: {result2}')
"
```

### Test 3: Face Encoding

**Purpose:** Verify face encoding generation

**Test Cases:**

```python
# Test case 1: Clear frontal face
Input: High-quality face image
Expected: 128-dimensional vector

# Test case 2: Same person, different angles
Input: 3 images of same person
Expected: Similar encodings (distance < 0.3)

# Test case 3: Different persons
Input: 2 images of different people
Expected: Different encodings (distance > 0.6)
```

---

## Integration Testing

### Test 4: Registration API

**Purpose:** Test user registration workflow

**Test Script:**
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "employee_id": "TEST001",
    "image": "data:image/jpeg;base64,..."
  }'
```

**Expected Behavior:**
1. ✓ Valid request returns 200
2. ✓ User saved to database
3. ✓ Face encoding generated
4. ✓ Face image stored
5. ✗ Duplicate ID returns 400
6. ✗ Invalid image returns 400
7. ✗ Missing fields returns 400

### Test 5: Authentication API

**Purpose:** Test authentication workflow

**Test Script:**
```bash
curl -X POST http://localhost:5000/api/authenticate \
  -H "Content-Type: application/json" \
  -d '{
    "image": "data:image/jpeg;base64,...",
    "action": "punch-in"
  }'
```

**Expected Behavior:**
1. ✓ Registered user recognized (200)
2. ✓ Attendance record created
3. ✓ Confidence score returned
4. ✗ Unregistered user rejected (401)
5. ✗ Poor quality image rejected (400)
6. ✗ Spoof attempt rejected (400)

### Test 6: Data Persistence

**Purpose:** Verify data is saved and loaded correctly

**Test Procedure:**
1. Register user
2. Stop server
3. Restart server
4. Attempt authentication
5. Verify user still recognized

**Expected Result:**
✓ User recognized after server restart

---

## Manual Testing Procedures

### Test Suite A: Registration Testing

**Test A1: Successful Registration**
1. Start camera
2. Enter valid name and employee ID
3. Position face in frame
4. Wait for quality indicators
5. Click "Register Face"

**Expected:**
- ✓ Success message displayed
- ✓ User appears in user list
- ✓ Face image saved

**Test A2: Duplicate Registration**
1. Attempt to register same employee ID again

**Expected:**
- ✗ Error: "Employee ID already registered"

**Test A3: Poor Quality Registration**
1. Attempt registration with:
   - Too dark environment
   - Blurry image
   - Face at extreme angle
   - Multiple faces in frame

**Expected:**
- ✗ Appropriate error message for each case

### Test Suite B: Authentication Testing

**Test B1: Successful Authentication**
1. Register user
2. Click "Punch In"
3. Position face in frame

**Expected:**
- ✓ Success message
- ✓ Name and confidence displayed
- ✓ Record appears in today's attendance

**Test B2: Unregistered User**
1. Use face not in database

**Expected:**
- ✗ Error: "Face not recognized"

**Test B3: Spoof Attempt**
1. Hold printed photo to camera
2. Attempt authentication

**Expected:**
- ✗ Error: "Possible spoof detected"

### Test Suite C: Lighting Conditions

**Test C1: Normal Indoor Lighting**
- ✓ Should work (95%+ accuracy expected)

**Test C2: Low Light**
- ⚠️ May work (70-85% accuracy)
- System should warn about brightness

**Test C3: Bright Sunlight**
- ⚠️ May work (80-90% accuracy)
- Avoid direct sunlight in frame

**Test C4: Backlit**
- ✗ Likely fails
- System should detect low brightness

### Test Suite D: Angles and Positions

**Test D1: Frontal Face (0°)**
- ✓ Optimal (98% accuracy)

**Test D2: Slight Turn (15°)**
- ✓ Good (95% accuracy)

**Test D3: Side Angle (30°)**
- ⚠️ Acceptable (80-90% accuracy)

**Test D4: Side Angle (45°)**
- ⚠️ Poor (60-80% accuracy)

**Test D5: Profile (90°)**
- ✗ Should fail (< 50% accuracy)

### Test Suite E: Appearance Variations

**Test E1: With/Without Glasses**
- ✓ Should work (minor effect)

**Test E2: Different Hairstyles**
- ✓ Should work (hair not primary feature)

**Test E3: Facial Hair Changes**
- ⚠️ May reduce accuracy slightly (5-10%)

**Test E4: Mask (50% face covered)**
- ✗ Expected to fail (< 40% accuracy)

---

## Performance Testing

### Test 7: Response Time

**Purpose:** Measure system performance

**Metrics to Collect:**
- Registration time
- Authentication time
- Image processing time
- API response time

**Test Procedure:**
```python
import time
import requests

# Test registration
start = time.time()
response = requests.post('http://localhost:5000/api/register', json=data)
elapsed = time.time() - start
print(f'Registration time: {elapsed:.2f}s')

# Test authentication
start = time.time()
response = requests.post('http://localhost:5000/api/authenticate', json=data)
elapsed = time.time() - start
print(f'Authentication time: {elapsed:.2f}s')
```

**Expected Performance:**
- Registration: < 2 seconds
- Authentication: < 1 second
- API response: < 100ms overhead

### Test 8: Concurrent Users

**Purpose:** Test system under load

**Test Procedure:**
1. Simulate 5 simultaneous registrations
2. Simulate 10 simultaneous authentications
3. Monitor response times and success rates

**Expected:**
- ✓ All requests complete successfully
- ✓ Response time increases linearly
- ⚠️ May queue requests over 10 concurrent

### Test 9: Database Scaling

**Purpose:** Test with large user database

**Test Procedure:**
1. Register 100 test users
2. Measure authentication time
3. Register 500 test users
4. Measure authentication time again

**Expected:**
- 100 users: < 200ms
- 500 users: < 500ms
- Linear degradation expected

---

## Security Testing

### Test 10: Photo Spoofing

**Test Cases:**
1. Color printed photo on paper
2. Black and white printout
3. Phone screen showing photo
4. Tablet screen showing photo
5. Magazine/newspaper photo

**Expected Results:**
- Texture analysis should catch paper prints
- Edge detection should flag screens
- Not all attempts will be caught (60-80% detection rate)

### Test 11: Video Replay

**Purpose:** Test against video replay attacks

**Test Procedure:**
1. Record video of registered user
2. Play video on screen
3. Attempt authentication

**Expected:**
- ⚠️ May not be detected (current limitation)
- Edge detection may help
- Note: Not foolproof

### Test 12: API Security

**Test Cases:**
1. SQL injection attempts
2. XSS in name fields
3. Malformed JSON
4. Oversized images
5. Missing required fields

**Expected:**
- ✓ All handled gracefully
- ✓ Appropriate error messages
- ✓ No crashes or exceptions

---

## Edge Case Testing

### Test 13: Twins and Lookalikes

**Test Procedure:**
1. Register twin A
2. Authenticate with twin B
3. Measure confidence score

**Expected:**
- ⚠️ System cannot reliably distinguish identical twins
- High confidence scores expected for both
- Document as known limitation

### Test 14: Aging

**Test Procedure:**
1. Use photos from different time periods
2. Test recognition with 1-year gap
3. Test recognition with 5-year gap

**Expected:**
- 1 year: ✓ Should work (95%+ accuracy)
- 5 years: ⚠️ Reduced accuracy (70-85%)
- Recommendation: Re-register every 2 years

### Test 15: Extreme Expressions

**Test Procedure:**
Test authentication with:
- Smiling
- Laughing
- Serious face
- Surprised expression

**Expected:**
- ✓ All should work (facial features consistent)
- Minor accuracy reduction (5-10%)

### Test 16: Camera Quality

**Test with different cameras:**
- 1080p webcam (good)
- 720p webcam (acceptable)
- 480p webcam (poor)
- Phone camera (good)
- Laptop camera (varies)

**Expected:**
- Better cameras = better accuracy
- Minimum 720p recommended

---

## Test Results Template

### Test Execution Log

| Test ID | Test Name | Date | Tester | Result | Notes |
|---------|-----------|------|--------|--------|-------|
| A1 | Successful Registration | | | ✓/✗ | |
| A2 | Duplicate Registration | | | ✓/✗ | |
| A3 | Poor Quality Registration | | | ✓/✗ | |
| B1 | Successful Authentication | | | ✓/✗ | |
| B2 | Unregistered User | | | ✓/✗ | |
| B3 | Spoof Attempt | | | ✓/✗ | |

### Performance Metrics

| Metric | Expected | Actual | Pass/Fail |
|--------|----------|--------|-----------|
| Registration Time | < 2s | | |
| Authentication Time | < 1s | | |
| Accuracy (Ideal) | 95%+ | | |
| Accuracy (Low Light) | 70%+ | | |
| Spoof Detection | 60%+ | | |

### Bug Report Template

```
Bug ID: 
Date Found:
Tester:
Severity: Critical / High / Medium / Low

Description:


Steps to Reproduce:
1. 
2. 
3. 

Expected Result:


Actual Result:


Screenshots/Logs:


Environment:
- Browser:
- OS:
- Camera:
```

---

## Automated Testing Script

```python
#!/usr/bin/env python3
"""
Automated test suite for Face Authentication Attendance System
"""

import requests
import cv2
import base64
import json
import time

API_URL = "http://localhost:5000/api"

def encode_image(image_path):
    """Encode image to base64"""
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')

def test_registration():
    """Test user registration"""
    print("Testing registration...")
    
    data = {
        "name": "Test User",
        "employee_id": "TEST001",
        "image": f"data:image/jpeg;base64,{encode_image('test_face.jpg')}"
    }
    
    response = requests.post(f"{API_URL}/register", json=data)
    assert response.status_code == 200, f"Registration failed: {response.text}"
    print("✓ Registration test passed")

def test_authentication():
    """Test authentication"""
    print("Testing authentication...")
    
    data = {
        "image": f"data:image/jpeg;base64,{encode_image('test_face.jpg')}",
        "action": "punch-in"
    }
    
    response = requests.post(f"{API_URL}/authenticate", json=data)
    assert response.status_code == 200, f"Authentication failed: {response.text}"
    
    result = response.json()
    assert result['confidence'] > 0.6, "Low confidence score"
    print(f"✓ Authentication test passed (confidence: {result['confidence']:.2%})")

def test_spoof_detection():
    """Test spoof detection"""
    print("Testing spoof detection...")
    
    data = {
        "image": f"data:image/jpeg;base64,{encode_image('printed_photo.jpg')}",
        "action": "punch-in"
    }
    
    response = requests.post(f"{API_URL}/authenticate", json=data)
    assert response.status_code == 400, "Spoof not detected"
    print("✓ Spoof detection test passed")

def test_performance():
    """Test performance metrics"""
    print("Testing performance...")
    
    # Registration time
    start = time.time()
    test_registration()
    reg_time = time.time() - start
    
    # Authentication time
    start = time.time()
    test_authentication()
    auth_time = time.time() - start
    
    print(f"Registration time: {reg_time:.2f}s")
    print(f"Authentication time: {auth_time:.2f}s")
    
    assert reg_time < 3, "Registration too slow"
    assert auth_time < 2, "Authentication too slow"
    print("✓ Performance test passed")

if __name__ == "__main__":
    print("=" * 50)
    print("Face Authentication System - Test Suite")
    print("=" * 50)
    
    try:
        test_registration()
        test_authentication()
        # test_spoof_detection()  # Uncomment if you have test images
        # test_performance()
        
        print("\n" + "=" * 50)
        print("All tests passed!")
        print("=" * 50)
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
    except Exception as e:
        print(f"\n✗ Error: {e}")
```

---

## Continuous Testing Checklist

### Daily Checks (Development)
- [ ] System starts without errors
- [ ] Camera initializes properly
- [ ] Registration works
- [ ] Authentication works
- [ ] UI responsive

### Weekly Checks
- [ ] Test with different cameras
- [ ] Test with different browsers
- [ ] Check error handling
- [ ] Review logs
- [ ] Performance monitoring

### Pre-Release Checklist
- [ ] All manual tests completed
- [ ] Performance benchmarks met
- [ ] Security tests passed
- [ ] Documentation updated
- [ ] Known issues documented
- [ ] Edge cases tested
- [ ] Cross-browser testing
- [ ] Code review completed

---

## Testing Best Practices

1. **Test in realistic conditions**
   - Actual office environment
   - Real cameras (not simulated)
   - Actual users (not stock photos)

2. **Document everything**
   - Test results
   - Failure cases
   - Performance metrics
   - User feedback

3. **Test edge cases**
   - Don't just test happy path
   - Try to break the system
   - Test boundary conditions

4. **Automate where possible**
   - Regression tests
   - Performance monitoring
   - API testing

5. **Get diverse testers**
   - Different demographics
   - Different devices
   - Different environments

---

**Last Updated:** January 2026  
**Version:** 1.0
