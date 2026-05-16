import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'hotrank.db')

# Weibo Hot Search API
WEIBO_API = 'https://weibo.com/ajax/side/hotSearch'
WEIBO_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://weibo.com/',
    'Accept': 'application/json',
}

# Douyin Hot Search API
DOUYIN_API = 'https://www.iesdouyin.com/web/api/v2/hotsearch/billboard/word/'
DOUYIN_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://www.douyin.com/',
    'Accept': 'application/json',
}
