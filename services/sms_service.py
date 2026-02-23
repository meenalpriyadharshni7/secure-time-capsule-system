from twilio.rest import Client
from core.config import settings


def send_sms(to_phone: str, message: str):

    if not settings.TWILIO_ACCOUNT_SID:
        print("Twilio not configured.")
        return

    try:
        client = Client(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_AUTH_TOKEN
        )

        client.messages.create(
            body=message,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=to_phone
        )

        print(f"SMS successfully sent to {to_phone}")

    except Exception as e:
        print("Twilio SMS error:", str(e))