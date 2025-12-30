import boto3
from datetime import datetime, timedelta

ec2 = boto3.client('ec2')
cloudwatch = boto3.client('cloudwatch')

instances = ec2.describe_instances()

end_time = datetime.utcnow()
start_time = end_time - timedelta(hours=24)

for reservation in instances["Reservations"]:
    for instance in reservation["Instances"]:
        instance_id = instance["InstanceId"]

        metrics = cloudwatch.get_metric_statistics(
            Namespace = 'AWS/EC2',
            MetricName = 'CPUUtilization',
            Dimensions = [
                {"Name": "InstanceId", "Value": instance_id}
            ],
            StartTime = start_time,
            EndTime = end_time,
            Period = 300,
            Statistics = ['Average']
        )

        datapoints = metrics["Datapoints"]

        if not datapoints:
            print(f"{instance_id}: No data available")
            continue

        avg_cpu = sum(dp['Average'] for dp in datapoints) / len(datapoints)
        print(f"{instance_id}: Average CPU Utilization over last 24 hours: {avg_cpu:.2f}%")

IDLE_THRESHOLD = 5.0

if avg_cpu < IDLE_THRESHOLD:
    print(f"{instance_id} is considered idle.")
else:
    print(f"{instance_id} is active.")