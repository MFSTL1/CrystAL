from backend.base import CryStAlOptimization  # Import your optimization class
import time
import webbrowser
import os
import numpy as np

def generate_html_report(results):
    table_rows = ""
    for result in results:
        table_rows += f"<tr><td>{result[0]}</td><td>{result[1]}</td><td>{result[2]}</td></tr>"

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Algorithm Results</title>
        <style>
            table {{
                width: 100%;
                border-collapse: collapse;
            }}
            table, th, td {{
                border: 1px solid black;
            }}
            th, td {{
                padding: 15px;
                text-align: left;
            }}
        </style>
    </head>
    <body>
        <h1>Algorithm Results</h1>
        <table>
            <tr>
                <th>Algorithm</th>
                <th>Best Result</th>
                <th>Parameters</th>
            </tr>
            {table_rows}
        </table>
    </body>
    </html>
    """
    return html_content

def save_html_report(html_content, file_path):
    with open(file_path, 'w') as file:
        file.write(html_content)

def open_html_report(file_path,finished_event):
    if finished_event.is_set():
        webbrowser.open_new_tab(f'file://{os.path.realpath(file_path)}')


def generate_html_report2(results2):
    table_rows = ""

    function_map = {
        0: "rosenbrock",
        1: "himmelblau",
        2: "bukin",
        3: "beale",
        4: "sphere",
        5: "rastrigin"
    }

    # Assuming results2 is a list containing a single list of tuples
    if results2 and isinstance(results2[0], list):
        results = results2[0]
    else:
        results = results2

    for result in results:
        function_name = function_map.get(result[0], "Unknown")
        best_result = result[1]
        parameters = ', '.join(map(str, result[2]))  # Convert list to comma-separated string

        table_rows += f"<tr><td>{function_name}</td><td>{best_result}</td><td>{parameters}</td></tr>"

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Optimization Results</title>
        <style>
            table {{
                width: 100%;
                border-collapse: collapse;
            }}
            table, th, td {{
                border: 1px solid black;
            }}
            th, td {{
                padding: 15px;
                text-align: left;
            }}
        </style>
    </head>
    <body>
        <h1>Optimization Results</h1>
        <table>
            <tr>
                <th>Algorithm Name</th>
                <th>Best Result</th>
                <th>Parameters</th>
            </tr>
            {table_rows}
        </table>
    </body>
    </html>
    """
    return html_content





