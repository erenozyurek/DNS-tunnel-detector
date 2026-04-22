import argparse
import os
import sys
import threading
import time
import webbrowser
import csv
import random

# Proje ana dizinini path'e ekle
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model.trainer import train_model
from analyzer.simulator import main as run_simulator
from dashboard.app import app, socketio, sniffer_callback, start_sniffer_background
from model.detector import TunnelDetector

def simulate_traffic_flow():
    """CSV loglarından okuyup Flask backend'ine canlı trafikmiş gibi akıtır."""
    print("[Simülasyon] Trafik üretiliyor...")
    # simulator.py daki main() fonksiyonunu çağırarak 2000 normal 500 tünel üretip kaydettirir
    run_simulator()
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    n_file = os.path.join(base_dir, 'data', 'normal_traffic.csv')
    t_file = os.path.join(base_dir, 'data', 'tunnel_traffic.csv')
    
    all_traffic = []
    
    try:
        detector = TunnelDetector()
    except Exception as e:
        print(f"Model yüklenemedi, simülasyon başlatılamıyor: {e}")
        return

    # CSV verilerini oku
    for filename, is_t in [(n_file, False), (t_file, True)]:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Tüneller 10'lu IP bloğundan, normaller 192'li bloktan geliyormuş gibi simüle et
                    ip = f"10.0.0.{random.randint(100, 105)}" if is_t else f"192.168.1.{random.randint(20, 40)}"
                    all_traffic.append({
                        'domain': row['domain'],
                        'ip': ip
                    })
                    
    # Daha gerçekçi görünmesi için veriyi karıştır
    random.shuffle(all_traffic)
    
    print("[Simülasyon] Dashboard'a akan canlı veri tetiklendi...")
    
    # Gerçek zamanlı gibi yavaş yavaş gönder
    for pkt in all_traffic:
        time.sleep(random.uniform(0.1, 0.8)) # 100ms - 800ms arası bekleme
        domain = pkt['domain']
        score = detector.score(domain)
        is_tunnel = detector.is_tunnel(domain)
        
        # Sonucu dashboard olay yöneticisine ilet
        sniffer_callback(pkt['ip'], domain, score, is_tunnel)

def main():
    parser = argparse.ArgumentParser(description="DNS Tunnel Detector Ana Giriş Noktası")
    parser.add_argument('--mode', choices=['live', 'simulate'], help="Çalışma modu (live: gerçek wifi/eth | simulate: rastgele log)")
    parser.add_argument('--train', action='store_true', help="Sistemi Isolation Forest modeliyle baştan eğit")
    args = parser.parse_args()

    # EĞİTİM MODU
    if args.train:
        print("======== MOD: EĞİTİM ========")
        train_model()
        if not args.mode:
            # Sadece --train girdiyse çık
            return

    # ÇALIŞMA MODLARI
    if args.mode:
        print(f"======== MOD: {args.mode.upper()} ========")
        if args.mode == 'simulate':
            # Simülasyon threadini başlat
            sim_thread = threading.Thread(target=simulate_traffic_flow, daemon=True)
            sim_thread.start()
            
        elif args.mode == 'live':
            # Canlı izleme başlat
            print("[INFO] Canlı ağ dinleyicisi başlatılıyor. Root yetkisi gerekebilir.")
            sniff_thread = threading.Thread(target=start_sniffer_background, args=(None,), daemon=True)
            sniff_thread.start()
            
        # 2 Saniye sonra tarayıcıyı otomatik aç
        def open_browser():
            time.sleep(2)
            try:
                webbrowser.open("http://localhost:5000")
            except:
                pass
            
        threading.Thread(target=open_browser, daemon=True).start()
        
        # Flask Sunucusunu başlat (Bloklayan işlem olduğu için en son yazılır)
        print("[SİSTEM] Web Arayüzü Başlatılıyor: http://localhost:5000")
        socketio.run(app, debug=False, host='0.0.0.0', port=5001, allow_unsafe_werkzeug=True)
    else:
        if not args.train:
            parser.print_help()

if __name__ == '__main__':
    main()
