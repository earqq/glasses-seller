"""Sets required Settings env vars before any test module imports app.core.config.

Must run at module import time (not inside a fixture) so os.environ has these
values before app.core.config's module-level `settings = Settings()` singleton
is constructed by any test module's import chain.
"""

import os

os.environ.setdefault("ANTHROPIC_API_KEY", "test-anthropic-key")
os.environ.setdefault("MONGODB_URI", "mongodb://localhost:27017")
os.environ.setdefault("MONGODB_DB_NAME", "test-db")
os.environ.setdefault("WHATSAPP_ACCESS_TOKEN", "test-whatsapp-token")
os.environ.setdefault("WHATSAPP_PHONE_NUMBER_ID", "test-whatsapp-phone-number-id")
os.environ.setdefault("WHATSAPP_APP_SECRET", "test-whatsapp-app-secret")
os.environ.setdefault("WHATSAPP_VERIFY_TOKEN", "test-whatsapp-verify-token")
