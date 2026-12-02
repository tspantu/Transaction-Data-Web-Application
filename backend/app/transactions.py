from flask import request, jsonify, make_response, Blueprint
from app.models import Transaction
from app.extensions import db


from app.utils import *

api = Blueprint('api', __name__)

"""
This endpoint allows users to perform CRUD operations on transactions, based on the transaction ID.

Parameters:
    transaction_id (int): The ID of the transaction to retrieve, create, update, or delete
    accept (string): The response format. Options: "application/json", "text/csv, with default being "application/json".
    transaction_data (JSON): The transaction data used to create a new transaction or update an existing one (for POST and PUT requests)
"""

@api.route('/transactions', methods=['GET', 'POST', 'DELETE', 'PUT'])
def transactions_by_id():
    try:
        accept_type = request.args.get("accept", "application/json", type=str)
        v = validate_accept_type(accept_type)
        if v:
            return v

        if request.method == 'GET':

            transaction_id = request.args.get('id', None, type=int)

            v = validate_id(transaction_id, accept_type)
            if v:
                return v

            transaction = Transaction.query.get(transaction_id)
            if not transaction:
                return create_response({"error": "Transaction not found"}, accept_type, 404)
            return create_response(transaction.json(), accept_type)

        if request.method == 'POST':

            transaction_data = request.get_json()
            transaction_id = transaction_data['id']

            v = validate_id(transaction_id, accept_type)
            if v:
                return v

            if Transaction.query.get(transaction_id):
                return create_response({"error": "Transaction with given ID already exists"}, accept_type, 409)

            new_transaction = Transaction(**transaction_data)
            db.session.add(new_transaction)
            db.session.commit()
            return create_response(new_transaction.json(), accept_type, 201)

        if request.method == 'DELETE':

            transaction_id = request.args.get('id', None, type=int)
            v = validate_id(transaction_id, accept_type)
            if v:
                return v

            transaction = Transaction.query.get(transaction_id)
            if not transaction:
                return create_response({"error": "Transaction not found"}, accept_type, 404)

            db.session.delete(transaction)
            db.session.commit()
            return create_response({"message": "Transaction deleted"}, accept_type)

        if request.method == 'PUT':
            transaction_id = request.args.get('id', None, type=int)
            transaction = Transaction.query.get(transaction_id)

            if not transaction:
                return create_response({"error": "Transaction not found"}, accept_type, 404)

            transaction_data = request.get_json()
            for key, value in transaction_data.items():
                setattr(transaction, key, value)

            db.session.commit()
            return create_response(transaction.json(), accept_type)
    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 400)

"""
This endpoint allows users to retrieve or delete all transactions for a specific client, filtered by month and year.
Parameters:
    client_id (int): The ID of the client whose transactions are to be retrieved or deleted
    month (int): The month for which transactions are to be retrieved or deleted (1-12)
    year (int): The year for which transactions are to be retrieved or deleted (2010-2013)
    accept (string): The response format. Options: "application/json", "text/csv", with default being "application/json".
"""

@api.route('/transactions/clients', methods=['GET', 'DELETE'])
def transactions_by_client():
    try:
        accept_type = request.args.get("accept", "application/json", type=str)
        client_id = request.args.get('client_id', None, type=int)
        month = request.args.get('month', None, type=int)
        year = request.args.get('year', None, type=int)

        v = validate_accept_type(accept_type)
        if v:
            return v
        v = validate_year(year, accept_type)
        if v:
            return v
        v = validate_month(month, accept_type)
        if v:
            return v

        # client_id is required for this endpoint
        if client_id is None:
            return create_response({"error": "client_id is required"}, accept_type, 400)

        if request.method == 'GET':

            query = Transaction.query.filter_by(client_id=client_id)
            if month is not None:
                query = query.filter(db.extract('month', Transaction.datetime) == month)
            if year is not None:
                query = query.filter(db.extract('year', Transaction.datetime) == year)

            transactions = query.all()

            if not transactions:
                return create_response({"error": "No transactions found for the specified client (and filters)"}, accept_type, 404)

            transactions_json = [transaction.json() for transaction in transactions]
            return create_response(transactions_json, accept_type)

        if request.method == 'DELETE':

            query = Transaction.query.filter_by(client_id=client_id)
            if month is not None:
                query = query.filter(db.extract('month', Transaction.datetime) == month)
            if year is not None:
                query = query.filter(db.extract('year', Transaction.datetime) == year)

            transactions = query.all()

            if not transactions:
                return create_response({"error": "No transactions found for the specified client (and filters)"}, accept_type, 404)

            for transaction in transactions:
                db.session.delete(transaction)
            db.session.commit()
            return create_response({"message": f"Deleted {len(transactions)} transactions for client {client_id}"}, accept_type)

    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 400)

"""
This endpoint allows users to retrieve the average transaction amount for a specific city, filtered by month and year.
Parameters:
    city (string): The city for which the average transaction amount is to be calculated
    month (int): The month for which the average transaction amount is to be calculated (1-12)
    year (int): The year for which the average transaction amount is to be calculated (2017-2019)
    accept (string): The response format. Options: "application/json", "text/csv", with default being "application/json".
"""

@api.route('/transactions/cities/average', methods=['GET'])
def average_amount_by_city():
    try:
        accept_type = request.args.get("accept", "application/json", type=str)
        city = request.args.get('city', None, type=str)
        month = request.args.get('month', 1, type=int)
        year = request.args.get('year', 2017, type=int)

        v = validate_accept_type(accept_type)
        if v:
            return v
        v = validate_year(year, accept_type)
        if v:
            return v
        v = validate_month(month, accept_type)
        if v:
            return v
        v = validate_city(city, accept_type)
        if v:
            return v

        # to remove online 
        if city.upper() == 'ONLINE':
            return create_response({"error": "ONLINE is not a valid city for this endpoint"}, accept_type, 400)

        transactions = Transaction.query.filter_by(
            merchant_city=city
        ).filter(
            db.extract('month', Transaction.datetime) == month,
            db.extract('year', Transaction.datetime) == year
        ).all()

        if not transactions:
            return create_response({"error": "No transactions found for the specified city, month, and year"}, accept_type, 404)

        total_amount = sum(float(transaction.amount) for transaction in transactions)
        average_amount = round(total_amount / len(transactions), 2)

        return create_response({
            "city": city,
            "month": month,
            "year": year,
            "average_amount": average_amount
        }, accept_type)

    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 400)

"""
This endpoint allows users to retrieve daily transaction totals for a specific state and calendar month across all years.
Calendar month means we combine the same month across multiple years (ex: month=11 returns all Nov 2017 + Nov 2018 + Nov 2019 days).
Parameters:
    state (string): The US state abbreviation (2 letters, e.g., TX, CA)
    month (int): The calendar month for which daily totals are to be calculated (1-12)
    batch_size (int): Number of days to return - must be 10, 20, 50, or 100 (for pagination)
    accept (string): The response format. Options: "application/json", "text/csv", with default being "application/json".
"""
@api.route('/transactions/states/daily', methods=['GET'])
def daily_by_state():
    try:
        accept_type = request.args.get("accept", "application/json", type=str)
        state = request.args.get('state', None, type=str)
        month = request.args.get('month', 1, type=int)
        batch_size = request.args.get('batch_size', 10, type=int)

        v = validate_accept_type(accept_type)
        if v:
            return v

        if not state or len(state) != 2:
            return create_response({"error": "Need a valid 2-letter state code (ex: TX, CA)"}, accept_type, 400)

        v = validate_month(month, accept_type)
        if v:
            return v

        # validate batch_size with allowed values
        if batch_size not in [10, 20, 50, 100]:
            return create_response({"error": "batch_size must be one of: 10, 20, 50, 100"}, accept_type, 400)

        # use SQL aggregation for better performance
        # GROUP BY date to get one row per day, SUM to get daily totals
        results = db.session.query(
            db.func.date(Transaction.datetime).label('date'),
            db.func.sum(Transaction.amount).label('total_amount')
        ).filter(
            Transaction.merchant_state == state,
            db.extract('month', Transaction.datetime) == month  # all years, same month
        ).group_by(
            db.func.date(Transaction.datetime)
        ).order_by(
            db.func.date(Transaction.datetime)
        ).limit(batch_size).all()

        if not results:
            return create_response({"error": f"Nothing found for state={state}, month={month}"}, accept_type, 404)

        response_data = [{
            "date": str(row.date),
            "state": state,
            "total_amount": round(float(row.total_amount), 2)
        } for row in results]

        return create_response(response_data, accept_type)

    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 400)

"""
This endpoint allows users to retrieve a ranking of a certain number of the top or bottom transactions based on their amounts, filtered by year and number of years back.
Parameters:
    limit (int): The number of transactions to include in the ranking
    year (int): The year to consider for the ranking (2017-2019)
    years_back (int): The number of years back from the specified year to include in the ranking
    order (string): The order of the ranking. Options: "top" for highest amounts, "bottom" for lowest amounts. Default is "top".
    accept (string): The response format. Options: "application/json", "text/csv", with default being "application/json".
"""
@api.route('/transactions/ranking', methods=['GET'])
def transactions_ranking():
    try:
        accept_type = request.args.get("accept", "application/json", type=str)
        limit = request.args.get('limit', 1, type=int)
        year = request.args.get('year', 2019, type=int)
        years_back = request.args.get('years_back', 0, type=int)
        order = request.args.get('order', 'top', type=str).lower()

        v = validate_accept_type(accept_type)
        if v:
            return v
        v = validate_year(year, accept_type)
        if v:
            return v
        v = validate_limit(limit, accept_type)
        if v:
            return v
        v = validate_years_back(years_back, year, accept_type)
        if v:
            return v
        v = validate_order(order, accept_type)
        if v:
            return v

        start_year = year - int(years_back)

        query = Transaction.query.filter(
            db.extract('year', Transaction.datetime) >= start_year,
            db.extract('year', Transaction.datetime) <= year
        )

        if order == 'top':
            query = query.order_by(Transaction.amount.desc())
        else:
            query = query.order_by(Transaction.amount.asc())

        transactions = query.limit(limit).all()

        if not transactions:
            return create_response(
                {"error": "No transactions found for the specified criteria"}, accept_type, 404)

        transactions_json = [transaction.json() for transaction in transactions]
        return create_response(transactions_json, accept_type)

    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 400)


@api.route('/stats', methods=['GET'])
def dashboard_stats():
    try:
        # total count
        total_count = db.session.query(db.func.count(Transaction.id)).scalar()

        # avg amount
        avg_amount = db.session.query(db.func.avg(Transaction.amount)).scalar()

        # top 5 cities
        top_cities = db.session.query(
            Transaction.merchant_city,
            db.func.count(Transaction.id).label('count')
        ).filter(Transaction.merchant_city != 'ONLINE')\
         .group_by(Transaction.merchant_city)\
         .order_by(db.desc('count'))\
         .limit(5).all()

        # top 5 states
        top_states = db.session.query(
            Transaction.merchant_state,
            db.func.count(Transaction.id).label('count')
        ).filter(Transaction.merchant_state.isnot(None))\
         .group_by(Transaction.merchant_state)\
         .order_by(db.desc('count'))\
         .limit(5).all()

        # recent transactions
        recent = Transaction.query.order_by(Transaction.datetime.desc()).limit(5).all()

        stats = {
            "total_transactions": total_count or 0,
            "average_amount": float(avg_amount) if avg_amount else 0.0,
            "top_cities": [{"city": city, "count": count} for city, count in top_cities],
            "top_states": [{"state": state, "count": count} for state, count in top_states],
            "recent_transactions": [t.json() for t in recent]
        }

        return make_response(jsonify(stats), 200)

    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 400)


@api.route('/clients', methods=['GET'])
def list_clients():
    try:
        accept_type = request.args.get("accept", "application/json", type=str)
        v = validate_accept_type(accept_type)
        if v:
            return v

        # return distinct client ids and their total transaction counts
        results = db.session.query(
            Transaction.client_id,
            db.func.count(Transaction.id).label('total')
        ).group_by(Transaction.client_id).all()

        clients = [{
            "client_id": int(row.client_id if hasattr(row, 'client_id') else row[0]),
            "total_transactions": int(row.total if hasattr(row, 'total') else row[1])
        } for row in results]

        if not clients:
            return create_response({"error": "No clients found"}, accept_type, 404)

        return create_response(clients, accept_type)

    except Exception as e:
        return make_response(jsonify({"error": str(e)}), 400)
