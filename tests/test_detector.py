import unittest
import os
import sys
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score

# Proje ana dizinini path'e ekle
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyzer.feature_extractor import shannon_entropy, extract_features
from model.detector import TunnelDetector

class TestDNSDetector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Test sınıfı başlamadan önce model nesnesini ayağa kaldır."""
        try:
            cls.detector = TunnelDetector()
        except Exception:
            cls.detector = None
            
    def setUp(self):
        if not self.detector or not self.detector.model:
            self.skipTest("Model yüklenemedi. (trainer.py çalıştırılmamış olabilir)")

    def test_normal_domain_entropy(self):
        """Bilinen normal domainler için entropy kontrolü"""
        normal_domain = "www.google.com"
        ent = shannon_entropy(normal_domain)
        # Normal google.com entropysinin genelde 3-3.5 altı olması beklenir
        self.assertLess(ent, 3.5, f"{normal_domain} için entropy fazla yüksek: {ent}")

    def test_tunnel_domain_entropy(self):
        """Tünel domainler için yüksek entropy kontrolü"""
        tunnel_domain = "m96o8fTy7f79x3pgjWrM4beZEEDIqXvseshDVQj.evil-hacker.com"
        ent = shannon_entropy(tunnel_domain)
        # Tünel payloads genelde karışık olduğu için 4'ün üstündedir
        self.assertGreater(ent, 3.8, f"{tunnel_domain} için entropy düşük: {ent}")

    def test_feature_extractor(self):
        """Feature extractor fonksiyonlarının beklentiyi karşılaması durumu"""
        domain = "test.google.com"
        features = extract_features(domain)
        
        self.assertIn("query_length", features)
        self.assertIn("subdomain_length", features)
        self.assertIn("shannon_entropy", features)
        
        self.assertEqual(features["query_length"], len("test.google.com"))
        
        # 'test' alt domaini 4 karakterlidir
        self.assertGreaterEqual(features["subdomain_length"], 4) 

    def test_tunnel_detector_score(self):
        """Bilinen tünel domaini için isolation forest skoru algılaması"""
        tunnel_domain = "CkPB4AxLvolNw_QppJnM8KD5dWA_WXgBMWaEE1t3iUZ1gNjuHEoGgWZMSeOy.5yRvD3l1CwpnzxMxAb_SkQepCAGRZiNWbOzEwSlKHqsVKv8.evil-hacker.com"
        score = self.detector.score(tunnel_domain)
        is_tunnel = self.detector.is_tunnel(tunnel_domain)
        
        # Test skoru eşik değerinden küçük yani anomali olmalıdır
        self.assertLess(score, self.detector.threshold, "Bu domain tünel olarak algılanmalıydı!")
        self.assertTrue(is_tunnel)
        
    def test_model_accuracy(self):
        """Model doğruluğunu simüle edilen veride test edip metric yazdırma"""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        n_file = os.path.join(base_dir, 'data', 'normal_traffic.csv')
        t_file = os.path.join(base_dir, 'data', 'tunnel_traffic.csv')
        
        if not os.path.exists(n_file) or not os.path.exists(t_file):
            self.skipTest("CSV data setleri eksik!")
            
        n_df = pd.read_csv(n_file).head(200) 
        t_df = pd.read_csv(t_file).head(100)
        
        # Hedeflenen (y_true): 0=Normal, 1=Tünel
        y_true = [0] * len(n_df) + [1] * len(t_df)
        y_pred = []
        
        all_domains = list(n_df['domain']) + list(t_df['domain'])
        for domain in all_domains:
            y_pred.append(1 if self.detector.is_tunnel(domain) else 0)
            
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        
        print("\n" + "-"*40)
        print("📊 MODEL BAŞARIM METRİKLERİ")
        print("-" * 40)
        print(f"Precision (Kesinlik): {precision:.4f}")
        print(f"Recall (Duyarlılık):  {recall:.4f}")
        print(f"F1-Score:             {f1:.4f}")
        print("-" * 40)
        
        # Threshold çok serbest kalır diye basit bir %80 asgari başarı koşulu
        self.assertGreaterEqual(precision, 0.8, "Precision çok düşük, false positive yüksek.")
        self.assertGreaterEqual(recall, 0.8, "Recall çok düşük, algılamada eksik var.")

def print_comparative_table():
    """Sunumlar için örnek bir tablo karşılaştırması yazar."""
    normal_domain = "maps.google.com"
    tunnel_domain = "NR4khURmILqKBtCoi1B6cnQ9CWS-qh3312ZFO6.evil-hacker.com"
    
    n_feat = extract_features(normal_domain)
    t_feat = extract_features(tunnel_domain)
    
    print("\n" + "="*60)
    print("📈 SUNUM İÇİN KARŞILAŞTIRMALI TABLO (NORMAL VS TÜNEL)")
    print("="*60)
    print(f"{'Metrik':<20} | {'Normal Domain':<15} | {'Tünel Domain':<15}")
    print("-" * 60)
    for k in n_feat.keys():
        n_val = f"{n_feat[k]:.3f}" if isinstance(n_feat[k], float) else str(n_feat[k])
        t_val = f"{t_feat[k]:.3f}" if isinstance(t_feat[k], float) else str(t_feat[k])
        print(f"{k:<20} | {n_val:<15} | {t_val:<15}")
    print("="*60 + "\n")

if __name__ == '__main__':
    print_comparative_table()
    # Verbose seviyesi 2 ile daha okunaklı unittest raporları
    unittest.main(verbosity=2)
