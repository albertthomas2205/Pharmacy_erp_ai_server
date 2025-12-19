DATABASE_URL = "postgresql+psycopg2://pharmacy_user:pharmacy123@localhost:5432/pharmacyerp"

ASYNC_DATABASE_URL = DATABASE_URL.replace("psycopg2", "asyncpg")

REDIS_URL = "redis://localhost:6379/0"
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL
