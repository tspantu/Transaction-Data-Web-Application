from flask import Flask
import os

app = Flask(__name__)

from app import routes

app.config['FRONTEND_PORT'] = os.environ.get('FRONTEND_PORT')
app.config['BACKEND_PORT'] = os.environ.get('BACKEND_PORT')