# 1. Start with official lightweight Python image
FROM python:3.11-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the rest of your Smashy code into the container
COPY . .

# 5. Command to run your app when the container starts
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]