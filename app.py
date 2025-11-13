from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json()
    expr = data.get('expression', '').strip()

    if not expr:
        return jsonify({'result': '0'})

    # Allow only safe characters
    if not re.fullmatch(r'[0-9+\-*/.%\s()]+', expr):
        return jsonify({'error': 'Invalid input'}), 400

    try:
        # Replace % with /100
        expr = expr.replace('%', '/100')
        result = eval(expr, {"__builtins__": {}}, {})
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return jsonify({'result': str(result)})
    except ZeroDivisionError:
        return jsonify({'error': 'Cannot divide by zero'}), 400
    except:
        return jsonify({'error': 'Invalid expression'}), 400

if __name__ == '__main__':
    app.run(debug=True)