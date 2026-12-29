from flask import Flask, request, send_file, render_template
import os

from src.application.use_cases.outline_pdf import OutlinePDFUseCase
from src.application.dto.outline_request import OutlineRequest
from src.domain.services.outline_service import OutlineService
from src.infrastructure.ghostscript.adapter import GhostscriptAdapter
from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/outline', methods=['POST'])
def outline():
    input_pdf = request.files['file']
    input_path = '/tmp/input.pdf'
    output_path = '/tmp/output.pdf'
    input_pdf.save(input_path)

    adapter = GhostscriptAdapter()
    service = OutlineService(pdf_processor=adapter)
    repo = InMemoryJobRepository()
    use_case = OutlinePDFUseCase(service, repo)

    request_obj = OutlineRequest(input_path=input_path, output_path=output_path)
    response = use_case.execute(request_obj)

    if response.success:
        return send_file(output_path, mimetype='application/pdf')
    return {"error": response.error_message}, 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
