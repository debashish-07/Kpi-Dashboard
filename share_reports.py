#!/usr/bin/env python3
"""
Simple Web Server for Sharing KPI Reports
Access PDF and charts via web browser from any device on the network.
"""

import http.server
import os
import socket
import socketserver
import webbrowser

DEFAULT_PORT = 8000


class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()

    def do_GET(self) -> None:
        # Serve index even when query params are present (e.g., /?id=...)
        path_only = self.path.split('?', 1)[0]
        if path_only == '/':
            self.path = '/index.html'
        else:
            self.path = path_only

        # Provide empty favicon to avoid 404 noise
        if self.path == '/favicon.ico':
            self.send_response(200)
            self.send_header('Content-Type', 'image/x-icon')
            self.send_header('Content-Length', '0')
            self.end_headers()
            return

        return super().do_GET()

    def guess_type(self, path: os.PathLike[str] | str) -> str:
        # Ensure HTML served with UTF-8 so browsers render correctly
        ctype = super().guess_type(path)
        if ctype.startswith('text/html'):
            return 'text/html; charset=utf-8'
        return ctype


def human_size(num_bytes: int) -> str:
    """Return human readable size."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if num_bytes < 1024 or unit == 'GB':
            return f"{num_bytes:.1f} {unit}" if unit != 'B' else f"{num_bytes} B"
        num_bytes //= 1024
    return f"{num_bytes:.1f} GB"


def build_file_list_html(root: str) -> str:
    """Build an HTML list of files in a directory."""
    if not os.path.isdir(root):
        return '<li>Folder missing</li>'

    items: list[str] = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if os.path.isfile(path):
            size = human_size(os.path.getsize(path))
            rel_path = path.replace('\\', '/')
            items.append(
                f'<li><a href="{rel_path}">{name}</a> <span class="size">{size}</span></li>'
            )
    if not items:
        return '<li>No files</li>'
    return '\n'.join(items)


index_html = """
<!DOCTYPE html>
<html>
<head>
    <title>KPI Reports Dashboard</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        }
        h1 {
            color: #667eea;
            text-align: center;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
        }
        .file-list {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        .file-item {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            transition: all 0.3s;
        }
        .file-item:hover {
            background: #e9ecef;
            transform: translateX(5px);
        }
        .file-item a {
            text-decoration: none;
            color: #667eea;
            font-weight: bold;
            display: block;
            margin-bottom: 5px;
        }
        .file-item .size {
            font-size: 12px;
            color: #999;
        }
        .file-item .type {
            font-size: 11px;
            background: #667eea;
            color: white;
            padding: 3px 8px;
            border-radius: 3px;
            display: inline-block;
            margin-top: 5px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
            margin: 30px 0;
        }
        .stat-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }
        .stat-box .value {
            font-size: 28px;
            font-weight: bold;
            margin: 10px 0;
        }
        .stat-box .label {
            font-size: 12px;
            opacity: 0.9;
        }
        .section {
            margin: 30px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
        }
        .section h2 {
            color: #667eea;
            margin-top: 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>[REPORTS] KPI Dashboard</h1>
        <p class="subtitle">2025-2026 Quarterly Reports & Live Downloads</p>
        
        <div class="stats">
            <div class="stat-box">
                <div class="label">Completion Rate (2025-2026)</div>
                <div class="value">86.4%</div>
            </div>
            <div class="stat-box">
                <div class="label">Total Revenue 2025</div>
                <div class="value">$2.70M</div>
            </div>
            <div class="stat-box">
                <div class="label">Total Revenue 2026</div>
                <div class="value">$3.11M</div>
            </div>
            <div class="stat-box">
                <div class="label">Orders per Year</div>
                <div class="value">22</div>
            </div>
        </div>
        
        <div class="section">
            <h2>Primary Charts & Reports</h2>
            <div class="file-list">
                <div class="file-item">
                    <a href="reports/powerbi_export/dashboard_chart.png" target="_blank">
                        [IMG] Dashboard Chart (PNG)
                    </a>
                    <div class="type">PNG Image</div>
                    <div class="size">468.0 KB</div>
                    <div><a href="viewer.html?file=reports/powerbi_export/dashboard_chart.png" target="_blank" style="color: #667eea; font-weight: bold;">View with zoom &gt;</a></div>
                </div>
                <div class="file-item">
                    <a href="reports/powerbi_export/KPI_Dashboard_Report.pdf" target="_blank">
                        [PDF] Dashboard Report
                    </a>
                    <div class="type">PDF Document</div>
                    <div class="size">459.0 KB</div>
                    <div><a href="viewer.html?file=reports/powerbi_export/KPI_Dashboard_Report.pdf" target="_blank" style="color: #667eea; font-weight: bold;">View with zoom &gt;</a></div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>Data Files (for Import)</h2>
            <div class="file-list">
                <div class="file-item">
                    <a href="reports/powerbi_export/fact_table.csv" target="_blank">
                        [CSV] Fact Table
                    </a>
                    <div class="type">CSV Data</div>
                    <div class="size">451 B</div>
                </div>
                
                <div class="file-item">
                    <a href="reports/powerbi_export/summary_metrics.csv" target="_blank">
                        [CSV] Summary Metrics
                    </a>
                    <div class="type">CSV Data</div>
                    <div class="size">185 B</div>
                </div>
                
                <div class="file-item">
                    <a href="reports/powerbi_export/kpi_report.json" target="_blank">
                        {} JSON Export
                    </a>
                    <div class="type">JSON API</div>
                    <div class="size">721 B</div>
                </div>
            </div>
        </div>

        <div class="section">
            <h2>Manufacturing KPI Table (Dummy Data)</h2>
            <div style="overflow-x: auto;">
            <table style="width: 100%; border-collapse: collapse; font-size: 12px; text-align: center;">
                <tr style="background: #f0f0f0;">
                    <th style="border: 1px solid #ccc; padding: 6px;">Function</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Processes</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Activity</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Target</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">UOM</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Parameter</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Apr-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">May-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Jun-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Jul-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Aug-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Sep-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Oct-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Nov-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Dec-25</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Jan-26</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Feb-26</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Mar-26</th>
                    <th style="border: 1px solid #ccc; padding: 6px;">Over All</th>
                </tr>
                <tr>
                    <td style="border: 1px solid #ccc; padding: 6px;" rowspan="3">Manufacturing</td>
                    <td style="border: 1px solid #ccc; padding: 6px;" rowspan="3">Production and Planning</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">Plan vs Actual</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">>= 95</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">%</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">Plan vs Actual</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">91.3</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">95</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">96</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">93</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">95.3</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">96.1</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">96.3</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">95.5</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">95</td>
                </tr>
                <tr>
                    <td style="border: 1px solid #ccc; padding: 6px;">Work order Ageing</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">(Aging <= 3 days)</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">Days</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">Avg Days of orders closed</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">3</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">2</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">2</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">2</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">3</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">2</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">2</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">2</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">2</td>
                </tr>
                <tr>
                    <td style="border: 1px solid #ccc; padding: 6px;">On Time Delivery</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">>= 95</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">%</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">On-time deliveries / Total</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">92.8</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">98.7</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">98.4</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">89.2</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">95</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">96</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">98.3</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">99.08</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">-</td>
                    <td style="border: 1px solid #ccc; padding: 6px;">97</td>
                </tr>
            </table>
            </div>
        </div>

        <div class="section">
            <h2>Quarterly Reports (2025 - 2026)</h2>
            <div class="file-list">
                <div class="file-item">
                    <a href="preview.html?file=reports/quarterly_report_2025.json" target="_blank">[JSON] Quarterly Report 2025</a>
                    <div class="type">JSON</div>
                    <div class="size">5.0 KB</div>
                </div>
                <div class="file-item">
                    <a href="preview.html?file=reports/quarterly_summary_2025.csv" target="_blank">[CSV] Quarterly Summary 2025</a>
                    <div class="type">CSV</div>
                    <div class="size">422 B</div>
                </div>
                <div class="file-item">
                    <a href="preview.html?file=reports/2025_year_to_date.json" target="_blank">[JSON] Year-to-Date 2025</a>
                    <div class="type">JSON</div>
                    <div class="size">5.0 KB</div>
                </div>
                <div class="file-item">
                    <a href="preview.html?file=reports/quarterly_report_2026.json" target="_blank">[JSON] Quarterly Report 2026</a>
                    <div class="type">JSON</div>
                    <div class="size">5.0 KB</div>
                </div>
                <div class="file-item">
                    <a href="preview.html?file=reports/quarterly_summary_2026.csv" target="_blank">[CSV] Quarterly Summary 2026</a>
                    <div class="type">CSV</div>
                    <div class="size">422 B</div>
                </div>
                <div class="file-item">
                    <a href="preview.html?file=reports/2026_year_to_date.json" target="_blank">[JSON] Year-to-Date 2026</a>
                    <div class="type">JSON</div>
                    <div class="size">5.0 KB</div>
                </div>
            </div>
        </div>

        {FILE_BROWSER}
        
        <div style="text-align: center; margin-top: 30px; color: #999; font-size: 12px;">
            <p>Generated: 2026-01-06 | Server: KPI Reporting System v1.0</p>
            <p>Open reports/powerbi_export/ folder for direct file access</p>
        </div>
    </div>
</body>
</html>
"""


preview_html = """
<!DOCTYPE html>
<html>
<head>
    <title>Data Preview</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 12px; }
        .navbar { background: #fff; border-bottom: 3px solid #667eea; padding: 12px 20px; margin-bottom: 12px; border-radius: 8px 8px 0 0; box-shadow: 0 2px 10px rgba(0,0,0,0.1); display: flex; justify-content: space-between; align-items: center; }
        .navbar h2 { color: #667eea; margin: 0; font-size: 18px; }
        .nav-buttons { display: flex; gap: 10px; }
        .nav-buttons a { padding: 8px 14px; border-radius: 6px; text-decoration: none; font-weight: 500; transition: all 0.2s; border: none; cursor: pointer; }
        .nav-buttons a.home { background: #667eea; color: #fff; }
        .nav-buttons a.home:hover { background: #5568d3; }
        .nav-buttons a.back { background: #f0f0f0; color: #333; }
        .nav-buttons a.back:hover { background: #e0e0e0; }
        .container { max-width: 1400px; margin: 0 auto; background: #fff; border-radius: 0 0 8px 8px; box-shadow: 0 10px 40px rgba(0,0,0,0.2); overflow: hidden; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #fff; padding: 20px; }
        .header h1 { font-size: 24px; margin-bottom: 4px; }
        .header .path { font-size: 13px; opacity: 0.9; }
        .toolbar { background: #f8f9fa; padding: 12px 20px; border-bottom: 1px solid #e1e4e8; display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
        .btn { padding: 8px 14px; border-radius: 6px; text-decoration: none; font-weight: 500; border: 1px solid #ddd; background: #fff; color: #333; cursor: pointer; transition: all 0.2s; }
        .btn:hover { background: #f0f0f0; border-color: #bbb; }
        .btn.primary { background: #667eea; color: #fff; border-color: #667eea; }
        .btn.primary:hover { background: #5568d3; }
        .content { padding: 20px; max-height: calc(100vh - 280px); overflow-y: auto; }
        pre { background: #f5f5f5; padding: 14px; border-radius: 6px; border: 1px solid #e1e4e8; font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace; font-size: 12px; line-height: 1.5; color: #333; white-space: pre-wrap; word-break: break-word; overflow-x: auto; }
        pre::-webkit-scrollbar { height: 8px; }
        pre::-webkit-scrollbar-track { background: #f1f1f1; border-radius: 10px; }
        pre::-webkit-scrollbar-thumb { background: #888; border-radius: 10px; }
        pre::-webkit-scrollbar-thumb:hover { background: #555; }
        table { width: 100%; border-collapse: collapse; }
        th { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #fff; padding: 12px; text-align: left; font-weight: 600; position: sticky; top: 0; }
        td { padding: 10px 12px; border-bottom: 1px solid #e1e4e8; }
        tr:hover { background: #f8f9fa; }
        tr:nth-child(even) { background: #fafbfc; }
        .error { background: #ffebee; color: #c62828; padding: 14px; border-radius: 6px; border: 1px solid #ef5350; }
        .loading { text-align: center; padding: 40px; color: #666; }
        .loading::after { content: ' ...'; animation: dots 1.5s steps(4, end) infinite; }
        @keyframes dots { 0%, 20% { content: ' '; } 40% { content: ' .'; } 60% { content: ' ..'; } 80%, 100% { content: ' ...'; } }
        .file-info { display: flex; gap: 20px; margin-bottom: 16px; padding: 12px; background: #f8f9fa; border-radius: 6px; }
        .file-info-item { display: flex; flex-direction: column; }
        .file-info-item label { font-size: 11px; color: #666; text-transform: uppercase; font-weight: 600; }
        .file-info-item value { font-size: 14px; color: #333; font-weight: 500; }
    </style>
</head>
<body>
    <div class="navbar">
        <h2>KPI Data Viewer</h2>
        <div class="nav-buttons">
            <a href="http://localhost:8000" class="home">Home Dashboard</a>
            <a href="javascript:window.close()" class="back">Close</a>
        </div>
    </div>
    <div class="container">
        <div class="header">
            <h1>Data Preview</h1>
            <div class="path" id="filePath">Loading file...</div>
        </div>
        <div class="toolbar">
            <button class="btn primary" id="downloadBtn">Download File</button>
            <button class="btn" onclick="location.href='http://localhost:8000'">Back to Dashboard</button>
        </div>
        <div class="content" id="content"><div class="loading">Loading</div></div>
    </div>
    <script>
        (function() {
            const params = new URLSearchParams(window.location.search);
            const file = params.get('file') || '';
            const contentEl = document.getElementById('content');
            const pathEl = document.getElementById('filePath');
            const downloadBtn = document.getElementById('downloadBtn');

            if (!file) {
                contentEl.innerHTML = '<div class="error">No file specified. Use ?file=path/to/file</div>';
                return;
            }

            pathEl.textContent = file;
            downloadBtn.href = file;
            downloadBtn.onclick = function() { window.open(file); };
            
            const ext = file.split('.').pop().toLowerCase();
            const filename = file.split('/').pop();

            fetch(file)
                .then(r => {
                    if (!r.ok) throw new Error(`HTTP ${r.status}`);
                    return ext === 'csv' ? r.text() : r.json();
                })
                .then(data => {
                    let html = '<div class="file-info"><div class="file-info-item"><label>Filename</label><value>' + filename + '</value></div><div class="file-info-item"><label>Type</label><value>' + ext.toUpperCase() + '</value></div></div>';
                    
                    if (ext === 'json') {
                        const prettyJson = JSON.stringify(data, null, 2)
                            .replace(/&/g, '&amp;')
                            .replace(/</g, '&lt;')
                            .replace(/>/g, '&gt;');
                        html += '<pre>' + prettyJson + '</pre>';
                    } else if (ext === 'csv') {
                        const lines = data.trim().split('\n');
                        if (lines.length === 0) return;
                        const headers = lines[0].split(',').map(h => h.trim());
                        html += '<table><thead><tr>' + headers.map(h => '<th>' + (h || 'Column') + '</th>').join('') + '</tr></thead><tbody>';
                        for (let i = 1; i < lines.length; i++) {
                            const cells = lines[i].split(',').map(c => c.trim());
                            html += '<tr>' + cells.map(c => '<td>' + (c || '') + '</td>').join('') + '</tr>';
                        }
                        html += '</tbody></table>';
                    }
                    contentEl.innerHTML = html;
                })
                .catch(err => {
                    contentEl.innerHTML = '<div class="error">Error loading file: ' + err.message + '</div>';
                });
        })();
    </script>
</body>
</html>
"""

viewer_html = """
<!DOCTYPE html>
<html>
<head>
    <title>Report Viewer</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 16px; background: #f5f6fa; color: #222; }
        .shell { max-width: 1100px; margin: 0 auto; background: #fff; border: 1px solid #e1e4e8; border-radius: 10px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); padding: 18px; }
        h1 { margin: 0 0 6px 0; color: #3949ab; font-size: 20px; }
        .meta { color: #666; margin-bottom: 14px; }
        .controls { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
        .controls label { font-weight: 600; color: #333; }
        .controls input[type="range"] { flex: 1; accent-color: #3949ab; }
        .controls .val { min-width: 48px; text-align: right; font-weight: 600; color: #333; }
        .viewer-frame { width: 100%; border: 1px solid #e1e4e8; border-radius: 8px; overflow: auto; background: #fafbff; }
        .viewer-frame iframe { width: 100%; height: 80vh; border: none; }
        .img-wrap { transform-origin: top left; display: inline-block; }
        .img-wrap img { display: block; max-width: none; }
        .actions { margin-top: 10px; display: flex; gap: 10px; }
        a { color: #3949ab; }
    </style>
</head>
<body>
    <div class="shell">
        <h1>Report Viewer</h1>
        <div class="meta" id="fileMeta">Loading...</div>
        <div class="controls">
            <label for="zoom">Zoom</label>
            <input id="zoom" type="range" min="50" max="200" step="5" value="100" />
            <span class="val" id="zoomVal">100%</span>
        </div>
        <div class="viewer-frame" id="frame"></div>
        <div class="actions">
            <a id="downloadLink" href="#" download>Download</a>
            <a id="openRaw" href="#" target="_blank">Open original</a>
        </div>
    </div>
    <script>
        (function() {
            const params = new URLSearchParams(window.location.search);
            const file = params.get('file') || 'reports/powerbi_export/dashboard_chart.png';
            const frame = document.getElementById('frame');
            const zoom = document.getElementById('zoom');
            const zoomVal = document.getElementById('zoomVal');
            const downloadLink = document.getElementById('downloadLink');
            const openRaw = document.getElementById('openRaw');
            const meta = document.getElementById('fileMeta');

            const ext = file.split('.').pop().toLowerCase();
            const isPdf = ext === 'pdf';
            const apply = (val) => {
                const pct = Math.min(200, Math.max(50, Number(val) || 100));
                zoomVal.textContent = pct + '%';
                zoom.value = pct.toString();
                const scale = pct / 100;
                if (isPdf) {
                    const iframe = document.querySelector('#frame iframe');
                    if (iframe) {
                        iframe.style.transform = `scale(${scale})`;
                        iframe.style.transformOrigin = 'top left';
                        iframe.style.width = `${100/scale}%`;
                        iframe.style.height = `${80/scale}vh`;
                    }
                } else {
                    const imgWrap = document.querySelector('.img-wrap');
                    if (imgWrap) {
                        imgWrap.style.transform = `scale(${scale})`;
                    }
                }
            };

            if (isPdf) {
                frame.innerHTML = `<iframe src="${file}"></iframe>`;
            } else {
                frame.innerHTML = `<div class="img-wrap"><img src="${file}" alt="Preview" /></div>`;
            }
            meta.textContent = file;
            downloadLink.href = file;
            openRaw.href = file;

            const saved = localStorage.getItem('viewerZoom');
            if (saved) apply(saved);
            zoom.addEventListener('input', (e) => { const v = e.target.value; localStorage.setItem('viewerZoom', v); apply(v); });
            apply(zoom.value);
        })();
    </script>
</body>
</html>
"""


def get_preferred_port() -> int:
    """Return preferred port from env or default."""
    env_port = os.environ.get('PORT')
    if env_port:
        try:
            return int(env_port)
        except ValueError:
            print(f"[WARN] Ignoring invalid PORT env value: {env_port}")
    return DEFAULT_PORT


def get_free_port() -> int:
    """Ask OS for a free port when the preferred one is busy."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(('', 0))
        return sock.getsockname()[1]


def start_server() -> tuple[socketserver.TCPServer, int]:
    """Create HTTP server, falling back if the preferred port is in use."""
    preferred_port = get_preferred_port()
    socketserver.TCPServer.allow_reuse_address = True
    Handler = MyHTTPRequestHandler
    try:
        httpd = socketserver.TCPServer(('', preferred_port), Handler)
        bound_port = preferred_port
    except OSError as exc:
        fallback_port = get_free_port()
        print(f"[WARN] Port {preferred_port} unavailable ({exc}). Using {fallback_port} instead.")
        httpd = socketserver.TCPServer(('', fallback_port), Handler)
        bound_port = fallback_port
    return httpd, bound_port


def maybe_open_browser(url: str) -> None:
    """Open browser to the given URL if AUTO_OPEN_BROWSER is truthy (default)."""
    if os.environ.get('AUTO_OPEN_BROWSER', '1').lower() not in {'1', 'true', 'yes', 'on'}:
        return
    try:
        webbrowser.open(url)
    except Exception as exc:  # pragma: no cover
        print(f"[WARN] Could not auto-open browser: {exc}")


def main() -> int:
    print('\n' + '='*70)
    print('KPI REPORT WEB SERVER')
    print('='*70)
    print()

    try:
        hostname = socket.gethostname()
        ip_address = socket.gethostbyname(hostname)
    except Exception as exc:  # pragma: no cover
        print(f"[WARN] Could not resolve IP: {exc}")
        hostname = 'localhost'
        ip_address = '127.0.0.1'

    powerbi_links = build_file_list_html('reports/powerbi_export')
    reports_links = build_file_list_html('reports')
    file_browser_html = f'''
        <div class="section">
            <h2>File Browser</h2>
            <p>Select a file to open or download.</p>
            <div class="file-list">
                <div class="file-item">
                    <div class="type">reports/powerbi_export</div>
                    <ul style="margin:8px 0 0 0; padding-left:16px; list-style:disc;">
                        {powerbi_links}
                    </ul>
                </div>
                <div class="file-item">
                    <div class="type">reports</div>
                    <ul style="margin:8px 0 0 0; padding-left:16px; list-style:disc;">
                        {reports_links}
                    </ul>
                </div>
            </div>
        </div>
    '''

    index_filled = index_html.replace('{IP_ADDRESS}', ip_address)
    index_filled = index_filled.replace('{FILE_BROWSER}', file_browser_html)

    with open('index.html', 'w') as f:
        f.write(index_filled)

    with open('preview.html', 'w') as f:
        f.write(preview_html)

    with open('viewer.html', 'w') as f:
        f.write(viewer_html)

    print('[OK] Created web interface (index.html)')
    print('[OK] Created preview (preview.html)')
    print('[OK] Created viewer (viewer.html)')
    print()

    print('SERVER INFORMATION')
    print('='*70)
    print()
    print(f'Hostname: {hostname}')
    print(f'IP Address: {ip_address}')
    httpd = None
    try:
        httpd, bound_port = start_server()
    except Exception as exc:  # pragma: no cover
        print(f'[ERROR] Failed to start server: {exc}')
        return 1

    print(f'Port: {bound_port}')
    print()
    print('ACCESS URLs:')
    print(f'  Local:    http://localhost:{bound_port}')
    print(f'  Network:  http://{ip_address}:{bound_port}')
    print()
    print('Files Available:')
    print('  - dashboard_chart.png (Chart Image)')
    print('  - fact_table.csv (Data)')
    print('  - summary_metrics.csv (Metrics)')
    print('  - kpi_report.json (API Export)')
    print()

    print('='*70)
    print('TO SHARE WITH TEAM:')
    print('='*70)
    print()
    print('1. Windows File Sharing:')
    print(f'   Path: \\{hostname}\\reports')
    print()
    print('2. Web Browser:')
    print(f'   URL: http://{ip_address}:{bound_port}')
    print()
    print('3. Email:')
    print(f'   Send: http://{ip_address}:{bound_port} to team')
    print()
    print('4. Slack/Teams:')
    print(f'   Post: Reports available at http://{ip_address}:{bound_port}')
    print()

    print('='*70)
    print('STARTING WEB SERVER...')
    print('='*70)
    print()

    print(f'[OK] Server running on port {bound_port}')
    print(f'[OK] Open browser to: http://localhost:{bound_port}')
    print(f'[OK] Or from network: http://{ip_address}:{bound_port}')
    print()
    print('Press Ctrl+C to stop the server')
    print()

    maybe_open_browser(f'http://localhost:{bound_port}')

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('\n[OK] Server stopped')
        httpd.server_close()
        print('Goodbye!')
        return 0
    except Exception as exc:  # pragma: no cover
        print(f'[ERROR] Server crashed: {exc}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
