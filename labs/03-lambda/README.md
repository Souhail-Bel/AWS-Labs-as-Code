# Lab 03: Amazon Lambda

Part of the free [Introduction to AWS Cloud](https://skillbuilder.aws/learning-plan/JE1AJBF5ZP/builder-labs-introduction-to-aws-cloud/955TYR1UFV) learning plan (lab SPL-88).

You build a function that turns every image uploaded to a S3 bucket into a 128px thumbnail in another.

## Starting state

`make start LAB=03-lambda` creates what the lab provides:

- VPC `10.0.0.0/16` with subnet `10.0.1.0/24`
- security group `LambdaSecurityGroup`
- IAM role `lambda-execution-role` which can read/write S3, write logs and attach to a VPC

The function runs inside this VPC.

## What to learn

- A function is: a zip, a handler name, and a role. The handler is `file.function`
- S3 triggers need two settings: permission for S3 to invoke the function and a notifcation on the bucket.
- A function that writes into the bucket it listens to triggers itself, this is why 2 buckets are needed

## Lab steps in boto3

| Lab step | boto3 call |
|---|---|
| Create the buckets | `s3.create_bucket` |
| Upload an image | `s3.put_object` |
| Create the function | `lambda.create_function` with `VpcConfig` |
| Add the S3 trigger | `lambda.add_permission`, `s3.put_bucket_notification_configuration` |
| Test with an S3 event | `lambda.invoke` with a hand-written event |
| Check the thumbnail | `s3.get_object` |
| Monitor tab: logs | `logs.filter_log_events` |
| Monitor tab: metrics | `cloudwatch.get_metric_statistics` |

In this repo we're drawing our own image and building our own zip with the handler in [`function/`](function/create_thumbnail.py) and `uv` bundles Pillow for Lambda's Linux.

## Floci notes

- Note that the first invoke downloads Lambda Python runtime image which can take a bit of time
- Since the functions run in Docker containers, `package.py` picks the matching wheel and CPU architecture
- A function can't reach Floci at `localhost` inside its container, hence we set `LAMBDA_ENDPOINT_URL` in `.env` (check `.env.example`)
- Floci accepts VPC settings, but doesn't route traffic

## Real AWS

- `make start` adds a gateway S3 endpoint to the VPC, needed otherwise a function in a VPC without an internet route won't be able to reach S3
- `make end`, if it fails on subnet/security group, wait a bit before rerunning it. This is because a deleted VPC function can leave its network interface behind for a while