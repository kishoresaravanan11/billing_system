import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app import schemas
from app.config import config
import logging

logger = logging.getLogger(__name__)


def generate_invoice_html(bill: schemas.BillResponse, invoice_number: str) -> str:
    """Generate HTML content for invoice email"""
    items_html = ""
    for item in bill.items:
        items_html += f"""
        <tr>
            <td style="border: 1px solid #ddd; padding: 8px;">{item.product_name}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">{item.quantity}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">₹{item.unit_price:.2f}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">{item.tax_percentage}%</td>
            <td style="border: 1px solid #ddd; padding: 8px;">₹{item.tax_amount:.2f}</td>
            <td style="border: 1px solid #ddd; padding: 8px;">₹{item.total_amount:.2f}</td>
        </tr>
        """

    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            .totals {{ margin: 20px 0; }}
            .totals div {{ padding: 5px 0; }}
            .grand-total {{ font-weight: bold; font-size: 18px; border-top: 2px solid #000; padding-top: 10px; margin-top: 10px; }}
        </style>
    </head>
    <body>
        <h2>Invoice #{invoice_number}</h2>
        <p><strong>Customer Email:</strong> {bill.customer_email}</p>

        <h3>Items Purchased</h3>
        <table>
            <thead>
                <tr>
                    <th>Product</th>
                    <th>Quantity</th>
                    <th>Unit Price (₹)</th>
                    <th>Tax %</th>
                    <th>Tax Amount (₹)</th>
                    <th>Total (₹)</th>
                </tr>
            </thead>
            <tbody>
                {items_html}
            </tbody>
        </table>

        <div class="totals">
            <div><strong>Total Price (Without Tax):</strong> ₹{bill.total_price_without_tax:.2f}</div>
            <div><strong>Total Tax Payable:</strong> ₹{bill.total_tax_payable:.2f}</div>
            <div><strong>Net Price (With Tax):</strong> ₹{bill.net_price:.2f}</div>
            <div><strong>Rounded Net Price (Amount Charged):</strong> ₹{bill.rounded_net_price}</div>
            <div class="grand-total">
                <strong>Cash Paid:</strong> ₹{bill.cash_paid:.2f}
            </div>
            <div class="grand-total">
                <strong>Balance Returned:</strong> ₹{bill.balance_payable:.2f}
            </div>
        </div>

        <p>Thank you for your purchase!</p>
    </body>
    </html>
    """
    return html


async def send_invoice_email(
    bill: schemas.BillResponse,
    invoice_number: str
) -> bool:
    """
    Send invoice email to customer asynchronously

    Returns True if successful, False otherwise
    """
    # Check if email is configured
    if not config.smtp_user or not config.smtp_password:
        logger.warning("Email not configured. Skipping email send. Set smtp_user and smtp_password in config file.")
        return False

    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = f"Invoice #{invoice_number} - Your Purchase Receipt"
        message["From"] = config.from_email
        message["To"] = bill.customer_email

        # Generate HTML content
        html_content = generate_invoice_html(bill, invoice_number)
        html_part = MIMEText(html_content, "html")
        message.attach(html_part)

        # Send email
        with smtplib.SMTP(config.smtp_host, config.smtp_port) as server:
            server.starttls()
            server.login(config.smtp_user, config.smtp_password)
            server.send_message(message)

        logger.info(f"Invoice email sent successfully to {bill.customer_email}")
        return True

    except Exception as e:
        logger.error(f"Failed to send invoice email: {str(e)}")
        return False
