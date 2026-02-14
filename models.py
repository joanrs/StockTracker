from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Company(db.Model):
    __tablename__ = 'companies'
    
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(10), unique=True, nullable=False)  # AAPL, GOOGL, etc.
    name = db.Column(db.String(100), nullable=False)
    sector = db.Column(db.String(50))
    industry = db.Column(db.String(100))
    exchange = db.Column(db.String(20))
    currency = db.Column(db.String(3), default='USD')
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    prices = db.relationship('StockPrice', backref='company', lazy=True, cascade='all, delete-orphan')
    alerts = db.relationship('Alert', backref='company', lazy=True, cascade='all, delete-orphan')
    news = db.relationship('News', backref='company', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'symbol': self.symbol,
            'name': self.name,
            'sector': self.sector,
            'industry': self.industry,
            'exchange': self.exchange,
            'currency': self.currency,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class StockPrice(db.Model):
    __tablename__ = 'stock_prices'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    
    # Price data
    open_price = db.Column(db.Float)
    high_price = db.Column(db.Float)
    low_price = db.Column(db.Float)
    close_price = db.Column(db.Float)
    volume = db.Column(db.Integer)
    
    # Adjusted prices (for dividends/splits)
    adjusted_close = db.Column(db.Float)
    
    # Date of the price data
    date = db.Column(db.Date, nullable=False)
    
    # Real-time vs historical
    is_realtime = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'company_id': self.company_id,
            'open_price': self.open_price,
            'high_price': self.high_price,
            'low_price': self.low_price,
            'close_price': self.close_price,
            'volume': self.volume,
            'adjusted_close': self.adjusted_close,
            'date': self.date.isoformat() if self.date else None,
            'is_realtime': self.is_realtime,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Alert(db.Model):
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    
    # Alert type
    alert_type = db.Column(db.String(20), nullable=False)  # price_up, price_down, volume_spike, news
    
    # Alert configuration
    target_price = db.Column(db.Float)  # For price alerts
    target_volume = db.Column(db.Integer)  # For volume alerts
    percentage_change = db.Column(db.Float)  # For percentage-based alerts
    
    # Alert status
    is_active = db.Column(db.Boolean, default=True)
    last_triggered = db.Column(db.DateTime)
    trigger_count = db.Column(db.Integer, default=0)
    
    # Notification preferences
    notify_email = db.Column(db.Boolean, default=False)
    notify_browser = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'company_id': self.company_id,
            'alert_type': self.alert_type,
            'target_price': self.target_price,
            'target_volume': self.target_volume,
            'percentage_change': self.percentage_change,
            'is_active': self.is_active,
            'last_triggered': self.last_triggered.isoformat() if self.last_triggered else None,
            'trigger_count': self.trigger_count,
            'notify_email': self.notify_email,
            'notify_browser': self.notify_browser,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class News(db.Model):
    __tablename__ = 'news'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    
    # News data
    title = db.Column(db.String(500), nullable=False)
    summary = db.Column(db.Text)
    url = db.Column(db.String(500))
    source = db.Column(db.String(100))
    author = db.Column(db.String(100))
    
    # News metadata
    published_at = db.Column(db.DateTime)
    sentiment = db.Column(db.String(20))  # positive, negative, neutral
    sentiment_score = db.Column(db.Float)  # -1 to 1
    
    # User interaction
    is_saved = db.Column(db.Boolean, default=False)
    is_important = db.Column(db.Boolean, default=False)
    user_notes = db.Column(db.Text)
    
    # Category tags
    categories = db.Column(db.String(500))  # JSON array of categories
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'company_id': self.company_id,
            'title': self.title,
            'summary': self.summary,
            'url': self.url,
            'source': self.source,
            'author': self.author,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'sentiment': self.sentiment,
            'sentiment_score': self.sentiment_score,
            'is_saved': self.is_saved,
            'is_important': self.is_important,
            'user_notes': self.user_notes,
            'categories': self.categories,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Watchlist(db.Model):
    __tablename__ = 'watchlists'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    
    # Many-to-many relationship with companies
    companies = db.relationship('Company', secondary='watchlist_companies', backref='watchlists')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'companies': [company.to_dict() for company in self.companies],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Association table for many-to-many relationship between watchlists and companies
watchlist_companies = db.Table('watchlist_companies',
    db.Column('watchlist_id', db.Integer, db.ForeignKey('watchlists.id'), primary_key=True),
    db.Column('company_id', db.Integer, db.ForeignKey('companies.id'), primary_key=True)
)

class MarketOverview(db.Model):
    __tablename__ = 'market_overview'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Market indices
    sp500_value = db.Column(db.Float)
    sp500_change = db.Column(db.Float)
    sp500_change_percent = db.Column(db.Float)
    
    nasdaq_value = db.Column(db.Float)
    nasdaq_change = db.Column(db.Float)
    nasdaq_change_percent = db.Column(db.Float)
    
    dow_jones_value = db.Column(db.Float)
    dow_jones_change = db.Column(db.Float)
    dow_jones_change_percent = db.Column(db.Float)
    
    # Market sentiment indicators
    vix_value = db.Column(db.Float)  # Fear index
    vix_change = db.Column(db.Float)
    
    # Update timestamp
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'sp500_value': self.sp500_value,
            'sp500_change': self.sp500_change,
            'sp500_change_percent': self.sp500_change_percent,
            'nasdaq_value': self.nasdaq_value,
            'nasdaq_change': self.nasdaq_change,
            'nasdaq_change_percent': self.nasdaq_change_percent,
            'dow_jones_value': self.dow_jones_value,
            'dow_jones_change': self.dow_jones_change,
            'dow_jones_change_percent': self.dow_jones_change_percent,
            'vix_value': self.vix_value,
            'vix_change': self.vix_change,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }