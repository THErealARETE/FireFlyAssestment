# LocalStack with S3 for storing the analyzer report (bonus)
# Init creates bucket 'analyzer-reports' when stack is ready
FROM localstack/localstack:latest

USER root
RUN pip install awscli
COPY init-s3.sh /etc/localstack/init/ready.d/init-s3.sh
RUN chmod +x /etc/localstack/init/ready.d/init-s3.sh
USER localstack

ENV SERVICES=s3
ENV DEBUG=0

EXPOSE 4566
