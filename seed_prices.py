#!/usr/bin/env python
"""Seed historical price data for testing"""
from app import app, db
from models import Company, StockPrice
from datetime import datetime, timedelta
import random

def seed_prices():
    with app.app_context():
        companies = Company.query.all()
        
        for company in companies:
            # Delete old prices
            StockPrice.query.filter_by(company_id=company.id).delete()
            
            # Generate 365 days (1 year) of data
            base_price = random.uniform(100, 300)
            for i in range(365):
                date = datetime.now().date() - timedelta(days=364-i)
                price_change = random.uniform(-5, 5)
                open_price = base_price
                close_price = base_price + price_change
                high_price = max(open_price, close_price) + random.uniform(0, 3)
                low_price = min(open_price, close_price) - random.uniform(0, 3)
                volume = random.randint(1000000, 50000000)
                
                stock_price = StockPrice(
                    company_id=company.id,
                    open_price=round(open_price, 2),
                    high_price=round(high_price, 2),
                    low_price=round(low_price, 2),
                    close_price=round(close_price, 2),
                    volume=volume,
                    date=date,
                    is_realtime=False
                )
                db.session.add(stock_price)
                base_price = close_price
            
            db.session.commit()
            print(f"✓ {company.symbol}: 365 días de datos agregados")

if __name__ == '__main__':
    seed_prices()
    print("\n✓ Datos históricos (1 año) agregados exitosamente")
