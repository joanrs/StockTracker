from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os
import json

# Import models and services
from models import db, Company, StockPrice, Alert, News, Watchlist, MarketOverview
from services import FinnhubService, DataUpdateService

# Create Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tracker.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
CORS(app)

# Initialize services
from services import FinnhubService, YFinanceService, DataUpdateService
# Select data provider via DATA_PROVIDER env var: 'finnhub' or 'yfinance'
provider = os.getenv('DATA_PROVIDER', 'finnhub').strip().lower()
if provider == 'yfinance':
    alpha_vantage = YFinanceService()
else:
    alpha_vantage = FinnhubService()

data_service = DataUpdateService(db, alpha_vantage)

# Create tables
with app.app_context():
    db.create_all()

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/company/<int:company_id>')
def company_page(company_id):
    """Página de detalles de empresa (gráfico y noticias)"""
    return render_template('company.html', company_id=company_id)

# ==================== COMPANY ROUTES ====================

@app.route('/api/companies', methods=['GET'])
def get_companies():
    """Get all companies"""
    companies = Company.query.all()
    return jsonify([company.to_dict() for company in companies])

@app.route('/api/companies', methods=['POST'])
def add_company():
    """Add a new company"""
    data = request.get_json()
    symbol = data.get('symbol', '').upper()
    
    # Check if company already exists
    existing = Company.query.filter_by(symbol=symbol).first()
    if existing:
        return jsonify({'error': 'Company already exists'}), 400
    
    # Get company info from Alpha Vantage
    company_info = alpha_vantage.get_company_info(symbol)
    if not company_info:
        return jsonify({'error': 'Could not fetch company information'}), 400
    
    # Create company
    company = Company(
        symbol=symbol,
        name=company_info['name'],
        sector=company_info.get('sector', ''),
        industry=company_info.get('industry', ''),
        exchange=company_info.get('exchange', ''),
        currency=company_info.get('currency', 'USD')
    )
    
    db.session.add(company)
    db.session.commit()
    
    # Get current price
    data_service.update_company_prices(company.id, symbol)
    
    # Get historical data (1 year)
    historical_data = alpha_vantage.get_historical_data(symbol, outputsize='full')
    if historical_data:
        for price_data in historical_data:  # All historical data (1 year)
            stock_price = StockPrice(
                company_id=company.id,
                open_price=price_data['open'],
                high_price=price_data['high'],
                low_price=price_data['low'],
                close_price=price_data['close'],
                volume=price_data['volume'],
                date=datetime.strptime(price_data['date'], '%Y-%m-%d').date(),
                is_realtime=False
            )
            db.session.add(stock_price)
        
        db.session.commit()
    
    return jsonify(company.to_dict()), 201

@app.route('/api/companies/<int:company_id>', methods=['DELETE'])
def delete_company(company_id):
    """Delete a company"""
    company = Company.query.get_or_404(company_id)
    db.session.delete(company)
    db.session.commit()
    return jsonify({'message': 'Company deleted successfully'})

@app.route('/api/companies/search/<keyword>')
def search_companies(keyword):
    """Search for companies by keyword"""
    results = alpha_vantage.search_symbols(keyword)
    return jsonify(results)

# ==================== PRICE ROUTES ====================

@app.route('/api/companies/<int:company_id>/prices')
def get_company_prices(company_id):
    """Get price history for a company"""
    days = request.args.get('days', 365, type=int)
    
    prices = StockPrice.query.filter_by(company_id=company_id)\
        .order_by(StockPrice.date.desc())\
        .limit(days)\
        .all()
    
    return jsonify([price.to_dict() for price in reversed(prices)])

@app.route('/api/companies/<int:company_id>/quote')
def get_company_quote(company_id):
    """Get real-time quote for a company"""
    company = Company.query.get_or_404(company_id)
    quote = alpha_vantage.get_quote(company.symbol)
    
    if quote:
        # Update database with latest price
        data_service.update_company_prices(company_id, company.symbol)
        return jsonify(quote)
    else:
        return jsonify({'error': 'Could not fetch quote'}), 400

# ==================== ALERT ROUTES ====================

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get all alerts"""
    alerts = Alert.query.all()
    return jsonify([alert.to_dict() for alert in alerts])

@app.route('/api/alerts', methods=['POST'])
def create_alert():
    """Create a new alert"""
    data = request.get_json()
    
    alert = Alert(
        company_id=data['company_id'],
        alert_type=data['alert_type'],
        target_price=data.get('target_price'),
        target_volume=data.get('target_volume'),
        percentage_change=data.get('percentage_change'),
        is_active=data.get('is_active', True),
        notify_email=data.get('notify_email', False),
        notify_browser=data.get('notify_browser', True)
    )
    
    db.session.add(alert)
    db.session.commit()
    
    return jsonify(alert.to_dict()), 201

@app.route('/api/alerts/<int:alert_id>', methods=['PUT'])
def update_alert(alert_id):
    """Update an alert"""
    alert = Alert.query.get_or_404(alert_id)
    data = request.get_json()
    
    alert.alert_type = data.get('alert_type', alert.alert_type)
    alert.target_price = data.get('target_price', alert.target_price)
    alert.target_volume = data.get('target_volume', alert.target_volume)
    alert.percentage_change = data.get('percentage_change', alert.percentage_change)
    alert.is_active = data.get('is_active', alert.is_active)
    alert.notify_email = data.get('notify_email', alert.notify_email)
    alert.notify_browser = data.get('notify_browser', alert.notify_browser)
    
    db.session.commit()
    return jsonify(alert.to_dict())

@app.route('/api/alerts/<int:alert_id>', methods=['DELETE'])
def delete_alert(alert_id):
    """Delete an alert"""
    alert = Alert.query.get_or_404(alert_id)
    db.session.delete(alert)
    db.session.commit()
    return jsonify({'message': 'Alert deleted successfully'})

# ==================== NEWS ROUTES ====================

@app.route('/api/companies/<int:company_id>/news')
def get_company_news(company_id):
    """Get news for a company"""
    company = Company.query.get_or_404(company_id)
    
    # Fetch latest news from API
    data_service.fetch_and_store_news(company_id, company.symbol)
    
    # Get news from database
    news = News.query.filter_by(company_id=company_id)\
        .order_by(News.published_at.desc())\
        .limit(20)\
        .all()
    
    return jsonify([item.to_dict() for item in news])

@app.route('/api/news/<int:news_id>', methods=['PUT'])
def update_news(news_id):
    """Update news item (mark as important, add notes)"""
    news = News.query.get_or_404(news_id)
    data = request.get_json()
    
    news.is_saved = data.get('is_saved', news.is_saved)
    news.is_important = data.get('is_important', news.is_important)
    news.user_notes = data.get('user_notes', news.user_notes)
    
    db.session.commit()
    return jsonify(news.to_dict())

@app.route('/api/news/saved')
def get_saved_news():
    """Get all saved news"""
    news = News.query.filter_by(is_saved=True)\
        .order_by(News.published_at.desc())\
        .all()
    
    return jsonify([item.to_dict() for item in news])

# ==================== WATCHLIST ROUTES ====================

@app.route('/api/watchlists', methods=['GET'])
def get_watchlists():
    """Get all watchlists"""
    watchlists = Watchlist.query.all()
    return jsonify([wl.to_dict() for wl in watchlists])

@app.route('/api/watchlists', methods=['POST'])
def create_watchlist():
    """Create a new watchlist"""
    data = request.get_json()
    
    watchlist = Watchlist(
        name=data['name'],
        description=data.get('description', '')
    )
    
    # Add companies if specified
    if 'company_ids' in data:
        companies = Company.query.filter(Company.id.in_(data['company_ids'])).all()
        watchlist.companies.extend(companies)
    
    db.session.add(watchlist)
    db.session.commit()
    
    return jsonify(watchlist.to_dict()), 201

@app.route('/api/watchlists/<int:watchlist_id>', methods=['PUT'])
def update_watchlist(watchlist_id):
    """Update a watchlist"""
    watchlist = Watchlist.query.get_or_404(watchlist_id)
    data = request.get_json()
    
    watchlist.name = data.get('name', watchlist.name)
    watchlist.description = data.get('description', watchlist.description)
    
    # Update companies if specified
    if 'company_ids' in data:
        watchlist.companies.clear()
        companies = Company.query.filter(Company.id.in_(data['company_ids'])).all()
        watchlist.companies.extend(companies)
    
    db.session.commit()
    return jsonify(watchlist.to_dict())

@app.route('/api/watchlists/<int:watchlist_id>', methods=['DELETE'])
def delete_watchlist(watchlist_id):
    """Delete a watchlist"""
    watchlist = Watchlist.query.get_or_404(watchlist_id)
    db.session.delete(watchlist)
    db.session.commit()
    return jsonify({'message': 'Watchlist deleted successfully'})

# ==================== DASHBOARD ROUTES ====================

@app.route('/api/dashboard')
def get_dashboard_data():
    """Get dashboard data"""
    # Get market indices (try external service, else fallback to DB values)
    indices = {}
    try:
        indices = alpha_vantage.get_market_indices() or {}
    except Exception as e:
        print(f"Market indices fetch failed: {e}")

    # Fallback: if external service returned nothing, build indices from DB
    if not indices:
        indices = {}
        indices_symbols = ['SPY', 'QQQ', 'DIA', 'VIX']
        for sym in indices_symbols:
            # try to find a company with that symbol and its latest price
            company = Company.query.filter_by(symbol=sym).first()
            if company:
                latest_price = StockPrice.query.filter_by(company_id=company.id).order_by(StockPrice.date.desc()).first()
                if latest_price:
                    indices[sym] = {
                        'name': sym,
                        'symbol': sym,
                        'price': latest_price.close_price,
                        'open': latest_price.open_price,
                        'high': latest_price.high_price,
                        'low': latest_price.low_price,
                        'volume': latest_price.volume,
                        'previous_close': latest_price.close_price,
                        'change': 0,
                        'change_percent': 0
                    }
    
    # Get companies with their latest prices
    companies = Company.query.all()
    companies_data = []
    
    for company in companies:
        latest_price = StockPrice.query.filter_by(company_id=company.id)\
            .order_by(StockPrice.date.desc())\
            .first()
        
        if latest_price:
            # Get previous close for change calculation
            previous_price = StockPrice.query.filter_by(company_id=company.id)\
                .order_by(StockPrice.date.desc())\
                .offset(1)\
                .first()
            
            change = latest_price.close_price - (previous_price.close_price if previous_price else latest_price.close_price)
            change_percent = (change / (previous_price.close_price if previous_price else latest_price.close_price)) * 100 if (previous_price and previous_price.close_price != 0) else 0
            
            companies_data.append({
                'company': company.to_dict(),
                'current_price': latest_price.close_price,
                'change': change,
                'change_percent': change_percent,
                'volume': latest_price.volume,
                'last_updated': latest_price.created_at.isoformat()
            })
    
    # Get recent alerts (last 24 hours)
    recent_alerts = Alert.query.filter(
        Alert.last_triggered >= datetime.utcnow() - timedelta(hours=24)
    ).all()
    
    return jsonify({
        'market_indices': indices,
        'companies': companies_data,
        'recent_alerts': [alert.to_dict() for alert in recent_alerts],
        'total_companies': len(companies),
        'total_alerts': Alert.query.count(),
        'saved_news': News.query.filter_by(is_saved=True).count()
    })

# ==================== BACKGROUND TASKS ====================

def update_all_prices():
    """Update prices for all companies"""
    with app.app_context():
        companies = Company.query.all()
        for company in companies:
            data_service.update_company_prices(company.id, company.symbol)
            time.sleep(12)  # Rate limiting (5 requests per minute)

# ==================== MAIN ====================

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)