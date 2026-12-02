from app.extensions import db

class Transaction(db.Model):
    """Transaction model representing financial transactions"""
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)
    datetime = db.Column(db.DateTime, nullable=False)
    client_id = db.Column(db.Integer, nullable=False, index=True)
    card_id = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.String(100), nullable=False)
    use_chip = db.Column(db.String(100), nullable=False)
    merchant_id = db.Column(db.Integer, nullable=False)
    merchant_city = db.Column(db.String(100), nullable=False, index=True)
    merchant_state = db.Column(db.String(50), index=True)

    def __init__(self, id, datetime, client_id, card_id, amount, use_chip, merchant_id, merchant_city, merchant_state):
        self.id = id
        self.datetime = datetime
        self.client_id = client_id
        self.card_id = card_id
        self.amount = amount
        self.use_chip = use_chip
        self.merchant_id = merchant_id
        self.merchant_city = merchant_city
        self.merchant_state = merchant_state

    def __repr__(self):
            return f'<Transaction {self.id}>'

    def json(self):
        """Convert transaction to dictionary"""
        return {
            'id': self.id,
            'datetime': self.datetime.strftime('%Y-%m-%d %H:%M:%S') if self.datetime else None,
            'client_id': self.client_id,
            'card_id': self.card_id,
            'amount': self.amount,
            'use_chip': self.use_chip,
            'merchant_id': self.merchant_id,
            'merchant_city': self.merchant_city,
            'merchant_state': self.merchant_state
        }
