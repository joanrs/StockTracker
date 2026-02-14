import os
import time
from datetime import datetime
import pandas as pd
import yfinance as yf
import requests


class FinnhubService:
    """Lightweight Finnhub client using REST endpoints (no extra deps).
    Requires environment variable `FINNHUB_API_KEY`.
    """
    def __init__(self):
        self.api_key = os.getenv('FINNHUB_API_KEY')
        self.base_url = 'https://finnhub.io/api/v1'
        self.session = requests.Session()
        self.quote_cache = {}
        self.cache_ttl = 15
        if not self.api_key:
            print("Warning: FINNHUB_API_KEY is not set. Finnhub requests will fail; the service will try yfinance as a fallback when possible.")

    def _request(self, path, params=None, max_attempts=3):
        if params is None:
            params = {}
        params['token'] = self.api_key
        url = f"{self.base_url}{path}"
        for attempt in range(max_attempts):
            try:
                r = self.session.get(url, params=params, timeout=10)
                r.raise_for_status()
                return r.json()
            except requests.exceptions.HTTPError as e:
                code = getattr(e.response, 'status_code', None)
                if code == 429:
                    backoff = (2 ** attempt) * 0.5
                    print(f"Finnhub rate-limited (attempt {attempt+1}/{max_attempts}), backing off {backoff}s")
                    time.sleep(backoff)
                    continue
                if code == 403:
                    print(f"Finnhub returned 403 Forbidden for {url}. Check FINNHUB_API_KEY and subscription permissions.")
                    return None
                print(f"HTTP error calling Finnhub {url}: {e}")
                return None
            except requests.exceptions.RequestException as e:
                backoff = (2 ** attempt) * 0.5
                print(f"Network error calling Finnhub {url}: {e} - backing off {backoff}s")
                time.sleep(backoff)
                continue
        print(f"Failed to call Finnhub {url} after {max_attempts} attempts")
        return None

    def get_quote(self, symbol):
        now = time.time()
        sym = symbol.upper()
        cached = self.quote_cache.get(sym)
        if cached and now - cached['ts'] < self.cache_ttl:
            return cached['data']

        data = self._request('/quote', {'symbol': sym})
        if not data or 'c' not in data:
            return None

        quote = {
            'symbol': sym,
            'open': float(data.get('o', 0) or 0),
            'high': float(data.get('h', 0) or 0),
            'low': float(data.get('l', 0) or 0),
            'price': float(data.get('c', 0) or 0),
            'volume': int(data.get('v', 0) or 0),
            'latest_trading_day': datetime.utcfromtimestamp(int(data.get('t', time.time()))).strftime('%Y-%m-%d'),
            'previous_close': float(data.get('pc', 0) or 0),
            'change': float((data.get('c') or 0) - (data.get('pc') or 0)),
            'change_percent': str(round(((data.get('c') or 0) - (data.get('pc') or 0)) / (data.get('pc') or 1) * 100, 2))
        }
        self.quote_cache[sym] = {'ts': now, 'data': quote}
        return quote

    def get_company_info(self, symbol):
        sym = symbol.upper()
        data = self._request('/stock/profile2', {'symbol': sym})
        if not data:
            return None
        return {
            'symbol': sym,
            'name': data.get('name', ''),
            'description': data.get('description', ''),
            'sector': data.get('finnhubIndustry', ''),
            'industry': data.get('finnhubIndustry', ''),
            'exchange': data.get('exchange', ''),
            'currency': data.get('currency', 'USD'),
            'market_cap': data.get('marketCapitalization')
        }

    def get_historical_data(self, symbol, interval='DAILY', outputsize='compact'):
        sym = symbol.upper()
        # choose days window
        days = 365 if outputsize == 'compact' else 3650
        to_ts = int(time.time())
        from_ts = to_ts - days * 86400
        params = {'symbol': sym, 'resolution': 'D', 'from': from_ts, 'to': to_ts}
        data = self._request('/stock/candle', params)
        if not data or data.get('s') != 'ok':
            # fallback to yfinance if Finnhub fails or no data (covers missing API key)
            try:
                from services import YFinanceService
            except Exception:
                # YFinanceService is defined later in this file; import via module
                from importlib import import_module
                mod = import_module('services')
                YFinanceService = getattr(mod, 'YFinanceService')

            yfs = YFinanceService()
            return yfs.get_historical_data(symbol, interval=interval, outputsize=outputsize)
        historical_data = []
        times = data.get('t', [])
        opens = data.get('o', [])
        highs = data.get('h', [])
        lows = data.get('l', [])
        closes = data.get('c', [])
        vols = data.get('v', [])
        for i, ts in enumerate(times):
            dt = datetime.utcfromtimestamp(int(ts)).strftime('%Y-%m-%d')
            historical_data.append({
                'date': dt,
                'open': float(opens[i]),
                'high': float(highs[i]),
                'low': float(lows[i]),
                'close': float(closes[i]),
                'volume': int(vols[i])
            })
        historical_data.sort(key=lambda x: x['date'])
        return historical_data

    def get_news_sentiment(self, symbol):
        # Finnhub provides company-news. We'll fetch last 7 days
        sym = symbol.upper()
        to_dt = datetime.utcnow().date()
        from_dt = to_dt - pd.Timedelta(days=7)
        params = {'symbol': sym, 'from': from_dt.strftime('%Y-%m-%d'), 'to': to_dt.strftime('%Y-%m-%d')}
        items = self._request('/company-news', params)
        news_items = []
        if not items:
            # fallback to yfinance news if Finnhub doesn't return items
            try:
                from services import YFinanceService
            except Exception:
                from importlib import import_module
                mod = import_module('services')
                YFinanceService = getattr(mod, 'YFinanceService')
            yfs = YFinanceService()
            return yfs.get_news_sentiment(symbol)
        for it in items[:20]:
            pub = datetime.utcfromtimestamp(int(it.get('datetime', time.time()))).strftime('%Y-%m-%dT%H:%M:%S')
            news_items.append({
                'title': it.get('headline', ''),
                'summary': it.get('summary', ''),
                'url': it.get('url', ''),
                'source': it.get('source', ''),
                'author': it.get('related', ''),
                'published_at': pub,
                'sentiment': '',
                'sentiment_score': 0,
                'topics': []
            })
        return news_items

    def get_market_indices(self):
        indices = {'SPY': "S&P 500 ETF", 'QQQ': "NASDAQ-100 ETF", 'DIA': "Dow Jones ETF", 'VIX': "Volatility Index"}
        results = {}
        for symbol, name in indices.items():
            time.sleep(0.25)
            q = self.get_quote(symbol)
            if q:
                results[symbol] = {'name': name, **q}
        return results

    def search_symbols(self, keyword):
        data = self._request('/search', {'q': keyword})
        results = []
        if not data:
            return []
        for r in data.get('result', [])[:10]:
            results.append({'symbol': r.get('symbol'), 'name': r.get('description'), 'type': r.get('type'), 'region': r.get('region', ''), 'currency': ''})
        return results


class YFinanceService:
    """Service backed by yfinance providing a compatible subset of methods."""
    def __init__(self):
        # yfinance does not require an API key
        self.ticker_cache = {}
        # simple in-memory quote cache to reduce API calls (symbol -> {'ts': epoch, 'data': {...}})
        self.quote_cache = {}
        self.cache_ttl = 15  # seconds

    def _get_ticker(self, symbol):
        symbol = symbol.upper()
        if symbol in self.ticker_cache:
            return self.ticker_cache[symbol]
        t = yf.Ticker(symbol)
        self.ticker_cache[symbol] = t
        return t

    def get_quote(self, symbol):
        """Get a lightweight quote for a symbol using yfinance."""
        now = time.time()
        sym = symbol.upper()
        # return cached quote if fresh
        cached = self.quote_cache.get(sym)
        if cached and now - cached['ts'] < self.cache_ttl:
            return cached['data']

        # Try with retries/backoff to handle transient 429 from Yahoo
        max_attempts = 4
        for attempt in range(max_attempts):
            try:
                t = self._get_ticker(sym)

                # safe access to fast_info/info
                try:
                    info = getattr(t, 'fast_info', {}) or {}
                except Exception:
                    info = {}

                # multiple fallbacks for price
                price = info.get('last_price') or info.get('lastPrice')
                previous_close = info.get('previous_close') or info.get('previousClose')

                try:
                    ticker_info = getattr(t, 'info', {}) or {}
                except Exception:
                    ticker_info = {}

                if price is None:
                    price = ticker_info.get('regularMarketPrice') or ticker_info.get('previousClose')

                if previous_close is None:
                    previous_close = ticker_info.get('previousClose')

                # final fallback to history (try 2 days to get previous close)
                if price is None:
                    hist = t.history(period='2d', interval='1d')
                    if not hist.empty:
                        price = float(hist['Close'].iloc[-1])
                        if len(hist['Close']) > 1:
                            previous_close = float(hist['Close'].iloc[-2])
                        else:
                            previous_close = price

                quote = {
                    'symbol': sym,
                    'open': float(info.get('open', 0) or 0),
                    'high': float(info.get('day_high', 0) or 0),
                    'low': float(info.get('day_low', 0) or 0),
                    'price': float(price or 0),
                    'volume': int(info.get('volume', 0) or 0),
                    'latest_trading_day': datetime.utcnow().strftime('%Y-%m-%d'),
                    'previous_close': float(previous_close or 0),
                    'change': float((price or 0) - (previous_close or 0)),
                    'change_percent': (str(round(((price or 0) - (previous_close or 0)) / (previous_close or 1) * 100, 2)))
                }

                # cache and return
                self.quote_cache[sym] = {'ts': now, 'data': quote}
                return quote

            except requests.exceptions.RequestException as e:
                # detect 429s and backoff
                status = None
                if hasattr(e, 'response') and e.response is not None:
                    try:
                        status = e.response.status_code
                    except Exception:
                        status = None

                if status == 429 or '429' in str(e):
                    backoff = (2 ** attempt) * 0.5
                    print(f"Rate limited by Yahoo/API (attempt {attempt+1}/{max_attempts}). Backing off {backoff}s")
                    time.sleep(backoff)
                    continue
                else:
                    print(f"Network error getting quote for {sym}: {e}")
                    return None
            except KeyError as e:
                # often yfinance internals raise KeyError for missing fields; retry with a short sleep
                print(f"KeyError accessing ticker data for {sym}: {e}")
                time.sleep(0.5)
                continue
            except Exception as e:
                print(f"Exception getting quote for {sym}: {e}")
                # small sleep then retry a couple times for transient errors
                time.sleep(0.5 * (attempt + 1))
                continue

        # exhausted retries
        print(f"Failed to fetch quote for {sym} after {max_attempts} attempts")
        return None

    def get_company_info(self, symbol):
        """Get company information via yfinance `info`."""
        try:
            t = self._get_ticker(symbol)
            info = t.info or {}
            return {
                'symbol': symbol.upper(),
                'name': info.get('shortName') or info.get('longName') or '',
                'description': info.get('longBusinessSummary', ''),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'exchange': info.get('exchange', ''),
                'currency': info.get('currency', 'USD'),
                'market_cap': info.get('marketCap'),
                'pe_ratio': info.get('forwardPE') or info.get('trailingPE'),
                'dividend_yield': info.get('dividendYield'),
                'beta': info.get('beta'),
            }
        except Exception as e:
            print(f"Exception getting company info for {symbol}: {e}")
            return None

    def get_historical_data(self, symbol, interval='DAILY', outputsize='compact'):
        """Get daily historical price data. Returns list of dicts sorted oldest-first."""
        try:
            t = self._get_ticker(symbol)
            period = '1y' if outputsize == 'compact' else 'max'
            df = t.history(period=period, interval='1d')
            if df.empty:
                return None
            historical_data = []
            for idx, row in df.iterrows():
                historical_data.append({
                    'date': idx.strftime('%Y-%m-%d'),
                    'open': float(row['Open']),
                    'high': float(row['High']),
                    'low': float(row['Low']),
                    'close': float(row['Close']),
                    'volume': int(row['Volume'])
                })
            historical_data.sort(key=lambda x: x['date'])
            return historical_data
        except Exception as e:
            print(f"Exception getting historical data for {symbol}: {e}")
            return None

    def get_news_sentiment(self, symbol):
        """Get recent news items for a symbol (no sentiment from yfinance)."""
        try:
            t = self._get_ticker(symbol)
            news = getattr(t, 'news', None)
            news_items = []
            if news:
                for item in news[:10]:
                    # yfinance news items have 'title', 'link', 'publisher', 'providerPublishTime'
                    published_at = item.get('providerPublishTime')
                    if isinstance(published_at, (int, float)):
                        # unix timestamp
                        published_at_str = datetime.utcfromtimestamp(int(published_at)).strftime('%Y-%m-%dT%H:%M:%S')
                    else:
                        published_at_str = item.get('published', '') or ''

                    news_items.append({
                        'title': item.get('title', ''),
                        'summary': item.get('summary', '') or '',
                        'url': item.get('link') or item.get('url') or '',
                        'source': item.get('publisher') or item.get('source', ''),
                        'author': '',
                        'published_at': published_at_str,
                        'sentiment': '',
                        'sentiment_score': 0,
                        'topics': []
                    })
            return news_items
        except Exception as e:
            print(f"Exception getting news for {symbol}: {e}")
            return []

    def get_market_indices(self):
        indices = {
            'SPY': "S&P 500 ETF",
            'QQQ': "NASDAQ-100 ETF",
            'DIA': "Dow Jones ETF",
            'VIX': "Volatility Index"
        }
        results = {}
        for symbol, name in indices.items():
            # small pause to reduce likelihood of rate limiting
            time.sleep(0.25)
            quote = self.get_quote(symbol)
            if quote:
                results[symbol] = { 'name': name, **quote }
        return results

    def search_symbols(self, keyword):
        """Best-effort symbol lookup: try exact symbol lookup via yfinance."""
        kw = keyword.strip().upper()
        try:
            t = self._get_ticker(kw)
            info = getattr(t, 'info', {}) or {}
            name = info.get('shortName') or info.get('longName') or ''
            if name:
                return [{ 'symbol': kw, 'name': name, 'type': info.get('quoteType', ''), 'region': info.get('region', ''), 'currency': info.get('currency', 'USD') }]
            return []
        except requests.exceptions.HTTPError as e:
            # propagate a friendly message on HTTP errors
            print(f"HTTP error searching for {keyword}: {e}")
            return []
        except Exception as e:
            print(f"Exception searching for {keyword}: {e}")
            return []

class DataUpdateService:
    def __init__(self, db, alpha_vantage_service):
        self.db = db
        self.av_service = alpha_vantage_service
    
    def update_company_prices(self, company_id, symbol):
        """Update stock prices for a company"""
        from models import StockPrice
        
        # Get real-time quote
        quote = self.av_service.get_quote(symbol)
        if not quote:
            return False
        
        # Get today's date
        today = datetime.now().date()
        
        # Check if we already have data for today
        existing_price = StockPrice.query.filter_by(
            company_id=company_id, 
            date=today
        ).first()
        
        if existing_price:
            # Update existing record
            existing_price.open_price = quote['open']
            existing_price.high_price = quote['high']
            existing_price.low_price = quote['low']
            existing_price.close_price = quote['price']
            existing_price.volume = quote['volume']
            existing_price.is_realtime = True
        else:
            # Create new record
            new_price = StockPrice(
                company_id=company_id,
                open_price=quote['open'],
                high_price=quote['high'],
                low_price=quote['low'],
                close_price=quote['price'],
                volume=quote['volume'],
                date=today,
                is_realtime=True
            )
            self.db.session.add(new_price)
        
        try:
            self.db.session.commit()
            return True
        except Exception as e:
            self.db.session.rollback()
            print(f"Error updating prices for {symbol}: {e}")
            return False
    
    def fetch_and_store_news(self, company_id, symbol):
        """Fetch and store news for a company"""
        from models import News
        
        news_items = self.av_service.get_news_sentiment(symbol)
        
        for item in news_items:
            # Check if news already exists (by URL)
            existing_news = News.query.filter_by(url=item['url']).first()
            
            if not existing_news:
                # Robust parsing of published_at (supports unix ts, ISO, and other common formats)
                published_raw = item.get('published_at')
                published_dt = None
                try:
                    if isinstance(published_raw, (int, float)):
                        published_dt = datetime.utcfromtimestamp(int(published_raw))
                    elif isinstance(published_raw, str) and published_raw.isdigit():
                        published_dt = datetime.utcfromtimestamp(int(published_raw))
                    elif isinstance(published_raw, str) and 'T' in published_raw:
                        try:
                            published_dt = datetime.strptime(published_raw, '%Y-%m-%dT%H:%M:%S')
                        except Exception:
                            try:
                                published_dt = datetime.fromisoformat(published_raw)
                            except Exception:
                                published_dt = datetime.utcnow()
                    else:
                        published_dt = datetime.utcnow()
                except Exception:
                    published_dt = datetime.utcnow()

                news = News(
                    company_id=company_id,
                    title=item.get('title', ''),
                    summary=item.get('summary', ''),
                    url=item.get('url', ''),
                    source=item.get('source', ''),
                    author=item.get('author', ''),
                    published_at=published_dt,
                    sentiment=item.get('sentiment', ''),
                    sentiment_score=item.get('sentiment_score', 0)
                )
                self.db.session.add(news)
        
        try:
            self.db.session.commit()
            return True
        except Exception as e:
            self.db.session.rollback()
            print(f"Error storing news for {symbol}: {e}")
            return False