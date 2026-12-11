import os
from pathlib import Path
from flask import Flask,render_template,request,redirect,url_for,flash,send_from_directory,Response
from werkzeug.utils import secure_filename
BASE=Path(__file__).parent;LOCAL=BASE/'local_uploads';LOCAL.mkdir(exist_ok=True)
ALLOWED={'pdf','png','jpg','jpeg','txt','csv','docx'}
app=Flask(__name__);app.secret_key=os.getenv('FLASK_SECRET_KEY','change-me-for-local-demo')
MODE=os.getenv('STORAGE_MODE','local').lower();BUCKET=os.getenv('S3_BUCKET','');REGION=os.getenv('AWS_REGION','ap-south-1')
def client():
 import boto3
 return boto3.client('s3',region_name=REGION)
def safe_file(f):return '.' in f and f.rsplit('.',1)[1].lower() in ALLOWED
@app.get('/')
def home():
 try:
  if MODE=='s3':
   if not BUCKET:raise RuntimeError('Set S3_BUCKET environment variable.')
   data=client().list_objects_v2(Bucket=BUCKET).get('Contents',[])
   files=[{'name':x['Key'],'size':x['Size']} for x in data]
  else:files=[{'name':p.name,'size':p.stat().st_size} for p in LOCAL.iterdir() if p.is_file()]
 except Exception as e:flash('Could not list files: '+str(e),'error');files=[]
 return render_template('index.html',files=files,mode='Amazon S3' if MODE=='s3' else 'Local demo')
@app.post('/upload')
def upload():
 f=request.files.get('file')
 if not f or not f.filename:flash('Choose a file.','error');return redirect(url_for('home'))
 name=secure_filename(f.filename)
 if not name or not safe_file(name):flash('Unsupported file type.','error');return redirect(url_for('home'))
 try:
  if MODE=='s3':
   if not BUCKET:raise RuntimeError('Set S3_BUCKET.')
   client().upload_fileobj(f,BUCKET,name)
  else:f.save(LOCAL/name)
  flash('Uploaded '+name,'success')
 except Exception as e:flash('Upload failed: '+str(e),'error')
 return redirect(url_for('home'))
@app.get('/download/<path:name>')
def download(name):
 name=secure_filename(name)
 if MODE=='s3':
  try:
   obj=client().get_object(Bucket=BUCKET,Key=name)
   return Response(obj['Body'].read(),headers={'Content-Disposition':f'attachment; filename="{name}"'})
  except Exception as e:flash('Download failed: '+str(e),'error');return redirect(url_for('home'))
 return send_from_directory(LOCAL,name,as_attachment=True)
@app.post('/delete/<path:name>')
def delete(name):
 name=secure_filename(name)
 try:
  if MODE=='s3':client().delete_object(Bucket=BUCKET,Key=name)
  else:(LOCAL/name).unlink(missing_ok=True)
  flash('Deleted '+name,'success')
 except Exception as e:flash('Delete failed: '+str(e),'error')
 return redirect(url_for('home'))
if __name__=='__main__':app.run(debug=True)
