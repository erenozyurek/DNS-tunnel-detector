import csv
import time
import random
import string
import os
import base64

# Base domains for normal traffic
NORMAL_DOMAINS = [
    "google.com", "youtube.com", "facebook.com", "amazon.com", 
    "wikipedia.org", "twitter.com", "instagram.com", "linkedin.com", 
    "github.com", "netflix.com", "microsoft.com", "apple.com",
    "stackoverflow.com", "reddit.com", "yahoo.com"
]

# Normal subdomains commonly prepended
COMMON_SUBDOMAINS = ["www", "mail", "api", "smtp", "blog", "app", "dev", "cdn"]

# Base domain for tunnel traffic attacks
TUNNEL_DOMAIN_SUFFIX = "evil-hacker.com"
QUERY_TYPES = ["A", "AAAA", "TXT", "CNAME", "MX"]

def generate_normal_domain():
    base_domain = random.choice(NORMAL_DOMAINS)
    if random.random() < 0.6:  # 60% chance to have a common subdomain
        subdomain = random.choice(COMMON_SUBDOMAINS)
        return f"{subdomain}.{base_domain}"
    return base_domain

def generate_tunnel_domain():
    # Tunnel payload is usually base64 encoded chunks
    length = random.randint(20, 80) # Random length byte payload
    random_bytes = os.urandom(length)
    # Use urlsafe base64 to avoid characters not allowed in domain names (like / and +)
    encoded = base64.urlsafe_b64encode(random_bytes).decode('utf-8').rstrip('=')
    
    # Domains can only have max 63 characters per label
    chunks = [encoded[i:i+60] for i in range(0, len(encoded), 60)]
    subdomain = ".".join(chunks)
    
    return f"{subdomain}.{TUNNEL_DOMAIN_SUFFIX}"

def generate_traffic(num_records, is_tunnel=False):
    records = []
    # Start timestamp around current time
    current_time = time.time() - (num_records * 2)
    
    for _ in range(num_records):
        timestamp = int(current_time)
        domain = generate_tunnel_domain() if is_tunnel else generate_normal_domain()
        
        # Tunnels typically prefer TXT, CNAME or A types
        if is_tunnel:
            query_type = random.choices(["A", "TXT", "CNAME"], weights=[0.4, 0.5, 0.1])[0]
        else:
            query_type = random.choices(QUERY_TYPES, weights=[0.5, 0.2, 0.1, 0.1, 0.1])[0]
            
        records.append({
            "timestamp": timestamp,
            "domain": domain,
            "query_type": query_type
        })
        
        # Advance time slightly (simulate rapid requests for tunnel, slower for normal)
        if is_tunnel:
            current_time += random.uniform(0.1, 0.5)
        else:
            current_time += random.uniform(0.5, 5.0)
            
    return records

def save_to_csv(filepath, records):
    # Ensure directory exists
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=["timestamp", "domain", "query_type"])
        writer.writeheader()
        writer.writerows(records)

def main():
    print("Generating normal traffic...")
    normal_traffic = generate_traffic(2000, is_tunnel=False)
    
    print("Generating tunnel traffic...")
    tunnel_traffic = generate_traffic(500, is_tunnel=True)
    
    # Define file paths based on standard structure
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    normal_filepath = os.path.join(base_dir, "data", "normal_traffic.csv")
    tunnel_filepath = os.path.join(base_dir, "data", "tunnel_traffic.csv")
    
    save_to_csv(normal_filepath, normal_traffic)
    save_to_csv(tunnel_filepath, tunnel_traffic)
    
    print(f"Normal traffic saved to {normal_filepath} ({len(normal_traffic)} records).")
    print(f"Tunnel traffic saved to {tunnel_filepath} ({len(tunnel_traffic)} records).")

if __name__ == "__main__":
    main()
