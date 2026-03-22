import argparse
import requests
from requests.exceptions import RequestException
import sys
from datetime import datetime, timedelta

def parse_arguments():
    parser = argparse.ArgumentParser(description='Calculate ingestion rates for OpenSearch data streams.')
    parser.add_argument('--host', required=True, help='OpenSearch host URL (e.g., https://node01:9200)')
    parser.add_argument('--cert', required=True, help='Path to client certificate')
    parser.add_argument('--key', required=True, help='Path to client key')
    parser.add_argument('--ca', required=True, help='Path to CA certificate')
    parser.add_argument('--index-pattern', help='Optional filter for data streams')
    parser.add_argument('--timestamp-field', default='@timestamp', help='Timestamp field name')
    parser.add_argument('--top', type=int, help='Show top N busiest streams')
    return parser.parse_args()

def get_data_streams(host, cert, key, ca, index_pattern=None):
    try:
        url = f"{host}/_data_stream"
        response = requests.get(url, cert=(cert, key), verify=ca)
        response.raise_for_status()
        data_streams = response.json().get('data_streams', [])
        if index_pattern:
            data_streams = [ds for ds in data_streams if index_pattern in ds['name']]
        return data_streams
    except RequestException as e:
        print(f"Error connecting to OpenSearch: {e}")
        sys.exit(1)

def count_docs_for_range(host, cert, key, ca, index, timestamp_field, start_time, end_time):
    try:
        url = f"{host}/{index}/_search"
        query = {
            "size": 0,
            "track_total_hits": True,
            "query": {
                "range": {
                    timestamp_field: {
                        "gte": start_time,
                        "lt": end_time
                    }
                }
            }
        }
        response = requests.post(url, json=query, cert=(cert, key), verify=ca)
        response.raise_for_status()
        return response.json()['hits']['total']['value']
    except RequestException as e:
        print(f"Error querying OpenSearch: {e}")
        return 0

def calculate_rates(data_streams, host, cert, key, ca, timestamp_field):
    now = datetime.utcnow()
    rates = []
    for ds in data_streams:
        indices = ds['indices']
        for index in indices:
            docs_1h = count_docs_for_range(host, cert, key, ca, index, timestamp_field, now - timedelta(hours=1), now)
            docs_24h = count_docs_for_range(host, cert, key, ca, index, timestamp_field, now - timedelta(days=1), now)
            docs_7d = count_docs_for_range(host, cert, key, ca, index, timestamp_field, now - timedelta(days=7), now)
            rate_1h = docs_1h / 3600
            rate_24h = docs_24h / (24 * 3600)
            rate_7d = docs_7d / (7 * 24 * 3600)
            rates.append((ds['name'], docs_1h, docs_24h, docs_7d, rate_1h, rate_24h, rate_7d))
    return rates

def format_output(rates, top=None):
    sorted_rates = sorted(rates, key=lambda x: x[4], reverse=True)
    if top:
        sorted_rates = sorted_rates[:top]
    for rate in sorted_rates:
        print(f"Data Stream: {rate[0]}")
        print(f"Docs (1h): {rate[1]}")
        print(f"Docs (24h): {rate[2]}")
        print(f"Docs (7d): {rate[3]}")
        print(f"Rate (docs/sec over 1h): {rate[4]:.2f}")
        print(f"Rate (docs/sec over 24h): {rate[5]:.2f}")
        print(f"Rate (docs/sec over 7d): {rate[6]:.2f}")
        print()

def main():
    args = parse_arguments()
    data_streams = get_data_streams(args.host, args.cert, args.key, args.ca, args.index_pattern)
    rates = calculate_rates(data_streams, args.host, args.cert, args.key, args.ca, args.timestamp_field)
    format_output(rates, args.top)

if __name__ == "__main__":
    main()
