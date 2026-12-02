from flask import jsonify, make_response
import csv
from io import StringIO
from app.models import Transaction

def create_response(data, accept_type='application/json', status_code=200):
    if accept_type == 'text/csv':
        output = StringIO()
        if isinstance(data, list) and data:
            csv_writer = csv.DictWriter(output, fieldnames=data[0].keys())
            csv_writer.writeheader()
            csv_writer.writerows(data)
        elif isinstance(data, dict):
            csv_writer = csv.writer(output)
            csv_writer.writerow(data.keys())
            csv_writer.writerow(data.values())
        csv_response = make_response(output.getvalue())
        csv_response.headers["Content-Type"] = "text/csv"
        return csv_response
    return make_response(jsonify(data), status_code)

# Validators for various parameters

def validate_accept_type(accept_type):
    if len([accept for accept in ['text/csv', 'application/json'] if accept in accept_type]) < 1:
        return make_response({"error": "The only supported formats are 'application/json' and 'text/csv'"}, 400)
    return None

def validate_month(month, accept_type='application/json'):
    if month is not None:
        if month < 1 or month > 12:
            return create_response({"error": "Month must be between 1 and 12"}, accept_type, 400)
    return None

def validate_year(year, accept_type='application/json'):
    if year is not None:
        if year < 2017 or year > 2019:
            return create_response({"error": "The only years that are available in the database are 2017, 2018, and 2019"}, accept_type, 400)
    return None

def validate_id(id, accept_type='application/json'):
    if id is not None:
        if id < 0:
            return create_response({"error": "ID must be a positive integer"}, accept_type, 400)
    return None

def validate_city(city, accept_type='application/json'):
    if city is not None:
        if not isinstance(city,str) or city.strip() == "" or city.strip().upper() == "ONLINE":
            return create_response(
                {"error": "City must be a non-empty string and cannot be 'ONLINE'"},
                accept_type,400)
    return None

def validate_limit(limit, accept_type='application/json'):
    if limit is not None:
        total_entries = Transaction.query.count()
        if limit < 1:
            return create_response({"error": "Limit must be greater than 1"}, accept_type, 400)
        if limit > total_entries:
            return create_response(
                {"error": f"Limit must not exceed the total number of entries in the database, which is currently: {total_entries}"},
                accept_type,400)
    return None

def validate_years_back(years_back, year, accept_type='application/json'):
    if years_back is not None:
        try:
            yb = int(years_back)
        except (TypeError, ValueError):
            return create_response({"error": "years_back must be an integer >= 0"}, accept_type, 400)
        if yb < 0:
            return create_response({"error": "years_back must be a non-negative integer"}, accept_type, 400)

        if year == 2019:
            max_back = 2
        elif year == 2018:
            max_back = 1
        else:
            max_back = 0

        if yb > max_back:
            return create_response(
                {
                    "error": (
                        f"The only 3 years that are available in the database are 2017, 2018 and 2019. "
                        f"Since you entered the year {year}, you can look back at most {max_back} years."
                    )},accept_type,400)
    return None

def validate_order(order, accept_type='application/json'):
    if order is not None:
        if order not in ['top', 'bottom']:
            return create_response({"error": "Order must be either 'top' or 'bottom'"}, accept_type, 400)
    return None
