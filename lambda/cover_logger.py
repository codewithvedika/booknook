"""Optional Day-3 stretch: event-driven Lambda.

Trigger: S3 "ObjectCreated" event on prefix covers/ of your BookNook bucket.
What it does: logs every new cover image (name + size) to CloudWatch Logs.
Runtime: Python 3.12. No extra libraries needed.
Needed permission: the default Lambda execution role (AWSLambdaBasicExecutionRole).
"""
import json
import urllib.parse


def lambda_handler(event, context):
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        size = record["s3"]["object"].get("size", 0)
        print(json.dumps({"event": "new_cover", "bucket": bucket,
                          "key": key, "bytes": size}))
    return {"statusCode": 200}
