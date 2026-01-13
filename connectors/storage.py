import os
import pandas as pd
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from azure.storage.blob import BlobServiceClient
from azure.core.pipeline.transport import RequestsTransport


def assess_storage(cfg):
    """Assess storage: local CSV/XLS or S3 object metadata or Azure blob listing.

    Expects cfg with 'type' = 'local'|'s3'|'azure' and relevant keys.
    """
    t = cfg.get('type')
    out = {'type': t}
    if t == 's3':
        bucket = cfg.get('s3_bucket')
        key = cfg.get('s3_key')
        region = cfg.get('s3_region') or 'us-east-1'
        ak = cfg.get('aws_access_key')
        sk = cfg.get('aws_secret_key')
        session = boto3.Session(aws_access_key_id=ak, aws_secret_access_key=sk)
        s3 = session.client('s3', region_name=region, verify=False)  # Disable SSL verification for dev
        try:
            objs = []
            total_size = 0
            continuation_token = None
            while True:
                params = {'Bucket': bucket, 'Prefix': key or ''}
                if continuation_token:
                    params['ContinuationToken'] = continuation_token
                resp = s3.list_objects_v2(**params)
                contents = resp.get('Contents', [])
                for o in contents:
                    key_name = o['Key']
                    size = o.get('Size', 0)
                    total_size += size
                    ext = key_name.split('.')[-1].lower() if '.' in key_name else 'unknown'
                    objs.append({
                        'name': key_name,
                        'size': size,
                        'type': ext,
                        'last_modified': str(o.get('LastModified', ''))
                    })
                if not resp.get('IsTruncated'):
                    break
                continuation_token = resp.get('NextContinuationToken')
            out['objects'] = objs
            out['count'] = len(objs)
            out['total_size_gb'] = round(total_size / (1024 ** 3), 2)
            out['truncated'] = False  # Since we paginated all
            out['key_count'] = len(objs)
        except (BotoCoreError, ClientError) as e:
            out['error'] = str(e)
    elif t == 'azure':
        account = cfg.get('azure_account')
        key = cfg.get('azure_key')
        container = cfg.get('azure_container')
        if account and key:
            account_url = f"https://{account}.blob.core.windows.net"
            transport = RequestsTransport(verify=False)  # Disable SSL verification
            blob_service_client = BlobServiceClient(account_url=account_url, credential=key, transport=transport)
            try:
                container_client = blob_service_client.get_container_client(container)
                blobs = container_client.list_blobs()
                objs = [{'name': blob.name, 'size': blob.size} for blob in blobs]
                out['blobs'] = objs
            except Exception as e:
                out['error'] = str(e)
        else:
            out['error'] = 'Missing Azure account or key'
    else:
        # local: scan provided directory for CSV/XLS files
        local_dir = cfg.get('local_dir', '.')
        files = []
        if os.path.exists(local_dir):
            for f in os.listdir(local_dir):
                if f.lower().endswith(('.csv', '.xls', '.xlsx')):
                    filepath = os.path.join(local_dir, f)
                    try:
                        df = pd.read_csv(filepath) if f.lower().endswith('.csv') else pd.read_excel(filepath)
                        files.append({'file': f, 'rows': int(len(df)), 'columns': int(len(df.columns))})
                    except Exception:
                        files.append({'file': f, 'error': 'read_error'})
        out['local_files'] = files

    return out
