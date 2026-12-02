from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

from app import errors
from app.errors import handle_error, error_400, error_404, error_409
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
import time

def create_app():
    app = Flask(__name__)
    CORS(app)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')

    # Try to connect to the database
    engine = create_engine(app.config['SQLALCHEMY_DATABASE_URI'])
    connected = False
    retries = 10
    sleep_time = 10
    app.logger.info('Connecting to database')
    while not connected and retries > 0:
        try:
            engine.connect()
            connected = True
            app.logger.info('Connected to database')
        except OperationalError:
            retries -= 1
            app.logger.info(f'Could not connect to database. Retrying {retries} more times each {sleep_time} seconds')
            time.sleep(sleep_time)
    if not connected:
        raise OperationalError('Could not connect to database')


    from app import transactions
    app.register_blueprint(transactions.api, url_prefix='/api/v1')

    app.register_error_handler(Exception, handle_error)
    app.register_error_handler(400, error_400)
    app.register_error_handler(404, error_404)
    app.register_error_handler(409, error_409)

    return app


app = create_app()

from app.extensions import db

db.init_app(app)

with app.app_context():
    db.create_all()