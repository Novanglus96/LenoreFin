# Configuration

All configuration is done via environment variables in your `.env` file. The table below covers every supported variable.

## Django / Security

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | Yes | — | Django secret key. Use a long random string in production. |
| `DEBUG` | Yes | `0` | Set to `1` to enable Django debug mode. **Never use `1` in production.** |
| `DJANGO_ALLOWED_HOSTS` | Yes | — | Space-separated list of hostnames Django will serve (e.g. `localhost myserver.local`). |
| `CSRF_TRUSTED_ORIGINS` | Yes | — | Comma-separated list of origins trusted for CSRF (e.g. `https://finance.example.com`). |

## Database

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SQL_ENGINE` | Yes | — | Database backend. Use `django.db.backends.postgresql`. |
| `SQL_DATABASE` | Yes | — | PostgreSQL database name. |
| `SQL_USER` | Yes | — | PostgreSQL username. |
| `SQL_PASSWORD` | Yes | — | PostgreSQL password. |
| `SQL_HOST` | Yes | — | PostgreSQL hostname. Use `db` when running with the included Compose file. |
| `SQL_PORT` | Yes | `5432` | PostgreSQL port. |
| `DATABASE` | Yes | — | Set to `postgres`. Used by the startup script to wait for the database. |

## Superuser Bootstrap

These variables create the initial admin user on first startup. They are only used if no superuser exists yet.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DJANGO_SUPERUSER_USERNAME` | Yes | — | Admin username. |
| `DJANGO_SUPERUSER_EMAIL` | Yes | — | Admin email. |
| `DJANGO_SUPERUSER_PASSWORD` | Yes | — | Admin password. Change this immediately after first login. |

## Application

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `VITE_API_KEY` | Yes | — | API key embedded into the frontend at build time. Must match the key you create in the admin panel under **Auth → API Keys**. |
| `TIMEZONE` | No | `UTC` | Server timezone (e.g. `America/New_York`). Affects scheduled tasks and date display. |

## Instance Identity

Running more than one LenoreFin (one per family member, say)? Give each deployment a name and colour so you can tell at a glance which one you are on. The name shows as a coloured chip on the login card and in the top bar, the bar gets a stripe in that colour, and the browser tab reads `<name> · LenoreFin`. Leave `INSTANCE_NAME` unset and nothing changes.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `INSTANCE_NAME` | No | — | Short label for this deployment, e.g. `Mom` or `John & Danielle`. Capped at 40 characters. |
| `INSTANCE_COLOR` | No | `#06966A` | Hex colour (`#RGB` or `#RRGGBB`) for the chip and stripe. Anything else falls back to the default. |

These are read from the backend environment at request time, not from the database, so restoring one instance's backup into another does not carry its name across. Restart the backend after changing them; no frontend rebuild is needed.

## Push Notifications

Browser Web Push is opt-in. Leave these unset to disable push entirely.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `VAPID_PRIVATE_KEY` | No | — | VAPID private key (URL-safe base64, no padding). Required to send push notifications. |
| `VAPID_PUBLIC_KEY` | No | — | VAPID public key served to browsers at subscription time. |
| `VAPID_EMAIL` | No | `admin@example.com` | Contact email included in the VAPID `sub` claim. |

**Generating VAPID keys:**

```bash
python -c "
from py_vapid import Vapid
from cryptography.hazmat.primitives import serialization
import base64
v = Vapid()
v.generate_keys()
priv = base64.urlsafe_b64encode(v.private_key.private_bytes(
    serialization.Encoding.DER,
    serialization.PrivateFormat.PKCS8,
    serialization.NoEncryption()
)).rstrip(b'=').decode()
pub = base64.urlsafe_b64encode(v.private_key.public_key().public_bytes(
    serialization.Encoding.X962,
    serialization.PublicFormat.UncompressedPoint
)).rstrip(b'=').decode()
print('VAPID_PRIVATE_KEY=' + priv)
print('VAPID_PUBLIC_KEY=' + pub)
"
```

## Networking

The app listens on port `80` inside the container. Map it to any host port you like:

```yaml
ports:
  - "8080:80"   # host:container
```

To serve behind a reverse proxy (e.g. Nginx Proxy Manager, Traefik, Caddy), point the proxy to the container on port `80` and make sure `DJANGO_ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` include the public hostname.

## Volumes

| Volume | Purpose |
|--------|---------|
| `lenorefin_postgres` | PostgreSQL data |
| `lenorefin_static` | Django static files (CSS, JS) |
| `lenorefin_media` | User-uploaded files (attachments, exports) |
| `lenorefin_bkp` | Backup archives |

Back up `lenorefin_postgres` and `lenorefin_media` regularly to protect your financial data.
