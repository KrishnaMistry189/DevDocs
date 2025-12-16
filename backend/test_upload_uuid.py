import requests
import os
import uuid

# Create a simple test file
test_content = "# Test Document\n\nThis is a test."
with open("test_doc.md", "w") as f:
    f.write(test_content)

# Try to upload with valid UUID
test_uuid = str(uuid.uuid4())
print(f"Testing with UUID: {test_uuid}")

try:
    with open("test_doc.md", "rb") as f:
        files = {"file": ("test_doc.md", f, "text/markdown")}
        data = {"user_id": test_uuid}
        
        response = requests.post(
            "http://localhost:8000/upload",
            files=files,
            data=data
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
except Exception as e:
    print(f"Error: {e}")
finally:
    # Clean up
    if os.path.exists("test_doc.md"):
        os.remove("test_doc.md")



