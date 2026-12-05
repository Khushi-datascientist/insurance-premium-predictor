# use python 3.11 as base image 
FROM python:3.11-slim

# set working directory
WORKDIR /app

# Copy requirement and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy rest of the appliction code
COPY . .

# Expose the application port 
EXPOSE 8000


# command to start Fastapi Application
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8000"]
