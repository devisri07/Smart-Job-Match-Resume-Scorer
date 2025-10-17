from flask import Flask, request, render_template
import fitz  # PyMuPDF
from analyse_pdf import analyse_resume_gemini
import os

# Initialize Flask app
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Ensure API key is loaded from environment
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    print("Warning: GEMINI_API_KEY not found in environment variables. Generative AI will not work.")

# Function to extract text from PDF
def extract_text_from_resume(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return ""

# Main route
@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error_message = None

    if request.method == "POST":
        resume_file = request.files.get("resume")
        job_description = request.form.get("job_description")

        if not resume_file or not job_description:
            error_message = "Please upload a resume and provide a job description."
            return render_template("index.html", result=None, error=error_message)

        # Only allow PDF for now
        if resume_file.filename.endswith(".pdf"):
            pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], resume_file.filename)
            resume_file.save(pdf_path)

            # Extract text
            resume_content = extract_text_from_resume(pdf_path)

            # Analyse resume with try-except
            try:
                result = analyse_resume_gemini(resume_content, job_description)
            except Exception as e:
                error_message = f"Error analyzing resume: {str(e)}"
        else:
            error_message = "Only PDF files are supported."

    return render_template("index.html", result=result, error=error_message)

# Optional local debug
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


