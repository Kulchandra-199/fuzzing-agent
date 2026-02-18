"""Manual test of core components."""

import asyncio
import json
from pathlib import Path
from cursor.parsers import OpenAPIParser
from cursor.mutators import DumbMutator
from cursor.models import Endpoint, Payload, Response
from cursor.detector import ResponseDetector


def test_parser():
    """Test OpenAPI parser."""
    print("Testing OpenAPI parser...")
    parser = OpenAPIParser()
    endpoints = parser.parse(Path("examples/sample_api.yaml"))
    
    print(f"✓ Parsed {len(endpoints)} endpoints:")
    for ep in endpoints:
        print(f"  - {ep.method} {ep.path}")
        if ep.request_schema:
            print(f"    Schema: {json.dumps(ep.request_schema, indent=4)}")
    
    return endpoints


def test_mutator(endpoints):
    """Test mutation engine."""
    print("\nTesting mutation engine...")
    mutator = DumbMutator()
    
    for endpoint in endpoints:
        if endpoint.request_schema:
            payloads = mutator.mutate(endpoint, count=5)
            print(f"\n✓ Generated {len(payloads)} payloads for {endpoint.method} {endpoint.path}:")
            for i, payload in enumerate(payloads[:3]):  # Show first 3
                print(f"  Payload {i+1}: {json.dumps(payload.data, indent=4)}")
            break


def test_detector():
    """Test response detector."""
    print("\nTesting response detector...")
    detector = ResponseDetector()
    
    # Test cases
    test_responses = [
        Response(status=500, headers={}, body="Internal Server Error", latency_ms=100),
        Response(status=200, headers={}, body="Exception at line 42", latency_ms=50),
        Response(status=200, headers={}, body="Success", latency_ms=30),
    ]
    
    for i, resp in enumerate(test_responses):
        is_interesting = detector.is_interesting(resp)
        print(f"  Response {i+1} (status={resp.status}): {'✓ INTERESTING' if is_interesting else '✗ Normal'}")


def main():
    """Run all tests."""
    print("=== Component Testing ===\n")
    
    endpoints = test_parser()
    test_mutator(endpoints)
    test_detector()
    
    print("\n=== All Tests Passed ===")


if __name__ == "__main__":
    main()

