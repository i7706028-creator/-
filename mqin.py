import os
import requests
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

TOKEN = os.environ.get('9264685209:AAHH76Ou7cmdu9NCgPFKRAAVi2fvNz_sSaI')
CHAT_ID = os.environ.get('8400890981')


@app.route('/')
def index():
    with open('index.html', 'r', encoding='utf-8') as f:
        return f.read()


@app.route('/api/send', methods=['POST'])
def send_message():
    data = request.get_json(silent=True) or {}
    message = (data.get('message') or '').strip()

    if not message:
        return jsonify(error='Пустое сообщение'), 400
    if len(message) > 1000:
        return jsonify(error='Слишком длинное'), 400
    if not TOKEN or not CHAT_ID:
        return jsonify(error='Секреты не заданы'), 500

    now = datetime.now().strftime('%d.%m.%Y %H:%M')
    text = f"💌 <b>Новое сообщение с сайта</b>\n\n{message}\n\n🕐 {now}"

    try:
        r = requests.post(
            f'https://api.telegram.org/bot{TOKEN}/sendMessage',
            json={
                'chat_id': CHAT_ID,
                'text': text,
                'parse_mode': 'HTML',
                'disable_web_page_preview': True,
            },
            timeout=10,
        )
        if not r.ok:
            print('Telegram error:', r.text)
            return jsonify(error='Не удалось отправить'), 500
    except Exception as e:
        print('Error:', e)
        return jsonify(error='Ошибка сети'), 500

    return jsonify(ok=True)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)