import math
import csv
import os

def query_length(domain):
    """domain string uzunluğunu döndür"""
    return len(domain)

def subdomain_length(domain):
    """sadece subdomain kısmının uzunluğunu döndür"""
    # Basit bir subdomain uzunluğu hesabı (son 2 parça domain uzantısı sayılır)
    parts = domain.split('.')
    if len(parts) <= 2:
        return 0
    return len(".".join(parts[:-2]))

def shannon_entropy(domain):
    """Shannon entropy formülünü uygula (math.log2 kullan)"""
    if not domain:
        return 0.0
    entropy = 0.0
    length = len(domain)
    char_counts = {}
    for char in domain:
        char_counts[char] = char_counts.get(char, 0) + 1
        
    for count in char_counts.values():
        probability = count / length
        entropy -= probability * math.log2(probability)
    return entropy

def unique_char_ratio(domain):
    """benzersiz karakter / toplam karakter oranı"""
    if not domain:
        return 0.0
    return len(set(domain)) / len(domain)

def digit_ratio(domain):
    """rakam oranı (encode edilmiş veride yüksek olur)"""
    if not domain:
        return 0.0
    digits = sum(c.isdigit() for c in domain)
    return digits / len(domain)

def extract_features(domain):
    """yukarıdaki tüm metrikleri dict olarak döndüren ana fonksiyon"""
    # Temizleme: Domain sonundaki olası noktanın kaldırılması
    domain = domain.rstrip('.')
    return {
        'query_length': query_length(domain),
        'subdomain_length': subdomain_length(domain),
        'shannon_entropy': shannon_entropy(domain),
        'unique_char_ratio': unique_char_ratio(domain),
        'digit_ratio': digit_ratio(domain)
    }

def batch_extract_features(input_csv, output_csv):
    """CSV dosyasındaki tüm kayıtlara feature extraction uygulayan batch fonksiyonu"""
    if not os.path.exists(input_csv):
        print(f"Hata: {input_csv} bulunamadı.")
        return
        
    with open(input_csv, 'r', encoding='utf-8') as infile, open(output_csv, 'w', encoding='utf-8', newline='') as outfile:
        reader = csv.DictReader(infile)
        
        # Orijinal alanlar + çıkarılan özellik alanları
        fieldnames = reader.fieldnames + [
            'query_length', 'subdomain_length', 'shannon_entropy', 
            'unique_char_ratio', 'digit_ratio'
        ]
        
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for row in reader:
            domain = row.get('domain', '')
            features = extract_features(domain)
            row.update(features)
            writer.writerow(row)

if __name__ == "__main__":
    # Test amaçlı manuel çalıştırma
    print("Test: Normal domain özellikleri")
    print(extract_features("www.google.com"))
    
    print("\nTest: Tünel domain özellikleri")
    print(extract_features("m96o8fTy7f79x3pgjWrM4beZEEDIqXvseshDVQjerHLbcjwquTiesCyvB0op.zQMLO0xVDvkAYcyGgQkTT_M.evil-hacker.com"))
    
    # Oluşturulan CSV'leri işleyerek yeni veri setleri yarat
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    normal_input = os.path.join(base_dir, 'data', 'normal_traffic.csv')
    normal_output = os.path.join(base_dir, 'data', 'normal_traffic_features.csv')
    
    tunnel_input = os.path.join(base_dir, 'data', 'tunnel_traffic.csv')
    tunnel_output = os.path.join(base_dir, 'data', 'tunnel_traffic_features.csv')
    
    if os.path.exists(normal_input):
        print(f"\nİşleniyor: {normal_input} -> {normal_output}")
        batch_extract_features(normal_input, normal_output)
        
    if os.path.exists(tunnel_input):
        print(f"İşleniyor: {tunnel_input} -> {tunnel_output}")
        batch_extract_features(tunnel_input, tunnel_output)
