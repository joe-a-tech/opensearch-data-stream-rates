# opensearch-data-stream-rates

CLI tool to calculate OpenSearch data stream ingestion rates over multiple time windows (1h, 24h, 7d).

## Features

- Connects to OpenSearch over HTTPS with certificate-based authentication.
- Retrieves data streams and calculates document ingestion rates.
- Supports filtering by index pattern and sorting by highest ingestion rate.
- Outputs results in a clean CLI table format.

## Requirements

- Python 3.x
- `requests` library

## Installation

Install the required Python package:

```bash
pip install requests
```

## Usage

```bash
python opensearch_data_stream_rates.py --host <HOST_URL> --cert <CERT_PATH> --key <KEY_PATH> --ca <CA_PATH> [--index-pattern <PATTERN>] [--timestamp-field <FIELD>] [--top <N>]
```

### Options

- `--host`: OpenSearch host URL (e.g., https://node01:9200)
- `--cert`: Path to client certificate
- `--key`: Path to client key
- `--ca`: Path to CA certificate
- `--index-pattern`: Optional filter for data streams
- `--timestamp-field`: Timestamp field name (default: `@timestamp`)
- `--top`: Show top N busiest streams

### Example

```bash
python opensearch_data_stream_rates.py --host https://node01:9200 --cert /path/to/cert.pem --key /path/to/key.pem --ca /path/to/ca.pem --index-pattern logs-prod --top 5
```

This command calculates the ingestion rates for data streams matching the pattern `logs-prod` and displays the top 5 busiest streams.

## Error Handling

- Handles connection and authentication errors.
- Skips streams with missing timestamp fields and logs a warning.
- Handles API failures gracefully.

## License

This project is licensed under the MIT License.
