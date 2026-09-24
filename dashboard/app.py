import json
import os

from flask import Flask, render_template_string

app = Flask(__name__)

REPORT_DIR = "reports"

HTML = """
<!doctype html>
<html>
<head>
<title>Recon Dashboard</title>

<style>
body {
    background: #111;
    color: white;
    font-family: Arial;
    padding: 20px;
}

table {
    border-collapse: collapse;
    width: 100%;
    margin-top: 20px;
}

th, td {
    border: 1px solid #444;
    padding: 8px;
    text-align: center;
}

th {
    background: #222;
}

h1 {
    color: red;
}
</style>
</head>

<body>

<h1>🔴 Recon Dashboard</h1>

{% for report in reports %}

<h2>Target: {{ report.target }}</h2>
<p>Time: {{ report.timestamp }}</p>

<h3>Ports</h3>
<table>
<tr><th>Host</th><th>Port</th><th>Service</th></tr>

{% for host, ports in report.ports.items() %}
    {% for p in ports %}
    <tr>
        <td>{{ host }}</td>
        <td>{{ p.port }}</td>
        <td>{{ p.service }}</td>
    </tr>
    {% endfor %}
{% endfor %}
</table>

<h3>Directories</h3>
<table>
<tr><th>URL</th><th>Status</th></tr>

{% for host, dirs in report.directories.items() %}
    {% for d in dirs %}
    <tr>
        <td>{{ d.url }}</td>
        <td>{{ d.status }}</td>
    </tr>
    {% endfor %}
{% endfor %}
</table>

<hr>

{% endfor %}

</body>
</html>
"""


def load_reports():
    reports = []

    if not os.path.exists(REPORT_DIR):
        return reports

    for file in os.listdir(REPORT_DIR):
        if file.endswith(".json"):
            with open(os.path.join(REPORT_DIR, file)) as f:
                reports.append(json.load(f))

    return reports


@app.route("/")
def index():
    reports = load_reports()
    return render_template_string(HTML, reports=reports)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)

