import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from calculator import eval_expr

TEMPLATE_PATH = Path(__file__).with_name("templates") / "index.html"


def render_page(expr="", result="", error=""):
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    return (
        template.replace("{{expr}}", html.escape(expr))
        .replace("{{result}}", html.escape(result))
        .replace("{{error}}", html.escape(error))
    )


class CalculatorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            expr = ""
            result = ""
            error = ""
            if "?" in self.path:
                query = self.path.split("?", 1)[1]
                params = parse_qs(query)
                expr = params.get("expr", [""])[0]
                if expr:
                    try:
                        result = str(eval_expr(expr))
                    except Exception as exc:
                        error = str(exc)
            body = render_page(expr=expr, result=result, error=error).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404, "Not Found")

    def do_POST(self):
        if self.path != "/":
            self.send_error(404, "Not Found")
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        params = parse_qs(raw)
        expr = params.get("expr", [""])[0]
        result = ""
        error = ""
        if expr:
            try:
                result = str(eval_expr(expr))
            except Exception as exc:
                error = str(exc)
        body = render_page(expr=expr, result=result, error=error).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def main():
    server = HTTPServer(("127.0.0.1", 8000), CalculatorHandler)
    print("Calculator running at http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
