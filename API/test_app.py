import json
import os

os.environ["TABLE_NAME"] = "test_files"
os.environ["BUCKET_NAME"] = "test_bucket"
os.environ["AWS_DEFAULT_REGION"] = "eu-north-1"
os.environ["AWS_EC2_METADATA_DISABLED"] = "true"
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"

from app import lambda_handler


def call(method, path, body=None):
    event = {"requestContext": {"http": {"method": method}}, "rawPath": path}
    if body is not None:
        event["body"] = json.dumps(body)
    return lambda_handler(event, None)


def test_upload_requires_filename():
    assert call("POST", "/upload", {})["statusCode"] == 400


def test_unknown_route():
    assert call("GET", "/unknown")["statusCode"] == 404

def test_preflight_succeeds():
    assert call("OPTIONS", "/upload")["statusCode"] == 204
