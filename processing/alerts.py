import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib
import os
from dotenv import load_dotenv

load_dotenv()

def check_price_drop(df):
    sender = os.getenv("EMAIL_USER")
    password = os.getenv("EMAIL_PASS")
    receiver = os.getenv("REC_USER") # REC_USER

    comparison = df.pivot_table(
        index="name",
        columns="source",
        values="price",
        aggfunc="min"
    ).reset_index()
    
    comparison.rename(columns={
        "Flipkart": "flipkart",
        "Amazon": "amazon",
        "Bookstoscrape": "books"
    }, inplace=True)
    
    for col in ["flipkart", "amazon", "books"]:
        if col not in comparison:
            comparison[col] = None
    
    comparison[["flipkart", "amazon", "books"]] = comparison[
    ["flipkart", "amazon", "books"]
    ].apply(pd.to_numeric, errors="coerce")
    
    comparison["best_price"] = comparison[
        ["flipkart", "amazon", "books"]
    ].min(axis=1)

    comparison["best_price"] = comparison["best_price"].round(2)

    # comparison = comparison.fillna("N/A")

    alert_products = comparison[comparison["best_price"] < 500]

    alert_products = alert_products.fillna("N/A")

    # =========================
    # HTML Email
    # =========================
    html = """
    <h2 style="color:#2E86C1"> Price Comparison Alert </h2>
    <table border="1" style="border-collapse: collapse; width: 100%; font-family: Arial; font-size: 14px;">
        
        <tr styple="background-color:#333;color:white;">
            <th styple="padding:8px;">Product</th>
            <th>Flipkart</th>
            <th>Amazon</th>
            <th>Books</th>
            <th>Best Price</th>
        </tr>
    """

    for _, row in alert_products.iterrows():

        html += f"""
        <tr style="text-align:center;">
            <td style="padding:8px; text-align:left; max-width:300px; word-wrap:break-word;">{row['name'][:80]}</td>
            <td>{row['flipkart']}</td>
            <td>{row['amazon']}</td>
            <td>{row['books']}</td>
            <td style="color:green;"><b>{row['best_price']}</b></td>
        </tr>
        """

    html += "</table>"

    msg = MIMEMultipart()
    msg["Subject"] = "Price Comparison Alert"
    msg["From"] = sender
    msg["To"] = receiver

    msg.attach(MIMEText(html, "html"))

    # =========================
    # Send Email
    # =========================
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender, password)
        server.sendmail(sender, receiver, msg.as_string())

    print("Alert sent successfully!")