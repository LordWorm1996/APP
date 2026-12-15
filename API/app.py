import json
import os
import uuid

import boto3
from botocore.config import Config

region = os.environ.get("AWS_REGION", "eu-north-1")
bucket = os.environ["BUCKET_NAME"]
table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
s3 = boto3.client(
    "s3",
    region_name=region,
    endpoint_url=f"https://s3.{region}.amazonaws.com",
    config=Config(signature_version="s3v4"),
)


def reply(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def upload(event):
    try:
        data = json.loads(event.get("body") or "{}")
    except ValueError:
        data = {}

    if not isinstance(data, dict):
        data = {}
    filename = str(data.get("filename", "")).strip()
    if not filename:
        return reply(400, {"error": "Filename required"})

    file_id = str(uuid.uuid4())
    key = f"{file_id}/{filename}"
    url = s3.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": bucket,
            "Key": key,
            "ContentType": data.get("content_type", "application/octet-stream"),
        },
        ExpiresIn=900,
    )
    table.put_item(Item={
        "file_id": file_id,
        "filename": filename,
        "description": data.get("description", ""),
        "s3_key": key,
    })
    return reply(200, {"file_id": file_id, "upload_url": url})


def files():
    result = table.scan()
    items = result.get("Items", [])
    while result.get("LastEvaluatedKey"):
        result = table.scan(ExclusiveStartKey=result["LastEvaluatedKey"])
        items.extend(result.get("Items", []))
    return reply(200, {"files": items})


def download(file_id):
    item = table.get_item(Key={"file_id": file_id}).get("Item")
    if not item:
        return reply(404, {"error": "File not found"})

    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": item["s3_key"]},
        ExpiresIn=900,
    )
    return reply(200, {"download_url": url})


def lambda_handler(event, context):
    method = event["requestContext"]["http"]["method"]
    path = event["rawPath"]

    if method == "OPTIONS":
        return {"statusCode": 204}
    if method == "POST" and path == "/upload":
        return upload(event)
    if method == "GET" and path == "/files":
        return files()
    if method == "GET" and path.startswith("/download/"):
        return download(path.removeprefix("/download/"))
    return reply(404, {"error": "Not found"})
