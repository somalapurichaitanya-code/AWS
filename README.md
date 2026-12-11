# CloudBox — Cloud File Storage

## Local demo
Install Python 3.9+, then run:
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. Local mode stores files in `local_uploads/`.

## Connect AWS S3
1. Create a private S3 bucket.
2. Create an IAM role/user with least-privilege access: `s3:ListBucket` on the bucket and `s3:PutObject`, `s3:GetObject`, `s3:DeleteObject` on its objects.
3. Configure credentials with an IAM role (recommended on EC2) or AWS CLI profile. Never hardcode keys.
4. Set environment variables: `STORAGE_MODE=s3`, `AWS_REGION`, `S3_BUCKET`, and `FLASK_SECRET_KEY` (copy values from `.env.example`). The app reads environment variables from the shell; if using a `.env` file, add `from dotenv import load_dotenv; load_dotenv()` and install `python-dotenv`.
5. Run `python app.py`.

## Security
Educational starter only. Before production add authentication/authorization, CSRF protection, upload size limits, malware scanning, audit logs, HTTPS and a production WSGI server. Keep the bucket private. Never commit credentials or `.env`.
