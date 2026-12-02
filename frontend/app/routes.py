from flask import request, render_template
from app import app
import requests

@app.before_request
def proxy_requests_backend():
    if request.path.startswith('/api/v1'):
        method_override = request.headers.get('X-HTTP-Method-Override') or request.args.get('_method')
        method = request.method
        if method_override:
            override = method_override.strip().upper()
            if override in {'GET', 'POST', 'PUT', 'DELETE', 'PATCH'}:
                method = override

        backend_url = 'http://backend:' + app.config['BACKEND_PORT'] + request.path
        if request.query_string:
            backend_url += '?' + request.query_string.decode('utf-8')
        app.logger.info(f'Proxying request to {backend_url} (method={method})')

        excluded_request_headers = {
            'host', 'content-length', 'transfer-encoding', 'connection',
            'content-encoding', 'keep-alive', 'proxy-authenticate',
            'proxy-authorization', 'te', 'trailers', 'upgrade'
        }
        response = requests.request(
            method=method,
            url=backend_url,
            headers={
                key: value
                for (key, value) in request.headers
                if key.lower() not in excluded_request_headers
            },
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=False,
            timeout=30
        )

        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(name, value) for (name, value) in response.raw.headers.items() if
                   name.lower() not in excluded_headers]
        return app.response_class(
            response=response.content,
            status=response.status_code,
            headers=headers
        )

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/transactions')
def transactions():
    return render_template('transactions.html')

@app.route('/transactions/clients')
def clients():
    return render_template('clients.html')


@app.route('/transactions/clients/view')
def transactions_by_client_view():
    return render_template('transactions_by_client.html')


@app.route('/client/<int:client_id>/transactions')
def client_transactions(client_id: int):
    return render_template('transactions_by_client.html', client_id=client_id)

@app.route('/transactions/cities/average')
def cities():
    # Render the interactive city average UI
    return render_template('city_average.html')


@app.route('/city-average')
def city_average():
    return render_template('city_average.html')

@app.route('/transactions/states/daily')
def states():
    return render_template('states.html')

@app.route('/transactions/ranking')
def ranking():
    return render_template('ranking.html')
