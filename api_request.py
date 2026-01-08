# Tuya Device Info Query Script
# Usage: python api_request.py [device_id]
# If device_id is not provided, uses TUYA_DEVICE_ID from .env file

import hashlib
import hmac
import json
import os
import sys
import time
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

CLIENT_ID = os.getenv("TUYA_CLIENT_ID")
CLIENT_SECRET = os.getenv("TUYA_CLIENT_SECRET")
ACCESS_TOKEN = os.getenv("TUYA_ACCESS_TOKEN")
BASE_URL = os.getenv("TUYA_BASE_URL", "https://openapi.tuyaeu.com")

# Device ID: command-line argument takes priority, otherwise use .env
if len(sys.argv) > 1:
    DEVICE_ID = sys.argv[1]
else:
    DEVICE_ID = os.getenv("TUYA_DEVICE_ID")

# Validate required configuration
if not all([CLIENT_ID, CLIENT_SECRET, ACCESS_TOKEN, DEVICE_ID]):
    print("Error: Missing required configuration!")
    print("Please ensure .env file contains:")
    print("  TUYA_CLIENT_ID, TUYA_CLIENT_SECRET, TUYA_ACCESS_TOKEN, TUYA_DEVICE_ID")
    print("Or pass device_id as command-line argument: python api_request.py <device_id>")
    sys.exit(1)

def calculate_sign(client_id, secret, t, access_token, method, path, body=""):
    """Calculate Tuya API signature"""
    # String to sign: client_id + access_token + t + nonce + stringToSign
    # For GET: stringToSign = method + "\n" + content_sha256 + "\n" + "" + "\n" + path
    content_hash = hashlib.sha256(body.encode()).hexdigest()
    string_to_sign = f"{method}\n{content_hash}\n\n{path}"
    sign_str = client_id + access_token + t + string_to_sign
    sign = hmac.new(secret.encode(), sign_str.encode(), hashlib.sha256).hexdigest().upper()
    return sign

def tuya_get(path):
    """Make authenticated GET request to Tuya API"""
    t = str(int(time.time() * 1000))
    sign = calculate_sign(CLIENT_ID, CLIENT_SECRET, t, ACCESS_TOKEN, "GET", path)
    
    headers = {
        "client_id": CLIENT_ID,
        "access_token": ACCESS_TOKEN,
        "sign": sign,
        "t": t,
        "sign_method": "HMAC-SHA256",
        "Content-Type": "application/json"
    }
    
    response = requests.get(f"{BASE_URL}{path}", headers=headers)
    return response.json()

def format_json(data):
    """Format JSON with proper unicode handling"""
    return json.dumps(data, indent=2, ensure_ascii=False)

# Output file
output_file = f"{DEVICE_ID}.txt"
output_lines = []

def log(text):
    """Print and collect output"""
    print(text)
    output_lines.append(text)

# ============================================================
# Header - Show which device we're querying
# ============================================================
log("=" * 60)
log(f"TUYA DEVICE INFORMATION QUERY")
log(f"Device ID: {DEVICE_ID}")
log(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
log("=" * 60)
log("")

# ============================================================
# 1. Query Device Details in Bulk
# ============================================================
log("=" * 60)
log("1. DEVICE DETAILS (Query Device Details in Bulk)")
log("=" * 60)
res_details = tuya_get(f"/v2.0/cloud/thing/batch?device_ids={DEVICE_ID}")
if not res_details.get("success", False):
    log(f"Error: {res_details}")
else:
    log(format_json(res_details))
log("")

# ============================================================
# 2. Get the specifications and properties of the device
# ============================================================
log("=" * 60)
log("2. DEVICE SPECIFICATIONS AND PROPERTIES")
log("=" * 60)
res_spec = tuya_get(f"/v1.0/iot-03/devices/{DEVICE_ID}/specification")
if not res_spec.get("success", False):
    log(f"Error: {res_spec}")
else:
    log(format_json(res_spec))
log("")

# ============================================================
# 3. Get the instruction set of the device (functions)
# ============================================================
log("=" * 60)
log("3. DEVICE FUNCTIONS (Instruction Set)")
log("=" * 60)
res_functions = tuya_get(f"/v1.0/iot-03/devices/{DEVICE_ID}/functions")
if not res_functions.get("success", False):
    log(f"Error: {res_functions}")
else:
    log(format_json(res_functions))
log("")

# ============================================================
# 4. Fetch device shadow (contains dp_id for every code)
# ============================================================
log("=" * 60)
log("4. DEVICE SHADOW PROPERTIES")
log("=" * 60)
res_shadow = tuya_get(f"/v2.0/cloud/thing/{DEVICE_ID}/shadow/properties")
if not res_shadow.get("success", False):
    log(f"Error: {res_shadow}")
else:
    log(format_json(res_shadow))
    log("")
    log("--- Properties Summary ---")
    for prop in res_shadow.get("result", {}).get("properties", []):
        log(f"{prop.get('dp_id', '?'):>4}  {prop.get('code', 'unknown'):25}  {prop.get('type', '?'):8}  value={prop.get('value', 'N/A')}")

# Save everything to file
with open(output_file, "w", encoding="utf-8") as f:
    f.write("\n".join(output_lines))

print("")
print(f"Results saved to: {output_file}")