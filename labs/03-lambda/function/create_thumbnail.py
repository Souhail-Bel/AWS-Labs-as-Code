import boto3
import io
import urllib.parse
from PIL import Image

s3 = boto3.client('s3')
THUMB_SIZE = (128, 128)

def handler(event, context):
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']

        key = urllib.parse.unquote_plus(record['s3']['object']['key'])
        body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()

        with Image.open(io.BytesIO(body)) as image:
            image_format = image.format
            image.thumbnail(THUMB_SIZE)
            out = io.BytesIO()
            image.save(out, format=image_format)

        s3.put_object(Bucket=f"{bucket}-resized", Key=key, Body=out.getvalue())
        print(f"resized s3://{bucket}/{key} -> {image.size}")

