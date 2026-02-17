# Cloud to IaC Resources Analyzer

Compares cloud resources to your IaC definitions and outputs a report: for each cloud resource you get a state (Missing, Match, or Modified) and a change log when things differ.

**Requirements:** Python 3.10+. For the S3 bonus you need Docker Desktop.

## Quick start

```bash
cd FireFlyAssestment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.analyzer -o report.json
pytest tests/ -v
```

Mock data is in `data/cloud_resources.json` and `data/iac_resources.json`. When you get the real files from the company, replace those two files. If they use something other than `id` to identify resources, change `get_resource_key()` in `src/comparator.py`.

## Usage

Default (uses the files in `data/`):

```bash
python -m src.analyzer
```

Custom paths and save to file:

```bash
python -m src.analyzer --cloud path/to/cloud.json --iac path/to/iac.json -o report.json
```

One-step run and upload to S3 (LocalStack):

```bash
python -m src.analyzer -o report.json --upload-s3
```

In code:

```python
from src.analyzer import run_analyzer, analyze

report = run_analyzer("data/cloud_resources.json", "data/iac_resources.json")
# or pass lists:
report = analyze(cloud_list, iac_list)
```

## Report format

Each entry has: `CloudResourceItem`, `IacResourceItem`, `State` (Missing | Match | Modified), and `ChangeLog`. When state is Modified, ChangeLog lists differences as `KeyName`, `CloudValue`, `IacValue`. Matching uses the resource `id` (or `type:name` if no id). Nested fields use dot notation (e.g. `tags.totalAmount`); list elements use index paths (e.g. `rules[0].port`).

## Bonus: LocalStack S3

With Docker running:

```bash
docker compose up -d
```

Wait a few seconds, then either:

```bash
python -m src.analyzer -o report.json --upload-s3
```

or the standalone script:

```bash
python scripts/upload_report_to_s3.py
```

To check the report in S3 (no AWS CLI needed):

```bash
python -c "
import boto3
c = boto3.client('s3', endpoint_url='http://localhost:4566', region_name='us-east-1',
                 aws_access_key_id='test', aws_secret_access_key='test')
print(c.get_object(Bucket='analyzer-reports', Key='analyzer-report.json')['Body'].read().decode())
"
```

Env vars (endpoint, bucket, credentials) are not in the repo; set them in a local `.env` or use the values from the email.


## Project structure

```
FireFlyAssestment/
├── README.md
├── requirements.txt
├── docker-compose.yml
├── data/
│   ├── cloud_resources.json
│   └── iac_resources.json
├── docker/
│   ├── Dockerfile
│   └── init-s3.sh
├── scripts/
│   └── upload_report_to_s3.py
├── src/
│   ├── __init__.py
│   ├── analyzer.py
│   ├── cli.py
│   ├── comparator.py
│   ├── models.py
│   └── s3_upload.py
└── tests/
    └── test_analyzer.py
```
