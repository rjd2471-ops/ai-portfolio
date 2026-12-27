from core.config import get_settings

APP_NAME, APP_ENV, DATABASE_URL = get_settings()

print(APP_NAME)
print(APP_ENV)
print("Database URL loaded:", bool(DATABASE_URL))
