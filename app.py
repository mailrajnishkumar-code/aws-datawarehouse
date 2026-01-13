from flask import Flask, render_template, request, redirect, url_for, send_file
import os
import json
from datetime import datetime

# Disable SSL verification for Azure and AWS SDKs (dev only)
os.environ['AWS_CA_BUNDLE'] = ''  # or set to cert file if available

from connectors import sqlserver, mcp, storage
from analysis import report as reportgen

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('reports', exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/assess', methods=['POST'])
def assess():
    payload = {}
    # MCP settings (placeholder)
    mcp_cfg = {
        'host': request.form.get('mcp_host'),
        'port': request.form.get('mcp_port'),
        'api_key': request.form.get('mcp_api_key')
    }
    payload['mcp'] = mcp.check_mcp(mcp_cfg)

    # SQL Server settings
    sql_cfg = {
        'host': request.form.get('sql_host'),
        'port': request.form.get('sql_port') or '1433',
        'username': request.form.get('sql_user'),
        'password': request.form.get('sql_pass'),
        'database': request.form.get('sql_db') or ''
    }
    try:
        payload['sql'] = sqlserver.assess_sql_server(sql_cfg)
    except Exception as e:
        payload['sql_error'] = str(e)

    # Storage / file ingestion
    storage_cfg = {
        'type': request.form.get('storage_type'),
        's3_bucket': request.form.get('s3_bucket'),
        's3_key': request.form.get('s3_key'),
        's3_region': request.form.get('s3_region'),
        'aws_access_key': request.form.get('aws_access_key'),
        'aws_secret_key': request.form.get('aws_secret_key'),
        'azure_account': request.form.get('azure_account'),
        'azure_key': request.form.get('azure_key'),
        'azure_container': request.form.get('azure_container'),
        'local_dir': app.config['UPLOAD_FOLDER']
    }
    # Handle file uploads for local
    if 'local_files' in request.files:
        files = request.files.getlist('local_files')
        for file in files:
            if file.filename:
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], file.filename))
    try:
        payload['storage'] = storage.assess_storage(storage_cfg)
    except Exception as e:
        payload['storage_error'] = str(e)

    # Generate report
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    out_path = os.path.join('reports', f'report_{ts}.html')
    reportgen.generate_html_report(payload, out_path)

    return redirect(url_for('view_report', name=os.path.basename(out_path)))


@app.route('/reports/<name>')
def view_report(name):
    path = os.path.join('reports', name)
    if not os.path.exists(path):
        return 'Report not found', 404
    return send_file(path)


if __name__ == '__main__':
    app.run(debug=True)
