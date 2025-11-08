Backend README
- This Flask backend provides endpoints described in README.md
- Configure environment variables:
  - TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER (optional, for real SMS)
  - SECRET_KEY for JWT auth
- Run: python app.py

APScheduler is added. Run `python app.py` and the background scheduler will start automatically.
