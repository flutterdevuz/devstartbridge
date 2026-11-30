#!/usr/bin/env bash
# ==============================================================================
# DevStartBridge Server Avtomatlashtirilgan O'rnatish Skripti (Ubuntu 22.04 / 24.04)
# ==============================================================================
set -e

echo "=== [1/6] Tizim paketlarini yangilash ==="
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install -y python3 python3-pip python3-venv nginx certbot python3-certbot-nginx git curl

echo "=== [2/6] Virtual Muhit va Kutubxonalarni o'rnatish ==="
APP_DIR="/var/www/devstartbridge-backend"
sudo mkdir -p $APP_DIR /var/log/devstartbridge
sudo chown -R www-data:www-data /var/log/devstartbridge

# Agar loyiha nusxalangan bo'lsa:
cd $APP_DIR
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

echo "=== [3/6] Papka huquqlarini to'g'irlash ==="
sudo chown -R www-data:www-data $APP_DIR
sudo chmod -R 775 $APP_DIR/uploads $APP_DIR/web

echo "=== [4/6] Systemd xizmatini sozlash ==="
sudo cp $APP_DIR/deploy/systemd/devstartbridge.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable devstartbridge
sudo systemctl restart devstartbridge

echo "=== [5/6] Nginx sozlash ==="
sudo cp $APP_DIR/deploy/nginx/devstartbridge.conf /etc/nginx/sites-available/devstartbridge.conf
sudo ln -sf /etc/nginx/sites-available/devstartbridge.conf /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

echo "=== [6/6] SSL Sertifikatini olish (Certbot) ==="
echo "SSL sertifikatini olish uchun quyidagi buyruqni bering:"
echo "sudo certbot --nginx -d devstartbridge.uz -d www.devstartbridge.uz -d api.devstartbridge.uz -d mkmkmkmkmkwoqqpsow.devstartbridge.uz -d manager.devstartbridge.uz -d mentor.devstartbridge.uz"
echo "=== DevStartBridge Muvaffaqiyatli O'rnatildi! ==="
