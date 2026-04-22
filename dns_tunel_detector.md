DNS Tunnel Detector
DNS Tünelleme Saldırısı Tespit Sistemi
Projenin Amacı
Bu sistem, ağ üzerindeki DNS trafiğini gerçek zamanlı olarak izleyerek, DNS protokolünü veri sızdırma kanalı olarak kullanan tünelleme saldırılarını makine öğrenmesi ile tespit eder.
Saldırganlar, firewall'ların genellikle DNS trafiğini zararsız kabul etmesinden yararlanarak gizli verileri Base64 ile encode edip DNS sorgularının subdomain kısmına gömer ve bu yolla veri çalar ya da komuta sunucusuyla iletişim kurar. Bu proje bu davranışı otomatik olarak yakalar ve görselleştirir.

Sistem Nasıl Çalışır

Scapy kütüphanesi ile ağdaki tüm DNS paketleri dinlenir
Her sorgu için üç temel metrik hesaplanır:

Sorgu uzunluğu: Tünel trafiği anormal uzun subdomain içerir
Shannon Entropy: Encode edilmiş veri yüksek rastgelelik taşır
Frekans: Tünel aracı kısa sürede çok sayıda sorgu üretir


Bu metrikler Isolation Forest modeline beslenir
Model her sorguya bir anomali skoru atar
Şüpheli sorgular Flask tabanlı web dashboard'a gerçek zamanlı olarak iletilir
Dashboard üzerinde alarm, grafik ve şüpheli IP/domain listesi gösterilir


Klasör Yapısı
dns_tunnel_detector/
├── capture/
│   └── sniffer.py          → Scapy ile DNS paket yakalama modülü
├── analyzer/
│   ├── feature_extractor.py → Uzunluk, entropy, frekans hesaplama
│   └── simulator.py        → Normal ve tünel DNS trafiği simülatörü
├── model/
│   ├── trainer.py          → Isolation Forest model eğitimi
│   └── detector.py         → Gerçek zamanlı anomali skoru üretimi
├── dashboard/
│   ├── app.py              → Flask + SocketIO backend
│   ├── templates/
│   │   └── index.html      → Ana dashboard sayfası
│   └── static/
│       ├── main.js         → Gerçek zamanlı güncelleme (SocketIO)
│       └── style.css       → Arayüz stilleri
├── data/
│   ├── normal_traffic.csv  → Normal DNS sorguları (simüle)
│   └── tunnel_traffic.csv  → Tünel DNS sorguları (simüle)
├── tests/
│   └── test_detector.py    → Birim testler
├── main.py                 → Sistemi ayağa kaldıran ana giriş noktası
├── requirements.txt        → Bağımlılıklar
└── PROJECT.md              → Bu dosya

Kullanılan Teknolojiler
TeknolojiKullanım AmacıPython 3.xAna programlama diliScapyDNS paket yakalama ve ayrıştırmascikit-learnIsolation Forest anomali tespitiNumPy / PandasVeri işleme ve feature extractionFlaskWeb dashboard backendFlask-SocketIOGerçek zamanlı veri iletimiChart.jsDashboard grafikleriHTML / CSS / JSDashboard frontend

TODO — Geliştirme Aşamaları
Aşağıdaki adımları sırasıyla tamamla. Her adımı bitirince yanına [x] koy.

AŞAMA 1 — Trafik Simülatörü
Dosya: analyzer/simulator.py

 [x] Normal DNS sorguları üreten fonksiyon yaz (google.com, youtube.com gibi gerçekçi domainler)
 [x] DNS tünel trafiği simüle eden fonksiyon yaz (Base64 encode edilmiş rastgele veri subdomain olarak)
 [x] Üretilen trafiği data/normal_traffic.csv ve data/tunnel_traffic.csv dosyalarına kaydet
 [x] Her kayıt için timestamp, domain, query_type alanları olsun


AŞAMA 2 — Feature Extraction (Özellik Çıkarma)
Dosya: analyzer/feature_extractor.py

 query_length(domain) → domain string uzunluğunu döndür
 subdomain_length(domain) → sadece subdomain kısmının uzunluğunu döndür
 shannon_entropy(domain) → Shannon entropy formülünü uygula (math.log2 kullan)
 unique_char_ratio(domain) → benzersiz karakter / toplam karakter oranı
 digit_ratio(domain) → rakam oranı (encode edilmiş veride yüksek olur)
 extract_features(domain) → yukarıdaki tüm metrikleri dict olarak döndüren ana fonksiyon
 CSV dosyasındaki tüm kayıtlara feature extraction uygulayan batch fonksiyonu


AŞAMA 3 — Isolation Forest Modeli
Dosya: model/trainer.py ve model/detector.py

 trainer.py: normal_traffic.csv üzerinde Isolation Forest eğit (contamination=0.05)
 trainer.py: modeli model/trained_model.pkl olarak kaydet (pickle/joblib)
 detector.py: kaydedilmiş modeli yükle
 detector.py: tek bir domain için anomali skoru döndüren score(domain) fonksiyonu yaz
 detector.py: skoru eşik değeriyle karşılaştırıp is_tunnel(domain) → True/False döndür
 Eşik değerini ayarlanabilir parametre olarak tut


AŞAMA 4 — Paket Yakalama Modülü
Dosya: capture/sniffer.py

 Scapy ile UDP port 53 trafiğini dinleyen start_sniffing() fonksiyonu yaz
 Yakalanan paketten domain adını ve kaynak IP'yi çıkar
 Her paketi feature extraction'dan geçir
 Sonucu detector modülüne gönder
 Şüpheliyse callback fonksiyonu ile bildir (dashboard'a iletmek için)
 Gerçek ağ erişimi yoksa pcap dosyasından okuma modu ekle


AŞAMA 5 — Web Dashboard Backend
Dosya: dashboard/app.py

 [x] Flask uygulaması oluştur
 [x] Flask-SocketIO entegre et
 [x] / route → index.html sayfasını sun
 [x] /api/stats route → toplam sorgu, şüpheli sorgu, top 5 şüpheli IP döndür (JSON)
 [x] SocketIO dns_event eventi: her yakalanan sorguyu frontend'e ilet
 [x] SocketIO alert_event eventi: sadece şüpheli sorguları ilet
 [x] Sniffer modülünü ayrı thread'de başlat


AŞAMA 6 — Web Dashboard Frontend
Dosya: dashboard/templates/index.html, static/main.js, static/style.css

 [x] Genel istatistik kartları: Toplam Sorgu / Şüpheli Sorgu / Aktif IP Sayısı
 [x] Gerçek zamanlı güncellenen tablo: zaman, kaynak IP, domain, anomali skoru, durum
 [x] Chart.js ile zaman serisi grafiği: normal vs şüpheli sorgu sayısı
 [x] Şüpheli sorgu geldiğinde tablo satırı kırmızı renk ve alarm ikonu
 [x] SocketIO ile backend'den gelen eventleri dinle ve tabloyu güncelle
 [x] Sade, koyu tema arayüz


AŞAMA 7 — Ana Giriş Noktası
Dosya: main.py

 [x] Argparse ile çalışma modu seç: --mode live (gerçek trafik) veya --mode simulate (simüle trafik)
 [x] --mode simulate: simulator.py ile trafik üret, modelden geçir, dashboard'a gönder
 [x] --mode live: sniffer.py başlat, gerçek trafiği dinle
 [x] --train bayrağı: modeli yeniden eğit
 [x] Flask uygulamasını başlat, tarayıcıda localhost:5000 aç


AŞAMA 8 — Test ve Doğrulama
Dosya: tests/test_detector.py

 [x] Bilinen normal domainler için entropy değerlerini test et
 [x] Bilinen tünel domainleri için yüksek anomali skoru doğrula
 [x] Feature extractor çıktılarını birim test et
 [x] Model doğruluğunu simüle edilmiş veriyle ölç (precision, recall yaz)
 [x] Sunum için karşılaştırmalı tablo hazırla: normal vs tünel metrik değerleri


Sunum Senaryosu

python main.py --train → model eğitilir
python main.py --mode simulate → sistem başlar, dashboard açılır
Terminalde önce normal trafik akar → dashboard sakin
Tünel trafiği başlar → kırmızı alarmlar dashboard'a düşer
Grafikte anomali spike'ı görülür
Şüpheli IP ve domain tabloda listelenir


Kurulum
bashcd dns_tunnel_detector
pip install -r requirements.txt
python main.py --train
python main.py --mode simulate
Tarayıcıda http://localhost:5000 adresini aç.