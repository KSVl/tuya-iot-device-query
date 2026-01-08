# Tuya Device Properties Query

A Python tool to query Tuya IoT device properties and specifications via the Tuya Cloud API. The output helps create device profiles (YAML files) for [tuya-local](https://github.com/make-all/tuya-local) Home Assistant integration.

## Purpose

When setting up [tuya-local](https://github.com/make-all/tuya-local) for Home Assistant, you need to know your device's Data Points (DPs) and their mappings. This tool queries the Tuya Cloud API to retrieve:

- **Device Details** — device info, model, category, online status
- **Specifications & Properties** — all available data points with types and value ranges
- **Functions (Instruction Set)** — commands the device accepts
- **Shadow Properties** — current DP values and their codes

## Prerequisites

- Python 3.8+
- Tuya IoT Platform account with a Cloud Project
- Device linked to your Tuya Cloud Project

### Required Python packages

```bash
pip install requests python-dotenv
```

## Setup

### 1. Get Tuya API Credentials

1. Go to [Tuya IoT Platform](https://iot.tuya.com/)
2. Create a Cloud Project (or use existing)
3. Link your devices to the project
4. Note down:
   - **Client ID** (Access ID)
   - **Client Secret** (Access Secret)
   - **Access Token** (from API Explorer or OAuth)
   - **Device ID** (from device list)

### 2. Create `.env` file

Create a `.env` file in the project directory:

```env
TUYA_CLIENT_ID=your_client_id_here
TUYA_CLIENT_SECRET=your_client_secret_here
TUYA_ACCESS_TOKEN=your_access_token_here
TUYA_DEVICE_ID=your_default_device_id_here
TUYA_BASE_URL=https://openapi.tuyaeu.com
```

> **Note:** Choose the correct `BASE_URL` for your region:
> - China: `https://openapi.tuyacn.com`
> - Western America: `https://openapi.tuyaus.com`
> - Eastern America: `https://openapi-ueaz.tuyaus.com`
> - Central Europe: `https://openapi.tuyaeu.com`
> - Western Europe: `https://openapi-weaz.tuyaeu.com`
> - India: `https://openapi.tuyain.com`

## Usage

### Query default device (from .env)

```bash
python api_request.py
```

### Query specific device

```bash
python api_request.py <device_id>
```

### Example

```bash
python api_request.py bf2ebb8b1983898383ft28
```

## Output

The script outputs to both console and a text file named `<device_id>.txt`.

### Sample output structure

```
============================================================
TUYA DEVICE INFORMATION QUERY
Device ID: bf2ebb8b1983898383ft28
Timestamp: 2026-01-08 15:30:00
============================================================

============================================================
1. DEVICE DETAILS (Query Device Details in Bulk)
============================================================
{ ... device info JSON ... }

============================================================
2. DEVICE SPECIFICATIONS AND PROPERTIES
============================================================
{ ... specifications JSON with DP definitions ... }

============================================================
3. DEVICE FUNCTIONS (Instruction Set)
============================================================
{ ... available commands JSON ... }

============================================================
4. DEVICE SHADOW PROPERTIES
============================================================
{ ... current DP values JSON ... }

--- Properties Summary ---
 101  basic_indicator            bool      value=True
 103  basic_flip                 bool      value=False
 ...
```

## Creating tuya-local Device Profile

Use the output to create a YAML device profile for tuya-local:

1. Find your device's **category** in section 1 (e.g., `sp` for smart plug)
2. Map **dp_id** values from section 4 to tuya-local entities
3. Use **specifications** from section 2 for value ranges and enums

### Example YAML mapping

From output:
```
 101  basic_indicator    bool    value=True
 103  basic_flip         bool    value=False
```

To tuya-local YAML:
```yaml
- entity: switch
  name: Indicator Light
  dps:
    - id: 101
      type: boolean
      name: switch
```

## Token Refresh

Tuya access tokens expire periodically. When you get authentication errors:

1. Go to Tuya IoT Platform → API Explorer
2. Run any API call to get a fresh token
3. Update `TUYA_ACCESS_TOKEN` in your `.env` file

## Security

- Never commit `.env` file to version control
- Add `.env` to your `.gitignore`:
  ```
  .env
  *.txt
  ```

## License

MIT
