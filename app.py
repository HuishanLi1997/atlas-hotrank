#!/usr/bin/env python3
from flask import Flask, render_template, jsonify, request
import sqlite3
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import DB_PATH
from fetcher import fetch_all

last_fetch_time = 0
FETCH_COOLDOWN = 60  # seconds

app = Flask(__name__, static_url_path='/hotrank/static', static_folder='static', template_folder='templates')


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_latest_hotrank(platform, limit=10):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT rank, keyword, hot_value, label, created_at
        FROM hotsearch
        WHERE platform = ?
        AND created_at = (
            SELECT MAX(created_at) FROM hotsearch WHERE platform = ?
        )
        ORDER BY rank ASC
        LIMIT ?
    ''', (platform, platform, limit))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_last_update_time():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT MAX(created_at) as last_update FROM hotsearch')
    row = cursor.fetchone()
    conn.close()
    return row['last_update'] if row and row['last_update'] else None


@app.route('/hotrank/')
def index():
    return render_template('index.html')


@app.route('/hotrank/api/data')
def api_data():
    weibo = get_latest_hotrank('weibo')
    douyin = get_latest_hotrank('douyin')
    last_update = get_last_update_time()
    return jsonify({
        'weibo': weibo,
        'douyin': douyin,
        'last_update': last_update,
    })


@app.route('/hotrank/api/refresh', methods=['POST'])
def api_refresh():
    global last_fetch_time
    try:
        now = time.time()
        if now - last_fetch_time < FETCH_COOLDOWN:
            return jsonify({
                'success': True,
                'skipped': True,
                'message': '数据已是最新，跳过刷新',
            })
        last_fetch_time = now
        result = fetch_all()
        return jsonify({
            'success': True,
            'weibo_count': len(result.get('weibo', [])),
            'douyin_count': len(result.get('douyin', [])),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5004, debug=False)
