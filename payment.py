import stripe
import os
from dotenv import load_dotenv

load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


def create_checkout_session(username):
    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": "usd",
                "product_data": {"name": "10 AI Credits"},
                "unit_amount": 500,
            },
            "quantity": 1,
        }],
        mode="payment",
        success_url="http://localhost:8501/?success=true&session_id={CHECKOUT_SESSION_ID}",
        cancel_url="http://localhost:8501/?canceled=true",
        metadata={"username": username}
    )
    return session.url