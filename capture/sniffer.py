import os
import sys
import logging

# Scapy'nin IPv6 yönlendirme vb. gereksiz uyarılarını gizlemek için
logging.getLogger("scapy.runtime").setLevel(logging.ERROR)
from scapy.all import sniff, IP, UDP, DNS, DNSQR

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model.detector import TunnelDetector

class DNSSniffer:
    def __init__(self, alert_callback=None):
        self.alert_callback = alert_callback
        try:
            self.detector = TunnelDetector()
        except Exception as e:
            print(f"Detector başlatılamadı: {e}")
            self.detector = None

    def start_sniffing(self, interface=None, pcap_file=None):
        """Dinleme veya PCAP okuma işlemini başlatır"""
        if pcap_file:
            print(f"PCAP dosyasından okunuyor: {pcap_file}")
            from scapy.utils import PcapReader
            try:
                for packet in PcapReader(pcap_file):
                    self.process_packet(packet)
                print("PCAP okuma tamamlandı.")
            except FileNotFoundError:
                print(f"Hata: PCAP dosyası bulunamadı -> {pcap_file}")
        else:
            print("Canlı DNS trafiği dinleniyor... (Durdurmak için Ctrl+C)")
            try:
                sniff(filter="udp port 53", prn=self.process_packet, store=False, iface=interface)
            except PermissionError:
                print("Hata: Canlı ağ trafiğini dinlemek için yönetici (root/sudo) yetkisi gereklidir.")

    def process_packet(self, packet):
        """Scapy ile yakalanan her bir paketin analizi"""
        if packet.haslayer(DNS) and packet.haslayer(DNSQR):
            try:
                query_name = packet[DNSQR].qname.decode('utf-8')
            except Exception:
                return

            domain = query_name.rstrip('.')
            if not domain:
                return

            ip_src = packet[IP].src if packet.haslayer(IP) else "Unknown"

            if self.detector:
                try:
                    score = self.detector.score(domain)
                    is_tunnel = self.detector.is_tunnel(domain)

                    if self.alert_callback:
                        self.alert_callback(ip_src, domain, score, is_tunnel)
                    else:
                        if is_tunnel:
                            print(f"[ALARM] Tünel! IP: {ip_src} | Domain: {domain} | Skor: {score:.4f}")
                        else:
                            print(f"[BİLGİ] Normal IP: {ip_src} | Domain: {domain} | Skor: {score:.4f}")
                except Exception as e:
                    # Model skorlamasında bir hata oluşursa göz ardı et veya logla
                    pass

if __name__ == "__main__":
    def test_callback(ip, domain, score, is_tunnel):
        if is_tunnel:
            print(f"🚨 [ALARM] IP: {ip} | Skor: {score:.4f} | Domain: {domain}")
        else:
            print(f"✅ [NORMAL] IP: {ip} | Skor: {score:.4f} | Domain: {domain}")

    sniffer = DNSSniffer(alert_callback=test_callback)
    
    # Kullanım örneği
    if len(sys.argv) > 1 and sys.argv[1] == '--pcap':
        if len(sys.argv) > 2:
            sniffer.start_sniffing(pcap_file=sys.argv[2])
        else:
            print("Bir PCAP dosyası girilmeli. Örn: python sniffer.py --pcap test.pcap")
    else:
        print("Uyarı: Canlı trafiği dinlemek için root yetkisi gerekebilir.")
        print("Devam etmek için yorum satırını kaldırın: sniffer.start_sniffing()")
        # sniffer.start_sniffing() 
