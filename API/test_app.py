import os

os.environ["TABLE_NAME"] = "test_files"
os.environ["BUCKET_NAME"] = "test_bucket"
os.environ["AWS_DEFAULT_REGION"] = "eu-north-1"
os.environ["AWS_EC2_METADATA_DISABLED"] = "true"
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"

from app import app


def test_upload_requires_filename():
    client = app.test_client()

    response = client.post("/upload", json={})

    assert response.status_code == 400


def test_unknown_route():
    client = app.test_client()

    response = client.get("/unknown")

    assert response.status_code == 404
