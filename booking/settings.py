from pathlib import Path
import os, ssl
import pymysql
from dotenv import load_dotenv

pymysql.install_as_MySQLdb()
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
env = os.environ.get
DEBUG = env("DEBUG") == "1" and not env("VERCEL")
SECRET_KEY = os.environ["SECRET_KEY"]
ALLOWED_HOSTS = env("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
for key in ("VERCEL_URL", "VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_BRANCH_URL"):
    if env(key):
        ALLOWED_HOSTS.append(env(key))
if env("VERCEL"):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = not DEBUG
INSTALLED_APPS = [
    "django.contrib." + x
    for x in ["admin", "auth", "contenttypes", "sessions", "messages", "staticfiles"]
] + ["booking"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "booking.urls"
TEMPLATES = [
    dict(
        BACKEND="django.template.backends.django.DjangoTemplates",
        DIRS=[BASE_DIR / "public"],
        APP_DIRS=True,
        OPTIONS={
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    )
]
options = {
    "charset": "utf8mb4",
    "connect_timeout": 8,
    "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
}
if env("MYSQL_SSL", "1") == "1":
    options["ssl"] = ssl.create_default_context(cafile=env("MYSQL_CA") or None)
DATABASES = {
    "default": dict(
        ENGINE="django.db.backends.mysql",
        NAME=env("MYSQL_DATABASE", "reserve_go"),
        USER=env("MYSQL_USER", "root"),
        PASSWORD=env("MYSQL_PASSWORD", ""),
        HOST=env("MYSQL_HOST", "127.0.0.1"),
        PORT=env("MYSQL_PORT", "3306"),
        OPTIONS=options,
    )
}
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + name + "Validator"}
    for name in (
        "UserAttributeSimilarity",
        "MinimumLength",
        "CommonPassword",
        "NumericPassword",
    )
]
TIME_ZONE = "Asia/Kolkata"
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "public" / "static"
WHITENOISE_ROOT = BASE_DIR / "public"
WHITENOISE_USE_FINDERS = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
