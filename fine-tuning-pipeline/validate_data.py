"""
Data validation script for JSONL training datasets

Usage:
    python validate_data.py --data_dir /path/to/datasets
"""

import json
import argparse
from pathlib import Path
from collections import Counter


def load_jsonl(file_path):
    """Load JSONL file"""
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            try:
                data.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"  ⚠️  Error on line {i}: {e}")
    return data


def validate_dataset(file_path):
    """Validate a single JSONL dataset"""
    print(f"\n{'='*60}")
    print(f"Validating: {file_path.name}")
    print('='*60)

    if not file_path.exists():
        print(f"❌ File not found: {file_path}")
        return

    # Load data
    data = load_jsonl(file_path)
    print(f"✓ Total examples: {len(data)}")

    if not data:
        print("❌ No data found in file")
        return

    # Check structure
    first_item = data[0]
    print(f"\n📋 Data structure:")
    print(f"   Keys: {list(first_item.keys())}")

    # Detect format
    format_type = "Unknown"
    if 'instruction' in first_item and 'output' in first_item:
        format_type = "Instruction-Output"
    elif 'prompt' in first_item and 'completion' in first_item:
        format_type = "Prompt-Completion"
    elif 'messages' in first_item:
        format_type = "Chat Messages"
    elif 'text' in first_item:
        format_type = "Plain Text"

    print(f"   Format: {format_type}")

    # Statistics
    print(f"\n📊 Statistics:")

    # Check for required fields
    required_fields = None
    if format_type == "Instruction-Output":
        required_fields = ['instruction', 'output']
    elif format_type == "Prompt-Completion":
        required_fields = ['prompt', 'completion']
    elif format_type == "Chat Messages":
        required_fields = ['messages']

    if required_fields:
        missing = 0
        for item in data:
            if not all(field in item for field in required_fields):
                missing += 1
        if missing > 0:
            print(f"   ⚠️  {missing} examples missing required fields")
        else:
            print(f"   ✓ All examples have required fields")

    # Text length statistics
    text_lengths = []
    for item in data:
        if format_type == "Instruction-Output":
            text = item.get('instruction', '') + ' ' + item.get('output', '')
        elif format_type == "Prompt-Completion":
            text = item.get('prompt', '') + ' ' + item.get('completion', '')
        elif format_type == "Chat Messages":
            text = ' '.join([msg.get('content', '') for msg in item.get('messages', [])])
        elif format_type == "Plain Text":
            text = item.get('text', '')
        else:
            text = str(item)

        text_lengths.append(len(text.split()))

    if text_lengths:
        print(f"   Text length (words):")
        print(f"     Min: {min(text_lengths)}")
        print(f"     Max: {max(text_lengths)}")
        print(f"     Avg: {sum(text_lengths) / len(text_lengths):.1f}")
        print(f"     Median: {sorted(text_lengths)[len(text_lengths)//2]}")

    # Check for empty fields
    empty_count = 0
    for item in data:
        for key, value in item.items():
            if isinstance(value, str) and not value.strip():
                empty_count += 1
            elif isinstance(value, list) and not value:
                empty_count += 1

    if empty_count > 0:
        print(f"   ⚠️  {empty_count} empty fields found")

    # Show sample
    print(f"\n📝 Sample example:")
    print(json.dumps(first_item, indent=2, ensure_ascii=False)[:500] + "...")

    return {
        'file': file_path.name,
        'count': len(data),
        'format': format_type,
        'avg_length': sum(text_lengths) / len(text_lengths) if text_lengths else 0,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate JSONL training datasets")
    parser.add_argument(
        "--data_dir",
        type=str,
        required=True,
        help="Directory containing JSONL files",
    )
    parser.add_argument(
        "--files",
        nargs="+",
        default=[
            "comparison_combined.jsonl",
            "diagnostic_cot_combined.jsonl",
            "factual_qa_combined.jsonl",
            "project_scoping_combined.jsonl",
        ],
        help="List of JSONL files to validate",
    )

    args = parser.parse_args()
    data_dir = Path(args.data_dir)

    if not data_dir.exists():
        print(f"❌ Directory not found: {data_dir}")
        return

    print("\n" + "="*60)
    print("Dataset Validation Report")
    print("="*60)

    results = []
    for filename in args.files:
        file_path = data_dir / filename
        result = validate_dataset(file_path)
        if result:
            results.append(result)

    # Summary
    print("\n" + "="*60)
    print("Summary")
    print("="*60)
    print(f"\nTotal datasets: {len(results)}")
    total_examples = sum(r['count'] for r in results)
    print(f"Total examples: {total_examples}")
    avg_length = sum(r['avg_length'] for r in results) / len(results) if results else 0
    print(f"Average text length: {avg_length:.1f} words")

    print("\nBreakdown by dataset:")
    for r in results:
        print(f"  • {r['file']}: {r['count']} examples ({r['format']})")

    print("\n✓ Validation complete!")


if __name__ == "__main__":
    main()
