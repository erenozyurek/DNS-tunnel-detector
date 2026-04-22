import os
import sys
import threading
import time
from collections import Counter
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO

# Proje ana dizinini path'e ekle
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from capture.sniffer import DNSSniffer

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dns_tunnel_secret!'
# Güvenlik izinleri (local test amaçlı)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# İstatistikleri RAM üzerinde tutalım
stats = {
    'total_queries': 0,
    'suspicious_queries': 0,
    'suspicious_ips': Counter(),
    'active_ips': set()
}

def sniffer_callback(ip, domain, score, is_tunnel):
    """Paket yakalandığında tetiklenen fonksiyon."""
    stats['total_queries'] += 1
    stats['active_ips'].add(ip)
    
    event_data = {
        'ip': ip,
        'domain': domain,
        'score': float(score),
        'is_tunnel': bool(is_tunnel),
        'timestamp': time.time()
    }
    
    # Tüm sorguları frontend'e aktar
    socketio.emit('dns_event', event_data)
    
    if is_tunnel:
        stats['suspicious_queries'] += 1
        stats['suspicious_ips'][ip] += 1
        # Sadece şüphelileri uyar
        socketio.emit('alert_event', event_data)

def start_sniffer_background(pcap_file=None):
    """Python Thread içinde ağ dinlemeyi başlatır."""
    try:
        sniffer = DNSSniffer(alert_callback=sniffer_callback)
        if pcap_file:
            print(f"[Backend Thread] PCAP dosyası başlatılıyor: {pcap_file}")
            sniffer.start_sniffing(pcap_file=pcap_file)
        else:
            print("[Backend Thread] Canlı ağ dinleniyor...")
            sniffer.start_sniffing()
    except Exception as e:
        print(f"[Backend Thread] Sniffer başlatılırken hata oluştu: {e}")

@app.route('/')
def index():
    """Ana dashboard arayüzünü döndürür."""
    # AŞAMA 6'da templates/index.html eklenecek
    # Eğer dosya yoksa Flask hata verebilir o yüzden şimdilik pasif bir mesaj veya hata beklet
    try:
        return render_template('index.html')
    except:
        return "<h1>AŞAMA 5 Tamamlandı: Dashboard Backend Çalışıyor!</h1><p>Henüz Aşama 6 (Frontend) tamamlanmadığı için giao (index.html) render edilemedi. API uçları aktif.</p>"

@app.route('/api/stats')
def get_stats():
    """Genel istatistikleri ve top 5 şüpheli IP'yi AJAX için JSON döndürür."""
    top_5_ips = dict(stats['suspicious_ips'].most_common(5))
    return jsonify({
        'total_queries': stats['total_queries'],
        'suspicious_queries': stats['suspicious_queries'],
        'active_ip_count': len(stats['active_ips']),
        'top_5_suspicious_ips': top_5_ips
    })

if __name__ == '__main__':
    # CLI argümanlarına göre pcap dosyası seçilebilir
    pcap = None
    if len(sys.argv) > 1 and sys.argv[1] == '--pcap':
        if len(sys.argv) > 2:
            pcap = sys.argv[2]

    print("[INFO] Arka planda sniffer thread'i başlatılıyor...")
    sniff_thread = threading.Thread(target=start_sniffer_background, args=(pcap,), daemon=True)
    sniff_thread.start()
    
    print("[INFO] Flask-SocketIO sunucusu başlatılıyor...")
    # Not: allow_unsafe_werkzeug True yapılırsa development modunda thread issue'sunu geçer
    socketio.run(app, debug=True, host='0.0.0.0', port=5001, allow_unsafe_werkzeug=True)
