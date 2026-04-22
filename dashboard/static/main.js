document.addEventListener('DOMContentLoaded', () => {
    // Socket.IO bağlama
    const socket = io();
    
    // Değişkenler
    const maxTableRows = 50;
    const maxChartPoints = 40;
    
    let normalCounts = new Array(maxChartPoints).fill(0);
    let suspiciousCounts = new Array(maxChartPoints).fill(0);
    let labels = Array.from({length: maxChartPoints}, (_, i) => '');
    
    // DOM Elementleri
    const valTotal = document.getElementById('val-total');
    const valSuspicious = document.getElementById('val-suspicious');
    const valIps = document.getElementById('val-ips');
    const tableBody = document.getElementById('table-body');
    const topIpsList = document.getElementById('top-ips-list');
    
    // Chart Ayarları
    Chart.defaults.color = '#94a3b8';
    const ctx = document.getElementById('trafficChart').getContext('2d');
    const chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Normal Trafik',
                    data: [...normalCounts],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.05)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true,
                    pointRadius: 0
                },
                {
                    label: 'Tünel Anomalisi',
                    data: [...suspiciousCounts],
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 250 // akıcılık
            },
            interaction: {
                mode: 'index',
                intersect: false,
            },
            scales: {
                x: {
                    display: false // x eksenini gizle ki kayan bir akış hissi versin
                },
                y: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)',
                        drawBorder: false,
                    },
                    beginAtZero: true,
                    suggestedMax: 5
                }
            },
            plugins: {
                legend: {
                    position: 'top',
                    align: 'end',
                    labels: {
                        usePointStyle: true,
                        boxWidth: 8
                    }
                }
            }
        }
    });

    // Zamanlayıcı (Grafik kaydırma algoritması)
    let currentNormal = 0;
    let currentSuspicious = 0;
    
    setInterval(() => {
        // Yeni saniyedeki veriyi al grafiğin sonuna ekle
        chart.data.datasets[0].data.push(currentNormal);
        chart.data.datasets[0].data.shift(); // ilk baştakini sil
        
        chart.data.datasets[1].data.push(currentSuspicious);
        chart.data.datasets[1].data.shift();
        
        chart.update();
        
        // Sayacı diğer saniye için sıfırla
        currentNormal = 0;
        currentSuspicious = 0;
        
        // Ara ara istatistikleri sunucudan tazeleyelim (Socket yerine API üzerinden fallback)
        fetchStats();
    }, 1000);

    // Socket Eventleri
    socket.on('connect', () => {
        console.log('Socket.IO bağlantısı kuruldu.');
    });

    socket.on('dns_event', (data) => {
        // Gelen sorguyu sayaca ekle
        if(data.is_tunnel) {
            currentSuspicious++;
        } else {
            currentNormal++;
        }
        
        // Tabloyu güncelle
        appendQueryRow(data);
    });

    function appendQueryRow(data) {
        const tr = document.createElement('tr');
        if(data.is_tunnel) {
            tr.classList.add('row-danger');
        }
        
        const timestamp = new Date(data.timestamp * 1000).toLocaleTimeString('tr-TR');
        const scoreFormatted = data.score.toFixed(4);
        
        const statusHTML = data.is_tunnel 
            ? `<span class="status-badge status-danger">🚨 Riskli</span>`
            : `<span class="status-badge status-normal">✅ Güvenli</span>`;
            
        tr.innerHTML = `
            <td>${timestamp}</td>
            <td style="font-family: 'JetBrains Mono', monospace">${data.ip}</td>
            <td class="col-domain" title="${data.domain}">${data.domain}</td>
            <td class="score-cell">${scoreFormatted}</td>
            <td>${statusHTML}</td>
        `;
        
        tableBody.prepend(tr);
        
        // Fazla uzamasını engelle
        if(tableBody.children.length > maxTableRows) {
            tableBody.lastElementChild.remove();
        }
    }
    
    function fetchStats() {
        fetch('/api/stats')
            .then(res => res.json())
            .then(data => {
                valTotal.innerText = data.total_queries.toLocaleString();
                valSuspicious.innerText = data.suspicious_queries.toLocaleString();
                valIps.innerText = data.active_ip_count.toLocaleString();
                
                // IP listesi güncelleme
                topIpsList.innerHTML = '';
                for (const [ip, count] of Object.entries(data.top_5_suspicious_ips)) {
                    const li = document.createElement('li');
                    li.innerHTML = `<span class="ip-address">${ip}</span> <span class="ip-count">${count} Hit</span>`;
                    topIpsList.appendChild(li);
                }
            })
            .catch(err => console.error("Stats çekilemedi:", err));
    }
    
    // İlk yüklemede API'yi çağır
    fetchStats();
});
