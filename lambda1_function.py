import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Configuration - Your Gmail credentials
GMAIL_USER = "demo21.company21@gmail.com"
GMAIL_APP_PASSWORD = "YOUR_SECRET_GMAIL_APP_PASSWORD_HERE"
# Standardized CORS headers required for API Gateway Proxy Integration
CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
    'Access-Control-Allow-Methods': 'OPTIONS,POST'
}

def lambda_handler(event, context):
    print("Log: Request Received", json.dumps(event))
    
    # Handle API Gateway proxy integration data parsing
    try:
        body = json.loads(event.get('body', '{}')) if isinstance(event.get('body'), str) else event.get('body', {})
        
        name = body.get('name')
        customer_email = body.get('email')
        phone = body.get('phone')
        subject = body.get('subject')
        message = body.get('message')
        
        if not all([name, customer_email, subject, message]):
            raise ValueError("Missing required fields (name, email, subject, or message)")
            
    except Exception as e:
        print(f"Log: Parsing Failed - {str(e)}")
        return {
            'statusCode': 400,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': f"Invalid request data: {str(e)}"})
        }

    try:
        # Establish connection to Gmail SMTP Server (Port 587 for STARTTLS)
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        
        # --- 1. EMAIL TO COMPANY ---
        company_msg = MIMEMultipart()
        company_msg['From'] = GMAIL_USER
        company_msg['To'] = GMAIL_USER  
        company_msg['Subject'] = f"New Contact Form Submission: {subject}"
        
        company_body = f"""
        You have received a new enquiry from your website contact form:
        
        Name: {name}
        Email: {customer_email}
        Phone: {phone if phone else 'Not provided'}
        Subject: {subject}
        
        Message:
        {message}
        """
        company_msg.attach(MIMEText(company_body, 'plain'))
        server.send_message(company_msg)
        
        # --- 2. CONFIRMATION EMAIL TO CUSTOMER ---
        customer_msg = MIMEMultipart()
        customer_msg['From'] = GMAIL_USER
        customer_msg['To'] = customer_email
        customer_msg['Subject'] = "Thank You for Contacting Us"
        
        customer_body = f"""Hi {name},

Thank you for contacting Demo Company. We have received your enquiry regarding "{subject}" and will respond shortly.

Best regards,
Demo Company Team
"""
        customer_msg.attach(MIMEText(customer_body, 'plain'))
        server.send_message(customer_msg)
        
        # Close SMTP Session safely
        server.quit()
        
        print("Log: Email Sent Successfully")
        return {
            'statusCode': 200,
            'headers': CORS_HEADERS,
            'body': json.dumps({'message': 'Enquiry submitted successfully!'})
        }
        
    except Exception as e:
        print(f"Log: Email Failed - {str(e)}")
        return {
            'statusCode': 500,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': f"Internal Server/SMTP Error: {str(e)}"})
        }