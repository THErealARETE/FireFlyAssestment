#!/bin/sh
# Create S3 bucket for analyzer reports (runs when LocalStack is ready)
sleep 2
aws --endpoint-url=http://localhost:4566 s3 mb s3://analyzer-reports --region us-east-1 2>/dev/null || true
