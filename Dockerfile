
# Use an official Python image
FROM python:3.13-slim

# Set the working directory
WORKDIR /app

# Copy dependency file
COPY requirements.txt .

# Install application dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create database directory
RUN mkdir -p database

# Expose Flask application port
EXPOSE 5000

# Run the application
CMD ["python", "app.py"]
