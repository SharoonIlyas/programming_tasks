import urllib.request
import urllib.error
import json
import time

BASE_URL = "http://127.0.0.1:8000/api/accounts"

def make_request(endpoint, data=None):
    url = f"{BASE_URL}/{endpoint}/"
    headers = {'Content-Type': 'application/json'}
    
    if data:
        data_bytes = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method='POST')
    else:
        req = urllib.request.Request(url, headers=headers)
        
    try:
        with urllib.request.urlopen(req) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as e:
        try:
             return e.code, json.load(e)
        except:
             return e.code, e.read().decode('utf-8')
    except urllib.error.URLError as e:
        return None, str(e)

def test_register():
    print("Testing Register API...")
    
    # Test Data
    user_id = f"testuser_{int(time.time())}"
    email = f"test_{int(time.time())}@example.com"
    payload = {
        "user_id": user_id,
        "name": "Test User",
        "email": email,
        "password": "password123",
        "role": "student"
    }
    
    # 1. Successful Registration
    status, response = make_request("register", payload)
    if status == 201:
        print("[PASS] Registration successful")
    else:
        print(f"[FAIL] Registration failed: {status} - {response}")
        return None, None

    # 2. Duplicate Registration (should fail)
    status, response = make_request("register", payload)
    if status == 400:
        print("[PASS] Duplicate registration prevented")
    else:
        print(f"[FAIL] Duplicate registration not prevented: {status} - {response}")

    return email, "password123"

def test_login(email, password):
    print("\nTesting Login API...")
    
    if not email:
        print("Skipping login test due to registration failure")
        return

    # 1. Successful Login
    payload = {
        "email": email,
        "password": password
    }
    status, response = make_request("login", payload)
    if status == 200:
        print("[PASS] Login successful")
        if "user" in response and "password" not in response["user"]:
             print("[PASS] User data returned without password")
        else:
             print("[FAIL] User data format incorrect (or password exposed)")
    else:
        print(f"[FAIL] Login failed: {status} - {response}")

    # 2. Invalid Password
    payload["password"] = "wrongpassword"
    status, response = make_request("login", payload)
    if status == 401:
        print("[PASS] Invalid password rejected")
    else:
        print(f"[FAIL] Invalid password not rejected properly: {status} - {response}")

    # 3. Non-existent User
    payload = {
        "email": "nonexistent@example.com",
        "password": "password123"
    }
    status, response = make_request("login", payload)
    if status == 401 or status == 404:
        print("[PASS] Non-existent user handled (Secure Response)")
    else:
        print(f"[FAIL] Non-existent user not handled properly: {status} - {response}")

def test_delete(email, password):
    print("\nTesting Delete User API...")
    payload = {
        "email": email,
        "password": password
    }
    
    # Send DELETE request
    url = f"{BASE_URL}/delete/"
    headers = {'Content-Type': 'application/json'}
    data_bytes = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data_bytes, headers=headers, method='DELETE')
    
    try:
        with urllib.request.urlopen(req) as response:
            status, data = response.status, json.load(response)
    except urllib.error.HTTPError as e:
        status, data = e.code, json.load(e)
    
    if status == 200:
        print("[PASS] Deletion successful")
    else:
        print(f"[FAIL] Deletion failed: {status} - {data}")

if __name__ == "__main__":
    email, password = test_register()
    if email:
        test_login(email, password)
        test_delete(email, password)
