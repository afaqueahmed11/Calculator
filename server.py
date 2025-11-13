#!/usr/bin/env python3
"""
Run: python3 server.py
Opens a simple HTTP server on port 8000, serves files from the same folder,
and exposes a POST endpoint /api/calc that accepts JSON:
{
  "shape": "square" | "rectangle" | "circle" | "triangle" | "parallelogram",
  "params": { ... }
}
Returns JSON with results or error.
"""
import json
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
import math

PORT = 8000

def compute_area_perimeter(shape, params):
    # Ensure numeric conversion and validate required params
    def getf(k):
        if k not in params:
            raise ValueError(f"Missing parameter: {k}")
        try:
            return float(params[k])
        except:
            raise ValueError(f"Invalid numeric parameter: {k}")
    shape = shape.lower()
    if shape == "square":
        a = getf("side")
        area = a * a
        perimeter = 4 * a
        return {"area": area, "perimeter": perimeter}
    elif shape == "rectangle":
        l = getf("length")
        w = getf("width")
        area = l * w
        perimeter = 2 * (l + w)
        return {"area": area, "perimeter": perimeter}
    elif shape == "circle":
        r = getf("radius")
        area = math.pi * r * r
        circumference = 2 * math.pi * r
        return {"area": area, "circumference": circumference}
    elif shape == "parallelogram":
        base = getf("base")
        height = getf("height")
        side = getf("side")  # length of side (for perimeter)
        area = base * height
        perimeter = 2 * (base + side)
        return {"area": area, "perimeter": perimeter}
    elif shape == "triangle":
        # support two modes:
        # mode: "base_height" requires base and height and optionally three sides for perimeter
        # mode: "sides" requires a, b, c for Heron's formula and perimeter
        mode = params.get("mode", "sides").lower()
        if mode == "base_height":
            base = getf("base")
            height = getf("height")
            # perimeter: if sides given, use them, else return null for perimeter
            if all(k in params for k in ("a","b","c")):
                a = getf("a"); b = getf("b"); c = getf("c")
                perimeter = a + b + c
            else:
                perimeter = None
            area = 0.5 * base * height
            return {"area": area, "perimeter": perimeter}
        elif mode == "sides":
            a = getf("a"); b = getf("b"); c = getf("c")
            # check triangle inequality
            if not (a + b > c and a + c > b and b + c > a):
                raise ValueError("Provided sides do not form a valid triangle.")
            s = 0.5 * (a + b + c)
            area = math.sqrt(max(0.0, s * (s - a) * (s - b) * (s - c)))
            perimeter = a + b + c
            return {"area": area, "perimeter": perimeter}
        else:
            raise ValueError("Invalid triangle mode. Use 'sides' or 'base_height'.")
    else:
        raise ValueError("Unsupported shape: " + shape)

class CalcHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/calc":
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error":"Not found"}).encode())
            return
        # read request body
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode()
        try:
            data = json.loads(body)
            shape = data.get("shape", "")
            params = data.get("params", {})
            result = compute_area_perimeter(shape, params)
            # respond
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            # Round values to reasonable decimals for readability
            def round_vals(obj):
                out = {}
                for k,v in obj.items():
                    if isinstance(v, (int, float)):
                        out[k] = round(v, 6)
                    else:
                        out[k] = v
                return out
            self.wfile.write(json.dumps({"ok": True, "shape": shape, "result": round_vals(result)}).encode())
        except Exception as e:
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": False, "error": str(e)}).encode())

if __name__ == "__main__":
    print(f"Serving HTTP on 0.0.0.0 port {PORT} (http://localhost:{PORT}/) ...")
    server = HTTPServer(("", PORT), CalcHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()
