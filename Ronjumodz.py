from flask import Flask, jsonify, request
import requests
import json
import sys

app = Flask(__name__)

# Credits
# @Ronjumodz | 

WESTEROS_URL = "https://westeros.famapp.in/txn/create/payout/add/"

# IMPORTANT: The 'authorization' token provided in the original script
# might be time-sensitive or user-specific. If the API stops working,
# this token is likely the first thing to check and update.
HEADERS = {
  'User-Agent': "A015 | Android 15 | Dalvik/2.1.0 | Tetris | 318D0D6589676E17F88CCE03A86C2591C8EBAFBA |  (Build -1) | 3DB5HIEMMG",
  'Accept': "application/json",
  'Content-Type': "application/json",
  'authorization': "Token eyJlbmMiOiJBMjU2Q0JDLUhTNTEyIiwiZXBrIjp7Imt0eSI6Ik9LUCIsImNydiI6Ilg0NDgiLCJ4IjoiRzJNSVdSaGRFTTliYmk2WnFVUG5VQVZDZnVZbXZWV2RKTXNVVi1leTk3Tk51aDJBcmoxSHp3bDNyTG10VXFJckdhM0JVOVRsWmhJIn0sImFsZyI6IkVDREgtRVMifQ..mp9sQ1oqa7ryjMbsilUm1Q.iRGAvS2s-5_0i12i1cU_Y3_c8IKILF-gRTolEQnz9c3MzKATt_ppmElqeCQL60k4t2PhpvfYNy74w9CPvh8A0T_nCYqT23EAS0jvT4ut-993_JB8qP-kczSYLrA69vlknTZ093hKBlkJSWOXfpIkW5wuH1dX28rUe0HJwTaYPVxfyxLzDs8JvXCRTymP-5LMCfldukYryJd-C8PvZIk0HdAS1Y2sN9HQubxEbPFHR73jlO_WQo5MsvLTuDN6TRHPxknpUqx4jN4uLdj6G7XoDQ.z9kfuFgiC17LrewbLmk0Fgw0HPQq1RDZuWAAo71IhRg"
}

def fetch_fampay_pii(upi_id):
    """
    Fetches PII for a FamPay UPI ID.
    Returns a dictionary with user info or an error message.
    """
    
    payload = {
        "upi_string": f"upi://pay?pa={upi_id}",
        "init_mode": "00",
        "is_uploaded_from_gallery": False
    }
    
    try:
        response = requests.post(WESTEROS_URL, data=json.dumps(payload), headers=HEADERS, timeout=10)
        response.raise_for_status() # Raise HTTPError for bad responses (4xx or 5xx)
        data = response.json()
        
        user_info = data.get("user", {})
        if not user_info:
            return {"error": f"'user' object not found in the response for {upi_id}.", "status_code": 404}

        first_name = user_info.get("first_name", "")
        last_name = user_info.get("last_name", "")
        full_name = f"{first_name} {last_name}".strip()
        
        phone_number = user_info.get("contact", {}).get("phone_number")

        final_output = {
            "name": full_name,
            "upi_id": upi_id,
            "mobile_number": phone_number,
            "credits": "@Ronjumodz "
        }
        
        return final_output

    except requests.exceptions.HTTPError as e:
        return {"error": f"API Request Error: HTTP {e.response.status_code} - {e.response.text}", "status_code": e.response.status_code}
    except requests.exceptions.ConnectionError as e:
        return {"error": f"API Connection Error: {e}", "status_code": 503}
    except requests.exceptions.Timeout:
        return {"error": "API Request timed out.", "status_code": 408}
    except requests.exceptions.RequestException as e:
        return {"error": f"An unexpected API request error occurred: {e}", "status_code": 500}
    except json.JSONDecodeError:
        return {"error": "Failed to decode JSON response from the FamPay API.", "status_code": 500}
    except Exception as e:
        return {"error": f"An internal server error occurred: {e}", "status_code": 500}

@app.route('/fampay_pii', methods=['GET'])
def get_fampay_pii():
    """
    Flask API endpoint to fetch FamPay PII using a UPI ID.
    Usage: GET /fampay_pii?upi_id=<target_upi_id>
    """
    upi_id = request.args.get('upi_id')

    if not upi_id:
        return jsonify({"error": "Missing 'upi_id' query parameter. Usage: /fampay_pii?upi_id=someuser@fam", "credits": "@Ronjumod"}), 400

    if "@fam" not in upi_id.lower():
        # You can choose to still process or warn. Here we will warn and proceed.
        print(f"[!] Warning: This script is optimized for '@fam' UPIs. You may get limited or no data for {upi_id}.", file=sys.stderr)

    result = fetch_fampay_pii(upi_id)

    if "error" in result:
        status_code = result.get("status_code", 500)
        result["credits"] = "@Ronjumodz" # Add credits to error responses too
        return jsonify(result), status_code
    else:
        return jsonify(result), 200

if __name__ == '__main__':
    # To run this Flask app:
    # 1. Save it as a .py file (e.g., app.py)
    # 2. Run from your terminal: python app.py
    # 3. Access in your browser or with cURL: http://127.0.0.1:5000/fampay_pii?upi_id=targetname@fam
    app.run(debug=True, host='0.0.0.0', port=5000)
