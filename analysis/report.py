from jinja2 import Template
import json


REPORT_TMPL = """
<html>
<head><title>Assessment Report</title></head>
<body>
  <h1>Database Assessment Report</h1>
  <h2>MCP</h2>
  <pre>{{ mcp }}</pre>
  <h2>SQL Server</h2>
  {% if sql_error %}
    <pre style="color:red">{{ sql_error }}</pre>
  {% else %}
    {% for db in sql.databases %}
      <h3>Database: {{ db.name }}</h3>
      {% for s in db.schemas %}
        <h4>Schema: {{ s.schema }}</h4>
        <ul>
        {% for t in s.tables %}
          <li>{{ t.table }} — rows: {{ t.rows }}</li>
        {% endfor %}
        </ul>
      {% endfor %}
    {% endfor %}
  {% endif %}

  <h2>Storage</h2>
  {% if storage_error %}
    <pre style="color:red">{{ storage_error }}</pre>
  {% else %}
    {% if storage.type == 's3' %}
      <p><strong>Total Bucket Size: {{ storage.total_size_gb }} GB</strong></p>
      <p>Count: {{ storage.count }}</p>
      <p>Truncated: {{ storage.truncated }}</p>
      <p>Key Count: {{ storage.key_count }}</p>
      <ul>
      {% for obj in storage.objects %}
        <li>Name: {{ obj.name }}, Size: {{ obj.size }}, Type: {{ obj.type }}, Last Modified: {{ obj.last_modified }}</li>
      {% endfor %}
      </ul>
    {% elif storage.type == 'azure' %}
      <p>Count: {{ storage.count }}</p>
      <p>Total Size: {{ storage.total_size_gb }} GB</p>
      <ul>
      {% for blob in storage.blobs %}
        <li>Name: {{ blob.name }}, Size: {{ blob.size }}</li>
      {% endfor %}
      </ul>
    {% elif storage.type == 'local' %}
      <ul>
      {% for file in storage.local_files %}
        <li>File: {{ file.file }}, Rows: {{ file.rows }}, Columns: {{ file.columns }}</li>
      {% endfor %}
      </ul>
    {% else %}
      <pre>{{ storage }}</pre>
    {% endif %}
  {% endif %}

</body>
</html>
"""


def generate_html_report(payload, out_path):
    t = Template(REPORT_TMPL)
    rendered = t.render(mcp=json.dumps(payload.get('mcp', {}), indent=2),
                        sql=payload.get('sql', {}),
                        storage=json.dumps(payload.get('storage', {}), indent=2),
                        sql_error=payload.get('sql_error'))
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(rendered)
