from flask import Flask, request, jsonify
from flask_cors import CORS # 1. Import CORS

app = Flask(__name__)
CORS(app) # 2. This allows Port 5500 to talk to Port 8001

@app.route('/convert', methods=['POST'])
def convert():
    data = request.json
    java_code = data.get('code')
    
    # --- YOUR ML HYBRID MODEL LOGIC HERE ---
    # result = your_model.predict(java_code)
    python_code = f"# Converted Output\nprint('Hello from Python')" 
    # ---------------------------------------

    return jsonify({"python_result": python_code})

if __name__ == '__main__':
    app.run(port=8001, debug=True)