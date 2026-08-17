# Certificates go here

Place your **wildcard** certificate for `BASE_DOMAIN` here before running
`docker-compose.prod.yml`:

- `fullchain.pem`
- `privkey.pem`

These files are git-ignored — they must never be committed.

## Getting a real wildcard certificate (Let's Encrypt)

A wildcard cert (`*.yourcrm.com`) requires the **DNS-01** challenge — the
HTTP-01 challenge (the simple, automatic kind) cannot issue wildcards.
This means using `certbot` with a DNS plugin for whichever provider hosts
your domain's DNS (Cloudflare, Route53, etc.), for example:

```bash
certbot certonly --dns-cloudflare \
  --dns-cloudflare-credentials ~/.secrets/cloudflare.ini \
  -d yourcrm.com -d '*.yourcrm.com'
```

Then copy the two files it produces here:

```bash
cp /etc/letsencrypt/live/yourcrm.com/fullchain.pem nginx/certs/
cp /etc/letsencrypt/live/yourcrm.com/privkey.pem   nginx/certs/
```

Let's Encrypt certs expire every 90 days — set up `certbot renew` on a
cron/systemd timer, and restart the `nginx` container after renewal so it
picks up the new files (`docker compose -f docker-compose.prod.yml restart nginx`).

## Local testing only

For local verification without a real domain, a self-signed cert works
(browsers will show a warning, which is expected):

```bash
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout nginx/certs/privkey.pem -out nginx/certs/fullchain.pem \
  -subj "/CN=*.localhost" \
  -addext "subjectAltName=DNS:*.localhost,DNS:localhost"
```
