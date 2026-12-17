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

def presign(operation, **params):
    return s3.generate_presigned_url(operation, Params={"Bucket": bucket, **params}, ExpiresIn=900)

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
    content_type = data.get("content_type", "application/octet-stream")
    url = presign("put_object", Key=key, ContentType=content_type)
    table.put_item(Item={
        "file_id": file_id,
        "filename": filename,
        "description": data.get("description", ""),
        "s3_key": key,
    })
    return reply(200, {"file_id": file_id, "upload_url": url})

def files():
    pages = table.meta.client.get_paginator("scan").paginate(TableName=table.name)
    return reply(200, {"files": [item for page in pages for item in page["Items"]]})

def download(file_id):
    item = table.get_item(Key={"file_id": file_id}).get("Item")
    if not item:
        return reply(404, {"error": "File not found"})
    return reply(200, {"download_url": presign("get_object", Key=item["s3_key"])})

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
