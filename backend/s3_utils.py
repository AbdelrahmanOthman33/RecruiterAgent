import boto3
import os
import logging
from log_config import configure_logging
from botocore.exceptions import NoCredentialsError

configure_logging()
logger = logging.getLogger(__name__)

def is_s3_enabled():
    """Check if S3 is properly configured with required environment variables."""
    required_vars = ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION", "S3_BUCKET"]
    return all(os.getenv(var) for var in required_vars)

def get_s3_client():
    """Initializes and returns a Boto3 S3 client."""
    return boto3.client(
        "s3",
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        region_name=os.getenv("AWS_REGION"),
    )

def upload_file_to_s3(file_path: str, bucket_name: str, object_name: str = None) -> str:
    """
    Upload a file to an S3 bucket.

    :param file_path: Path to the file to upload.
    :param bucket_name: Name of the S3 bucket.
    :param object_name: S3 object name. If not specified, the file name is used.
    :return: The S3 URL of the uploaded file, or an empty string if the upload fails.
    """
    if object_name is None:
        object_name = os.path.basename(file_path)

    s3_client = get_s3_client()
    try:
        s3_client.upload_file(file_path, bucket_name, object_name)
        s3_url = f"https://{bucket_name}.s3.amazonaws.com/{object_name}"
        return s3_url
    except NoCredentialsError:
        logger.error("Credentials not available")
        return ""
    except Exception as e:
        logger.error("Error uploading to S3: %s", e)
        return ""
