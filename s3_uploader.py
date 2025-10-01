import os
import boto3
import logging
from botocore.exceptions import ClientError, NoCredentialsError
from tqdm import tqdm

# AWS credentials should be set via environment variables or AWS CLI
# os.environ["AWS_ACCESS_KEY_ID"] = "your-access-key"
# os.environ["AWS_SECRET_ACCESS_KEY"] = "your-secret-key"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class S3Manager:
    def __init__(self, bucket_name="emailsconfigs"):
        self.bucket_name = bucket_name
        try:
            self.s3_client = boto3.client('s3')
            self.s3_resource = boto3.resource('s3')
            logger.info("S3 client initialized successfully")
        except NoCredentialsError:
            logger.error("AWS credentials not found")
            raise
        except Exception as e:
            logger.error(f"Error initializing S3 client: {e}")
            raise

    def list_files(self, prefix=""):
        """List files in the S3 bucket with optional prefix"""
        try:
            response = self.s3_client.list_objects_v2(Bucket=self.bucket_name, Prefix=prefix)
            files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    files.append(obj['Key'])
            return files
        except ClientError as e:
            logger.error(f"Error listing files: {e}")
            return []

    def delete_files(self, file_keys):
        """Delete multiple files from S3"""
        if not file_keys:
            logger.info("No files to delete")
            return
        
        try:
            # Delete files in batches of 1000 (S3 limit)
            for i in range(0, len(file_keys), 1000):
                batch = file_keys[i:i+1000]
                delete_objects = {'Objects': [{'Key': key} for key in batch]}
                
                response = self.s3_client.delete_objects(
                    Bucket=self.bucket_name,
                    Delete=delete_objects
                )
                
                deleted = response.get('Deleted', [])
                errors = response.get('Errors', [])
                
                logger.info(f"Deleted {len(deleted)} files in batch {i//1000 + 1}")
                if errors:
                    logger.error(f"Errors deleting files: {errors}")
                    
        except ClientError as e:
            logger.error(f"Error deleting files: {e}")
            raise

    def upload_file(self, local_file_path, s3_key, chunk_size=8*1024*1024):
        """Upload a file to S3 with progress bar and chunked upload for large files"""
        try:
            file_size = os.path.getsize(local_file_path)
            logger.info(f"Uploading {local_file_path} to s3://{self.bucket_name}/{s3_key}")
            logger.info(f"File size: {file_size / (1024*1024):.2f} MB")
            
            # Use multipart upload for large files
            if file_size > chunk_size:
                self._multipart_upload(local_file_path, s3_key, chunk_size)
            else:
                self.s3_client.upload_file(local_file_path, self.bucket_name, s3_key)
                
            logger.info(f"Successfully uploaded {s3_key}")
            
        except FileNotFoundError:
            logger.error(f"Local file not found: {local_file_path}")
            raise
        except ClientError as e:
            logger.error(f"Error uploading file: {e}")
            raise

    def _multipart_upload(self, local_file_path, s3_key, chunk_size):
        """Perform multipart upload for large files"""
        try:
            # Create multipart upload
            response = self.s3_client.create_multipart_upload(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            upload_id = response['UploadId']
            
            parts = []
            part_number = 1
            
            with open(local_file_path, 'rb') as file:
                while True:
                    chunk = file.read(chunk_size)
                    if not chunk:
                        break
                    
                    # Upload part
                    response = self.s3_client.upload_part(
                        Bucket=self.bucket_name,
                        Key=s3_key,
                        PartNumber=part_number,
                        UploadId=upload_id,
                        Body=chunk
                    )
                    
                    parts.append({
                        'ETag': response['ETag'],
                        'PartNumber': part_number
                    })
                    
                    part_number += 1
                    logger.info(f"Uploaded part {part_number - 1}")
            
            # Complete multipart upload
            self.s3_client.complete_multipart_upload(
                Bucket=self.bucket_name,
                Key=s3_key,
                UploadId=upload_id,
                MultipartUpload={'Parts': parts}
            )
            
        except Exception as e:
            # Abort multipart upload on error
            try:
                self.s3_client.abort_multipart_upload(
                    Bucket=self.bucket_name,
                    Key=s3_key,
                    UploadId=upload_id
                )
            except:
                pass
            logger.error(f"Error in multipart upload: {e}")
            raise

def main():
    # S3 bucket configuration
    bucket_name = "emailsconfigs"
    
    try:
        s3_manager = S3Manager(bucket_name)
        
        # Step 1: List and remove existing files
        logger.info("Listing existing files in S3...")
        existing_files = s3_manager.list_files()
        
        # Filter for files we want to remove (valid and train files)
        files_to_remove = []
        for file in existing_files:
            if any(keyword in file.lower() for keyword in ['valid', 'train']):
                files_to_remove.append(file)
        
        if files_to_remove:
            logger.info(f"Found {len(files_to_remove)} files to remove:")
            for file in files_to_remove:
                logger.info(f"  - {file}")
            
            confirm = input("Do you want to delete these files? (y/N): ")
            if confirm.lower() == 'y':
                s3_manager.delete_files(files_to_remove)
                logger.info("Files deleted successfully")
            else:
                logger.info("Deletion cancelled")
        else:
            logger.info("No existing valid/train files found to remove")
        
        # Step 2: Upload new files
        logger.info("Uploading new files...")
        
        # Upload train_mime.jsonl
        if os.path.exists("train_mime.jsonl"):
            s3_manager.upload_file("train_mime.jsonl", "train_mime.jsonl")
        else:
            logger.warning("train_mime.jsonl not found")
        
        # Upload valid_mime.jsonl
        if os.path.exists("valid_mime.jsonl"):
            s3_manager.upload_file("valid_mime.jsonl", "valid_mime.jsonl")
        else:
            logger.warning("valid_mime.jsonl not found")
        
        logger.info("Upload process completed!")
        
    except Exception as e:
        logger.error(f"Error in main process: {e}")
        raise

if __name__ == "__main__":
    main()
