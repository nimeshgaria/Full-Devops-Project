Create the Python Virtual Environment

# Inside ~/devops-project
python3 -m venv venv

# Activate it — you'll do this every time you work on the project
source venv/bin/activate

 Install Dependencies
# Install our application dependencies
pip install flask==3.1.0 prometheus-flask-exporter==0.23.1 python-dotenv==1.0.1 gunicorn==23.0.0

# Install test dependencies
pip install pytest==8.3.4 pytest-cov==6.0.0 requests==2.32.3

# Freeze exact versions to a file — this is how teams share dependency lists
pip freeze > requirements.txt

# Verify
cat requirements.txt