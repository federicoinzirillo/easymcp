# Docker Compose Production Deployment

## 🚀 Quick Start

```bash
# Build e avvia tutti i servizi
docker-compose up -d

# Verifica stato
docker-compose ps

# Logs
docker-compose logs -f mcp-server
```

## 📦 Services

### 1. MCP Server (Port 8000)
- **Transport**: Streamable HTTP
- **Hot Reload**: Abilitato per OpenAPI specs
- **Health Check**: `/health`
- **Metrics**: `/metrics`

### 2. Nginx (Ports 80, 443)
- **Reverse Proxy** con TLS
- **Rate Limiting**: 10 req/s per IP
- **Load Balancing** ready
- **Security Headers**

### 3. Redis (Port 6379) [Optional]
- **Caching** distribuito
- **Persistence** abilitata

### 4. Prometheus (Port 9090) [Optional]
- **Metrics** collection
- **Alerting** configurabile

### 5. Grafana (Port 3000) [Optional]
- **Dashboards** per monitoring
- **Default credentials**: admin/admin

## 🔧 Configuration

### Environment Variables

Crea `.env` file:

```env
# Server
HOST=0.0.0.0
PORT=8000
TRANSPORT=streamable-http
LOG_LEVEL=INFO

# Security
API_KEY=your-secret-api-key

# Redis (optional)
REDIS_URL=redis://redis:6379/0

# Monitoring
ENABLE_METRICS=true
```

### SSL Certificates

```bash
# Self-signed per testing
mkdir -p ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/key.pem -out ssl/cert.pem

# Production: usa Let's Encrypt
# docker run -it --rm -v $(pwd)/ssl:/etc/letsencrypt certbot/certbot certonly
```

## 🎯 Production Best Practices

### 1. Scalability

```yaml
# docker-compose.override.yml per scaling
services:
  mcp-server:
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### 2. Monitoring

```bash
# Prometheus metrics
curl http://localhost:9090/graph

# Grafana dashboards
open http://localhost:3000

# Health check
curl http://localhost:8000/health
```

### 3. Logging

```yaml
# docker-compose.yml - centralized logging
services:
  mcp-server:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### 4. Security

- ✅ TLS/SSL obbligatorio
- ✅ Rate limiting configurato
- ✅ Security headers attivi
- ✅ API key authentication (implementare)
- ✅ Network isolation con bridge
- ✅ Non-root user nel container

### 5. High Availability

```yaml
# docker-compose.ha.yml
services:
  mcp-server:
    deploy:
      replicas: 3
      update_config:
        parallelism: 1
        delay: 10s
      restart_policy:
        condition: on-failure
        max_attempts: 3
```

## 🚦 Deployment Steps

### Development

```bash
# Start solo il server
docker-compose up mcp-server

# Con live reload
docker-compose up mcp-server --build
```

### Staging

```bash
# Start con monitoring
docker-compose --profile monitoring up -d

# Verifica
./scripts/healthcheck.sh
```

### Production

```bash
# Full stack
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Rolling update
docker-compose up -d --no-deps --build mcp-server

# Backup volumes
docker-compose exec redis redis-cli BGSAVE
```

## 📊 Monitoring Endpoints

| Endpoint | Description | Port |
|----------|-------------|------|
| `/health` | Health check | 8000 |
| `/metrics` | Prometheus metrics | 8000 |
| Grafana UI | Dashboards | 3000 |
| Prometheus UI | Metrics explorer | 9090 |
| Nginx status | Server status | 80/443 |

## 🔍 Troubleshooting

### Container non si avvia

```bash
# Check logs
docker-compose logs mcp-server

# Debug mode
docker-compose run --rm mcp-server python -m src.main_http
```

### Performance issues

```bash
# Resource usage
docker stats

# Network latency
docker-compose exec mcp-server ping nginx
```

### SSL issues

```bash
# Test SSL config
openssl s_client -connect localhost:443 -servername localhost

# Verify certificate
openssl x509 -in ssl/cert.pem -text -noout
```

## 🎯 Load Testing

```bash
# Apache Bench
ab -n 1000 -c 10 https://localhost/mcp/

# Hey
hey -n 1000 -c 10 https://localhost/mcp/

# K6 script
k6 run scripts/load-test.js
```

## 🔄 CI/CD Integration

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Build images
        run: docker-compose build
      
      - name: Run tests
        run: docker-compose run --rm mcp-server pytest
      
      - name: Deploy
        run: |
          docker-compose -f docker-compose.yml \
            -f docker-compose.prod.yml up -d
```

## 🎨 Customization

### Add custom OpenAPI specs

```bash
# Volume mount in docker-compose.yml già configurato
cp your-api.yaml openapi_specs/
# Auto-reload attivo! 🔄
```

### Custom nginx config

```bash
# Edit nginx.conf
vim nginx.conf

# Reload
docker-compose exec nginx nginx -s reload
```

## 📈 Scaling

### Horizontal

```bash
# Scale to 5 replicas
docker-compose up -d --scale mcp-server=5

# Nginx fa load balancing automaticamente
```

### Vertical

```yaml
# Aumenta risorse
services:
  mcp-server:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 4G
```

## 🔐 Security Checklist

- [ ] SSL/TLS configurato
- [ ] Rate limiting attivo
- [ ] Security headers configurati
- [ ] API key authentication implementato
- [ ] Network isolation configurata
- [ ] Logs centralizzati
- [ ] Backup automatici
- [ ] Monitoring attivo
- [ ] Health checks funzionanti
- [ ] Firewall rules configurate

## 📚 Additional Resources

- [FastMCP Deployment](https://gofastmcp.com/deployment)
- [Docker Security Best Practices](https://docs.docker.com/develop/security-best-practices/)
- [Nginx Configuration](https://nginx.org/en/docs/)
- [Prometheus Monitoring](https://prometheus.io/docs/)

---

**Production-ready deployment with Docker Compose** 🚀
