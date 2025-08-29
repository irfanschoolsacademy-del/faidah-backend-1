import random
import string
import time

OTP_STORE = {}

def generate_otp(email):
    otp = ''.join(random.choices(string.digits, k=6))
    OTP_STORE[email] = {"otp": otp, "timestamp": time.time()}
    return otp

def verify_otp(email, otp, expiry=300):
    info = OTP_STORE.get(email)
    if not info or info["otp"] != otp:
        return False
    if time.time() - info["timestamp"] > expiry:
        del OTP_STORE[email]
        return False
    del OTP_STORE[email]
    return True