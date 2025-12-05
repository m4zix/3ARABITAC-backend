from datetime import datetime


def send_welcome_email(to_email: str, user_name: str, send_email):
    year = datetime.utcnow().year

    html_message = f"""
<!DOCTYPE html>
<html lang="en" style="font-family: Arial, sans-serif;">
  <body style="background-color:#f5f7fa; padding:20px;">
    <div style="max-width:600px; margin:auto; background:white; padding:25px; border-radius:10px;">

      <!-- Logo Section -->
      <div style="text-align:center; margin-bottom:20px;">
        <img src="https://i.ibb.co/mrBmYZHD/32257f42c0936abc4d525e9ff80786cdb4f27ca0.png" alt="3ARABITAC Logo" style="width:120px; margin-bottom:10px;" />
        <h1 style="color:#d62828; margin:0; font-size:32px; letter-spacing:1px;">
          3ARABITAC
        </h1>
        <p style="color:#555; margin-top:5px; font-size:14px;">
          Your Trusted Car Rental Service
        </p>
      </div>

      <h2 style="color:#333;">Welcome to 
        <span style="color:#d62828;">3ARABITAC</span>!
      </h2>

      <p style="color:#444; line-height:1.6;">
        Hello <strong>{user_name}</strong>,
      </p>

      <p style="color:#444; line-height:1.6;">
        We're excited to have you join 
        <strong style="color:#d62828;">3ARABITAC</strong>!
        Your account has been successfully created.<br><br>
        You can now browse cars, create reservations, and manage your rentals easily.
      </p>

      <p style="color:#444; line-height:1.6;">
        If you have any questions, feel free to reply to this email — we're always here to help.
      </p>

      <hr style="border:none; border-top:1px solid #ddd; margin:30px 0;">

      <p style="color:#999; font-size:12px; text-align:center;">
        © {year} <span style="color:#d62828;">3ARABITAC</span>. All rights reserved.
      </p>

    </div>
  </body>
</html>
"""

    send_email(
        to_email=to_email,
        subject="Welcome to 3ARABITAC!",
        message=html_message,
    )


def send_otp_email(to_email: str, user_name: str, send_email, otp):
    year = datetime.utcnow().year

    message = f"""
<!DOCTYPE html>
<html lang="en" style="font-family: Arial, sans-serif;">
  <body style="background-color:#f5f7fa; padding:20px;">
    <div style="max-width:600px; margin:auto; background:white; padding:25px; border-radius:10px;">

      <!-- Logo Section -->
      <div style="text-align:center; margin-bottom:20px;">
        <img src="https://i.ibb.co/mrBmYZHD/32257f42c0936abc4d525e9ff80786cdb4f27ca0.png" alt="3ARABITAC Logo" style="width:120px; margin-bottom:10px;" />
        <h1 style="color:#d62828; margin:0; font-size:32px; letter-spacing:1px;">
          3ARABITAC
        </h1>
        <p style="color:#555; margin-top:5px; font-size:14px;">
          Your Trusted Car Rental Service
        </p>
      </div>

      <h2 style="color:#333;">Password Reset Request</h2>

      <p style="color:#444; line-height:1.6;">
        Hello,<br><br>
        We received a request to reset your password for your 
        <strong style="color:#d62828;">3ARABITAC</strong> account.
      </p>

      <p style="color:#444; font-size:16px;">
        Your One-Time Password (OTP) is:
      </p>

      <h1 style="color:#1e73be; text-align:center; letter-spacing:3px; font-size:28px;">
        {otp}
      </h1>

      <p style="color:#444; line-height:1.6;">
        This code is valid for <strong>5 minutes</strong>.<br>
        If you did not request this, please ignore this email.
      </p>

      <hr style="border:none; border-top:1px solid #ddd; margin:30px 0;">

      <p style="color:#999; font-size:12px; text-align:center;">
        © {year} <span style="color:#d62828;">3ARABITAC</span> — Secure Password Reset System
      </p>

    </div>
  </body>
</html>
"""

    # send_email(to_email=email, subject="Your OTP Code", message=message,)
    send_email(
        to_email,
        user_name,
        message,
    )
