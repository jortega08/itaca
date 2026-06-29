from .base import *  # noqa: F403

DEBUG = False

SECRET_KEY = env("DJANGO_SECRET_KEY")  # noqa: F405
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=[])  # noqa: F405
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])  # noqa: F405
DATABASES = {"default": env.db("DATABASE_URL")}  # noqa: F405

MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")  # noqa: F405

STORAGES["staticfiles"] = {  # noqa: F405
    "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
}


def _optional_env(name, default=None):
    value = env(name, default=default)  # noqa: F405
    if value in ("", "None", "none", "NULL", "null"):
        return None
    return value


USE_S3_MEDIA = env.bool("USE_S3_MEDIA", default=False)  # noqa: F405

if USE_S3_MEDIA:
    if "storages" not in INSTALLED_APPS:  # noqa: F405
        INSTALLED_APPS += ["storages"]  # noqa: F405

    AWS_ACCESS_KEY_ID = env("AWS_ACCESS_KEY_ID")  # noqa: F405
    AWS_SECRET_ACCESS_KEY = env("AWS_SECRET_ACCESS_KEY")  # noqa: F405
    AWS_STORAGE_BUCKET_NAME = env("AWS_STORAGE_BUCKET_NAME")  # noqa: F405
    AWS_S3_REGION_NAME = env("AWS_S3_REGION_NAME", default="auto")  # noqa: F405
    AWS_S3_ENDPOINT_URL = _optional_env("AWS_S3_ENDPOINT_URL")
    AWS_S3_CUSTOM_DOMAIN = _optional_env("AWS_S3_CUSTOM_DOMAIN")
    AWS_QUERYSTRING_AUTH = env.bool("AWS_QUERYSTRING_AUTH", default=False)  # noqa: F405
    AWS_DEFAULT_ACL = _optional_env("AWS_DEFAULT_ACL")
    AWS_S3_FILE_OVERWRITE = env.bool("AWS_S3_FILE_OVERWRITE", default=False)  # noqa: F405

    if AWS_S3_CUSTOM_DOMAIN:
        MEDIA_URL = f"https://{AWS_S3_CUSTOM_DOMAIN}/"  # noqa: F405
    elif AWS_S3_ENDPOINT_URL:
        MEDIA_URL = f"{AWS_S3_ENDPOINT_URL.rstrip('/')}/{AWS_STORAGE_BUCKET_NAME}/"  # noqa: F405

    STORAGES["default"] = {  # noqa: F405
        "BACKEND": "storages.backends.s3boto3.S3Boto3Storage",
    }

SESSION_COOKIE_SECURE = env.bool(  # noqa: F405
    "SESSION_COOKIE_SECURE",
    default=env.bool("DJANGO_SESSION_COOKIE_SECURE", default=True),  # noqa: F405
)
CSRF_COOKIE_SECURE = env.bool(  # noqa: F405
    "CSRF_COOKIE_SECURE",
    default=env.bool("DJANGO_CSRF_COOKIE_SECURE", default=True),  # noqa: F405
)
SECURE_SSL_REDIRECT = env.bool(  # noqa: F405
    "SECURE_SSL_REDIRECT",
    default=env.bool("DJANGO_SECURE_SSL_REDIRECT", default=True),  # noqa: F405
)
SECURE_HSTS_SECONDS = env.int(  # noqa: F405
    "SECURE_HSTS_SECONDS",
    default=env.int("DJANGO_SECURE_HSTS_SECONDS", default=0),  # noqa: F405
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool(  # noqa: F405
    "SECURE_HSTS_INCLUDE_SUBDOMAINS",
    default=env.bool("DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS", default=False),  # noqa: F405
)
SECURE_HSTS_PRELOAD = env.bool(  # noqa: F405
    "SECURE_HSTS_PRELOAD",
    default=env.bool("DJANGO_SECURE_HSTS_PRELOAD", default=False),  # noqa: F405
)

if env.bool("SECURE_PROXY_SSL_HEADER_ENABLED", default=True):  # noqa: F405
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
