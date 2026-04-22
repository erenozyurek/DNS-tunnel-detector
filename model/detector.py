import os
import joblib
import sys

# Proje ana dizinini path'e ekle
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyzer.feature_extractor import extract_features
import pandas as pd

class TunnelDetector:
    def __init__(self, threshold=0.0): 
        # Isolation Forest için decision_function negatif değerleri anomaliyi (outlier) ifade eder
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.model_path = os.path.join(self.base_dir, 'model', 'trained_model.pkl')
        self.threshold = threshold
        self.model = None
        self._load_model()
        
    def _load_model(self):
        """Kaydedilmiş modeli yükle"""
        if not os.path.exists(self.model_path):
            print(f"Uyarı: Model dosyası bulunamadı: {self.model_path}. Lütfen önce trainer.py çalıştırarak modeli eğitin.")
        else:
            self.model = joblib.load(self.model_path)
            
    def set_threshold(self, threshold):
        """Eşik değerini ayarlar."""
        self.threshold = threshold
        
    def score(self, domain):
        """Tek bir domain için anomali skoru döndürür."""
        if self.model is None:
            raise ValueError("Model yüklenmedi. Önce modeli eğitin.")
            
        features = extract_features(domain)
        feature_cols = ['query_length', 'subdomain_length', 'shannon_entropy', 'unique_char_ratio', 'digit_ratio']
        
        df = pd.DataFrame([features], columns=feature_cols)
        
        # negative scores represent anomalies
        anomaly_score = self.model.decision_function(df)[0]
        return anomaly_score
        
    def is_tunnel(self, domain):
        """Skoru eşik değeriyle karşılaştırıp is_tunnel -> True/False döndürür."""
        anomaly_score = self.score(domain)
        return anomaly_score < self.threshold


if __name__ == "__main__":
    detector = TunnelDetector()
    if detector.model:
        test_normal = "www.google.com"
        test_tunnel = "m96o8fTy7f79x3pgjWrM4beZEEDIqXvseshDVQjerHLbcjwquTiesCyvB0op.zQMLO0xVDvkAYcyGgQkTT_M.evil-hacker.com"
        
        score_n = detector.score(test_normal)
        is_tun_n = detector.is_tunnel(test_normal)
        
        score_t = detector.score(test_tunnel)
        is_tun_t = detector.is_tunnel(test_tunnel)
        
        print(f"Normal Domain: {test_normal}")
        print(f"Skor: {score_n:.4f}, Tünel mi?: {is_tun_n}\n")
        
        print(f"Tünel Domain: {test_tunnel}")
        print(f"Skor: {score_t:.4f}, Tünel mi?: {is_tun_t}")
