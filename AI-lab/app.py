from flask import Flask, request, jsonify, render_template
from extractor.parser import ProfileExtractor
from utils.storage import save_profile
import sys

app = Flask(__name__)

# Initialize the extractor
try:
    extractor = ProfileExtractor()
except Exception as e:
    print(f"Error initializing ProfileExtractor: {e}")
    extractor = None

@app.route('/')
def home():
    """Serve the frontend dashboard."""
    return render_template('index.html')

@app.route('/extract-profile', methods=['POST'])
def extract_profile_endpoint():
    """
    Endpoint to extract profile information from user input text.
    """
    if not request.is_json:
        return jsonify({
            "status": "failure",
            "message": "Input must be JSON"
        }), 400

    data = request.get_json()
    text = data.get('text')

    if not text:
        return jsonify({
            "status": "failure",
            "message": "Missing 'text' field in JSON"
        }), 400

    if not extractor:
        return jsonify({
            "status": "failure",
            "message": "NLP engine not initialized"
        }), 500

    try:
        # 1. Extract information
        profile_result = extractor.parse(text)
        
        if not profile_result:
            return jsonify({
                "status": "failure",
                "message": "Extraction failed or empty text provided"
            }), 400

        # 2. Save data to JSON and CSV
        saved_data = save_profile(profile_result)

        # 3. Return response
        response = {
            "status": "success",
            "data": saved_data
        }
        return jsonify(response), 200

    except Exception as e:
        return jsonify({
            "status": "failure",
            "message": f"An error occurred: {str(e)}"
        }), 500

if __name__ == '__main__':
    # Default port set to 5000
    app.run(debug=True, port=5000)
