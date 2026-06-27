import boto3
import smtplib
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ── YOUR DETAILS — change only these 2 lines ──────────
YOUR_EMAIL   = "jagadeepgopalan@gmail.com"
APP_PASSWORD = "pfcl bhqa iply ofet"
# ──────────────────────────────────────────────────────


# ── Function 1 — Get EC2 data ──────────────────────────
def get_ec2_data():
    print("Fetching EC2 data...")
    ec2 = boto3.client('ec2', region_name='ap-south-1')
    response = ec2.describe_instances()

    report = "EC2 INSTANCES\n"
    report += "=" * 40 + "\n"

    total = 0
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            total += 1
            instance_id   = instance['InstanceId']
            state         = instance['State']['Name']
            instance_type = instance['InstanceType']

            name = "No name"
            for tag in instance.get('Tags', []):
                if tag['Key'] == 'Name':
                    name = tag['Value']

            report += f"Name     : {name}\n"
            report += f"ID       : {instance_id}\n"
            report += f"Type     : {instance_type}\n"
            report += f"State    : {state}\n"
            report += "-" * 40 + "\n"

    if total == 0:
        report += "No EC2 instances found\n"

    report += f"Total EC2 instances: {total}\n"
    return report


# ── Function 2 — Get CloudWatch CPU data ───────────────
def get_cloudwatch_data():
    print("Fetching CloudWatch data...")
    ec2 = boto3.client('ec2', region_name='ap-south-1')
    cw  = boto3.client('cloudwatch', region_name='ap-south-1')

    response = ec2.describe_instances()

    report = "\nCLOUDWATCH CPU METRICS\n"
    report += "=" * 40 + "\n"

    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            instance_id = instance['InstanceId']

            metrics = cw.get_metric_statistics(
                Namespace='AWS/EC2',
                MetricName='CPUUtilization',
                Dimensions=[
                    {'Name': 'InstanceId', 'Value': instance_id}
                ],
                StartTime=datetime.utcnow() - timedelta(hours=1),
                EndTime=datetime.utcnow(),
                Period=3600,
                Statistics=['Average']
            )

            if metrics['Datapoints']:
                cpu = round(metrics['Datapoints'][0]['Average'], 2)
                report += f"Instance : {instance_id}\n"
                report += f"CPU Usage: {cpu}%\n"
            else:
                report += f"Instance : {instance_id}\n"
                report += f"CPU Usage: No data yet\n"

            report += "-" * 40 + "\n"

    if not response['Reservations']:
        report += "No instances to check\n"

    return report


# ── Function 3 — Get EBS data ──────────────────────────
def get_ebs_data():
    print("Fetching EBS data...")
    ec2 = boto3.client('ec2', region_name='ap-south-1')
    response = ec2.describe_volumes()

    report = "\nEBS VOLUMES\n"
    report += "=" * 40 + "\n"

    total = 0
    for volume in response['Volumes']:
        total += 1
        volume_id = volume['VolumeId']
        size      = volume['Size']
        state     = volume['State']
        vol_type  = volume['VolumeType']

        report += f"Volume ID: {volume_id}\n"
        report += f"Size     : {size} GB\n"
        report += f"Type     : {vol_type}\n"
        report += f"State    : {state}\n"
        report += "-" * 40 + "\n"

    if total == 0:
        report += "No EBS volumes found\n"

    report += f"Total EBS volumes: {total}\n"
    return report


# ── Function 4 — Build full report ─────────────────────
def build_report():
    now = datetime.now().strftime("%d %B %Y, %I:%M %p")

    report  = "AWS HEALTH REPORT\n"
    report += f"Generated: {now}\n"
    report += "Region: ap-south-1\n"
    report += "=" * 40 + "\n\n"

    report += get_ec2_data()
    report += get_cloudwatch_data()
    report += get_ebs_data()

    report += "\n" + "=" * 40 + "\n"
    report += "Report complete.\n"

    return report


# ── Function 5 — Send Email ────────────────────────────
def send_email(report):
    msg = MIMEMultipart()
    msg['Subject'] = "AWS Daily Health Report"
    msg['From']    = YOUR_EMAIL
    msg['To']      = YOUR_EMAIL

    msg.attach(MIMEText(report, 'plain'))

    print("Connecting to Gmail...")
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(YOUR_EMAIL, APP_PASSWORD)
        server.send_message(msg)

    print("Email sent successfully!")


# ── Main — run everything ──────────────────────────────
print("Starting AWS Health Report...")
report = build_report()
print(report)
send_email(report)