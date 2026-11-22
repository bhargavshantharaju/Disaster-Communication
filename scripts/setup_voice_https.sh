#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AP_IP="${AP_IP:-192.168.50.1}"
CERT_DIR=/etc/nexalert/certs
sudo apt-get update
sudo apt-get install -y nginx openssl
sudo mkdir -p "$CERT_DIR" "$ROOT/backend/static"
if [[ ! -f "$CERT_DIR/ca.key" ]]; then
  sudo openssl genrsa -out "$CERT_DIR/ca.key" 4096
  sudo openssl req -x509 -new -nodes -key "$CERT_DIR/ca.key" -sha256 -days 3650 -subj '/CN=NexAlert Local CA' -out "$CERT_DIR/ca.crt"
fi
sudo openssl genrsa -out "$CERT_DIR/server.key" 2048
sudo openssl req -new -key "$CERT_DIR/server.key" -subj "/CN=$AP_IP" -out "$CERT_DIR/server.csr"
printf 'subjectAltName=IP:%s\nextendedKeyUsage=serverAuth\nkeyUsage=digitalSignature,keyEncipherment\n' "$AP_IP" | sudo tee "$CERT_DIR/server.ext" >/dev/null
sudo openssl x509 -req -in "$CERT_DIR/server.csr" -CA "$CERT_DIR/ca.crt" -CAkey "$CERT_DIR/ca.key" -CAcreateserial -out "$CERT_DIR/server.crt" -days 825 -sha256 -extfile "$CERT_DIR/server.ext"
sudo cp "$CERT_DIR/ca.crt" "$ROOT/backend/static/nexalert-local-ca.crt"
sudo chown "$(id -u):$(id -g)" "$ROOT/backend/static/nexalert-local-ca.crt"
sudo tee /etc/nginx/sites-available/nexalert-https >/dev/null <<EOF
server {
 listen 5443 ssl;
 server_name $AP_IP;
 ssl_certificate $CERT_DIR/server.crt;
 ssl_certificate_key $CERT_DIR/server.key;
 ssl_protocols TLSv1.2 TLSv1.3;
 location / {
  proxy_pass http://127.0.0.1:5000;
  proxy_http_version 1.1;
  proxy_set_header Host \$host;
  proxy_set_header X-Real-IP \$remote_addr;
  proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
  proxy_set_header X-Forwarded-Proto https;
  proxy_set_header Upgrade \$http_upgrade;
  proxy_set_header Connection "upgrade";
  proxy_read_timeout 3600s;
 }
}
EOF
sudo ln -sf /etc/nginx/sites-available/nexalert-https /etc/nginx/sites-enabled/nexalert-https
sudo nginx -t
sudo systemctl restart nginx
printf '\nHTTPS proxy ready: https://%s:5443\nCA certificate for Android trust installation: http://%s:5000/static/nexalert-local-ca.crt\n' "$AP_IP" "$AP_IP"
