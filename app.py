"""
Interview Copilot — Flask Web Application
Main entry point. Serves the frontend and provides the analysis API.
Delegates the heavy analysis to pipeline_worker.py via subprocess
to avoid WSGI/PyTorch/KeyBERT deadlock issues.
"""

import os
import sys
import json
import subprocess
import traceback
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# ── App Configuration ────────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, 'static')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path='/static')
CORS(app)

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ── File Parsing Helpers ─────────────────────────────────────────────

def extract_text_from_pdf(file_storage):
    """Extract text from an uploaded PDF file."""
    try:
        import pdfplumber
        import io
        pdf_bytes = file_storage.read()
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            text = '\n'.join(
                page.extract_text() or '' for page in pdf.pages
            )
        return text.strip()
    except Exception as e:
        return f"[Error extracting PDF: {e}]"


def extract_text_from_docx(file_storage):
    """Extract text from an uploaded DOCX file."""
    try:
        from docx import Document
        import io
        docx_bytes = file_storage.read()
        doc = Document(io.BytesIO(docx_bytes))
        text = '\n'.join(p.text for p in doc.paragraphs)
        return text.strip()
    except Exception as e:
        return f"[Error extracting DOCX: {e}]"


def extract_text_from_upload(file_storage):
    """Auto-detect file type and extract text."""
    filename = file_storage.filename.lower()
    if filename.endswith('.pdf'):
        return extract_text_from_pdf(file_storage)
    elif filename.endswith('.docx'):
        return extract_text_from_docx(file_storage)
    else:
        return file_storage.read().decode('utf-8', errors='replace').strip()


# ── Routes: Static Frontend ─────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory(STATIC_DIR, 'index.html')


@app.route('/css/<path:path>')
def serve_css(path):
    return send_from_directory(os.path.join(STATIC_DIR, 'css'), path)


@app.route('/js/<path:path>')
def serve_js(path):
    return send_from_directory(os.path.join(STATIC_DIR, 'js'), path)


# ── Routes: API ──────────────────────────────────────────────────────

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    Analysis endpoint. Parses inputs, then delegates the heavy ML pipeline
    to pipeline_worker.py via subprocess (avoids WSGI/KeyBERT deadlocks).
    """
    # Parse input — support both JSON and form data
    if request.content_type and 'multipart/form-data' in request.content_type:
        company = request.form.get('company', '')
        role = request.form.get('role', '')
        jd_text = request.form.get('jd_text', '')
        resume_text = request.form.get('resume_text', '')

        # Handle file uploads
        if 'jd_file' in request.files and request.files['jd_file'].filename:
            jd_text = extract_text_from_upload(request.files['jd_file'])
        if 'resume_file' in request.files and request.files['resume_file'].filename:
            resume_text = extract_text_from_upload(request.files['resume_file'])
    else:
        data = request.get_json() or {}
        company = data.get('company', '')
        role = data.get('role', '')
        jd_text = data.get('jd_text', '')
        resume_text = data.get('resume_text', '')

    # Validate
    if not jd_text or not resume_text:
        return jsonify({
            'success': False,
            'error': 'Both Job Description and Resume are required.'
        }), 400

    try:
        # Build input for the worker subprocess
        worker_input = json.dumps({
            'company': company,
            'role': role,
            'jd_text': jd_text,
            'resume_text': resume_text,
        })

        # Create a secure temporary file for the JSON result
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as tmp_file:
            result_file_path = tmp_file.name

        # Find the Python interpreter in the current venv
        python_bin = sys.executable

        # Run the pipeline worker as a subprocess
        # stderr goes to Flask console, stdout goes to Flask console, result goes to temp file
        print(f'[Flask] Starting pipeline worker subprocess...', flush=True)
        proc = subprocess.Popen(
            [python_bin, os.path.join(BASE_DIR, 'pipeline_worker.py'), '--output', result_file_path],
            stdin=subprocess.PIPE,
            stdout=sys.stdout,  # Inherit stdout
            stderr=sys.stderr,  # Inherit stderr
            text=True,
            cwd=BASE_DIR,
        )
        proc.communicate(input=worker_input, timeout=300)

        # Parse the worker's JSON output securely from the file
        if not os.path.exists(result_file_path) or os.path.getsize(result_file_path) == 0:
            raise RuntimeError(f'Worker produced no output file (exit code: {proc.returncode})')

        with open(result_file_path, 'r') as f:
            result = json.load(f)

        # Clean up
        os.remove(result_file_path)

        print(f'[Flask] Worker done. Success={result.get("success")}', flush=True)

        if not result.get('success'):
            return jsonify(result), 500

        return jsonify(result)

    except subprocess.TimeoutExpired:
        return jsonify({
            'success': False,
            'error': 'Analysis timed out after 5 minutes. Please try again.'
        }), 504
    except json.JSONDecodeError as e:
        return jsonify({
            'success': False,
            'error': f'Failed to parse worker output: {e}'
        }), 500
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
        }), 500


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'version': '1.0.0'})


# ── Entrypoint ───────────────────────────────────────────────────────

if __name__ == '__main__':
    print("\n🎯 Interview Copilot is running!")
    print("   Open http://localhost:5001 in your browser\n")
    app.run(debug=True, host='0.0.0.0', port=5001, use_reloader=False)
