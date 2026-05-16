#!/usr/bin/env python3
"""
Hot Search Fetcher - Crawls Weibo & Douyin hot search top 10.
Run standalone or import fetch_all().
"""
import requests
import sqlite3
import json
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import DB_PATH, WEIBO_API, WEIBO_HEADERS, DOUYIN_API, DOUYIN_HEADERS


def fetch_weibo():
    """Fetch Weibo hot search top 10."""
    try:
        resp = requests.get(WEIBO_API, headers=WEIBO_HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if data.get('ok') != 1:
            print(f"[Weibo] API error: {data}")
            return []
        realtime = data.get('data', {}).get('realtime', [])
        results = []
        for item in realtime[:10]:
            results.append({
                'rank': item.get('realpos', 0),
                'keyword': item.get('word', ''),
                'hot_value': item.get('num', 0),
                'label': item.get('label_name', ''),
            })
        # If realpos is 0, fallback to order index
        for i, r in enumerate(results):
            if r['rank'] == 0:
                r['rank'] = i + 1
        print(f"[Weibo] Fetched {len(results)} items at {datetime.now()}")
        return results
    except Exception as e:
        print(f"[Weibo] Fetch failed: {e}")
        return []


def fetch_douyin():
    """Fetch Douyin hot search top 10."""
    try:
        resp = requests.get(DOUYIN_API, headers=DOUYIN_HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if data.get('status_code') != 0:
            print(f"[Douyin] API error: {data}")
            return []
        word_list = data.get('word_list', [])
        results = []
        for idx, item in enumerate(word_list[:10]):
            results.append({
                'rank': idx + 1,
                'keyword': item.get('word', ''),
                'hot_value': item.get('hot_value', 0),
                'label': str(item.get('label', '')),
            })
        print(f"[Douyin] Fetched {len(results)} items at {datetime.now()}")
        return results
    except Exception as e:
        print(f"[Douyin] Fetch failed: {e}")
        return []


def save_to_db(platform, items):
    """Save fetched items to SQLite database."""
    if not items:
        return 0
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    for item in items:
        cursor.execute('''
            INSERT INTO hotsearch (platform, rank, keyword, hot_value, label, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (platform, item['rank'], item['keyword'], item['hot_value'], item.get('label', ''), now))
    conn.commit()
    conn.close()
    return len(items)


def fetch_all():
    """Fetch both platforms and save to DB."""
    weibo_items = fetch_weibo()
    douyin_items = fetch_douyin()
    w_count = save_to_db('weibo', weibo_items)
    d_count = save_to_db('douyin', douyin_items)
    print(f"[DB] Saved Weibo={w_count}, Douyin={d_count}")
    return {'weibo': weibo_items, 'douyin': douyin_items}


if __name__ == '__main__':
    fetch_all()
