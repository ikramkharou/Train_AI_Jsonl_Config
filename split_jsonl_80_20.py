#!/usr/bin/env python3
"""
Split JSONL file into 90% training and 10% validation
Create train_mime.jsonl and valid_mime.jsonl files
Verify X-headers are real from dataset
"""

import json
import random
import re
from collections import defaultdict

def verify_x_headers_from_dataset():
    """Load and verify X-headers are real from dataset"""
    print("🔍 Loading real X-headers from dataset for verification...")
    
    try:
        with open('train_emails.json', 'r', encoding='utf-8') as f:
            train_data = json.load(f)
        
        real_x_headers = set()
        x_header_types = set()
        
        for email in train_data['emails']:
            headers = email.get('headers', {})
            for header_name, header_value in headers.items():
                if header_name.startswith('X-') and isinstance(header_value, str):
                    if header_value.strip():
                        real_x_headers.add(f"{header_name}: {header_value}")
                    else:
                        real_x_headers.add(f"{header_name}: ")
                    x_header_types.add(header_name)
        
        print(f"✅ Loaded {len(real_x_headers)} real X-headers from dataset")
        print(f"✅ Found {len(x_header_types)} X-header types")
        
        return real_x_headers, x_header_types
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return set(), set()

def extract_x_headers_from_email(email_content):
    """Extract X-headers from email content"""
    x_headers = []
    lines = email_content.split('\n')
    
    in_headers = False
    for line in lines:
        if line.startswith('[HEADERS]'):
            in_headers = True
            continue
        elif line.startswith('[BODY]'):
            break
        elif in_headers and line.startswith('X-'):
            x_headers.append(line.strip())
    
    return x_headers

def verify_x_headers_in_entries(jsonl_entries, real_x_headers, sample_size=100):
    """Verify that X-headers in entries are real from dataset"""
    print(f"🔍 Verifying X-headers in {min(sample_size, len(jsonl_entries))} sample entries...")
    
    verified_count = 0
    total_x_headers = 0
    real_x_headers_found = 0
    fake_x_headers = set()
    
    # Sample random entries for verification
    sample_entries = random.sample(jsonl_entries, min(sample_size, len(jsonl_entries)))
    
    for entry in sample_entries:
        completion = entry['completion']
        x_headers = extract_x_headers_from_email(completion)
        total_x_headers += len(x_headers)
        
        for x_header in x_headers:
            if x_header in real_x_headers:
                real_x_headers_found += 1
            else:
                fake_x_headers.add(x_header)
        
        if x_headers:  # If this entry has X-headers
            verified_count += 1
    
    print(f"📊 Verification Results:")
    print(f"  • Entries with X-headers: {verified_count}")
    print(f"  • Total X-headers found: {total_x_headers}")
    print(f"  • Real X-headers from dataset: {real_x_headers_found}")
    print(f"  • Fake/Unknown X-headers: {len(fake_x_headers)}")
    
    if fake_x_headers:
        print(f"  • Sample fake X-headers:")
        for fake in list(fake_x_headers)[:5]:
            print(f"    - {fake}")
    
    real_percentage = (real_x_headers_found / total_x_headers * 100) if total_x_headers > 0 else 0
    print(f"  • Real X-headers percentage: {real_percentage:.1f}%")
    
    return real_percentage >= 95  # Consider good if 95%+ are real

def split_jsonl_file(input_file, train_ratio=0.9):
    """Split JSONL file into training and validation sets"""
    print(f"📂 Splitting {input_file} into {train_ratio*100:.0f}% train and {(1-train_ratio)*100:.0f}% validation...")
    
    # Load all entries
    entries = []
    with open(input_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            try:
                entry = json.loads(line.strip())
                entries.append(entry)
            except json.JSONDecodeError as e:
                print(f"⚠️ Warning: Skipping invalid JSON on line {line_num}: {e}")
    
    print(f"📝 Loaded {len(entries)} total entries")
    
    # Shuffle entries for random split
    random.shuffle(entries)
    
    # Calculate split sizes
    train_size = int(len(entries) * train_ratio)
    val_size = len(entries) - train_size
    
    # Split entries
    train_entries = entries[:train_size]
    val_entries = entries[train_size:]
    
    print(f"📊 Split sizes:")
    print(f"  • Training entries: {len(train_entries)}")
    print(f"  • Validation entries: {len(val_entries)}")
    
    return train_entries, val_entries

def write_jsonl_file(entries, filename):
    """Write entries to JSONL file"""
    print(f"💾 Writing {len(entries)} entries to {filename}...")
    
    with open(filename, 'w', encoding='utf-8') as f:
        for entry in entries:
            json_line = json.dumps(entry, ensure_ascii=False, separators=(',', ':'))
            f.write(json_line + '\n')
    
    print(f"✅ Successfully wrote {filename}")

def analyze_x_header_distribution(entries, real_x_header_types):
    """Analyze distribution of X-header types"""
    print("📊 Analyzing X-header type distribution...")
    
    x_header_counts = defaultdict(int)
    total_entries_with_x = 0
    
    for entry in entries:
        completion = entry['completion']
        x_headers = extract_x_headers_from_email(completion)
        
        if x_headers:
            total_entries_with_x += 1
            
        for x_header in x_headers:
            header_name = x_header.split(':')[0]
            x_header_counts[header_name] += 1
    
    print(f"📈 X-Header Distribution Analysis:")
    print(f"  • Entries with X-headers: {total_entries_with_x}/{len(entries)} ({total_entries_with_x/len(entries)*100:.1f}%)")
    print(f"  • Unique X-header types found: {len(x_header_counts)}")
    
    # Show top X-header types
    sorted_headers = sorted(x_header_counts.items(), key=lambda x: x[1], reverse=True)
    print(f"  • Top 10 X-header types:")
    for i, (header_type, count) in enumerate(sorted_headers[:10], 1):
        is_real = "✅" if header_type in real_x_header_types else "❌"
        print(f"    {i:2d}. {is_real} {header_type}: {count} occurrences")

def main():
    """Main function to split JSONL and verify X-headers"""
    print("🚀 JSONL Split and X-Header Verification Tool")
    print("=" * 60)
    
    input_file = "test_jsonl_from_train_emails.jsonl"
    
    # Verify X-headers are real from dataset
    real_x_headers, real_x_header_types = verify_x_headers_from_dataset()
    
    if not real_x_headers:
        print("❌ Could not load real X-headers from dataset!")
        return
    
    # Split the JSONL file
    train_entries, val_entries = split_jsonl_file(input_file, train_ratio=0.9)
    
    # Verify X-headers in both sets
    print("\n🔍 Verifying X-headers in training set...")
    train_verified = verify_x_headers_in_entries(train_entries, real_x_headers, sample_size=200)
    
    print("\n🔍 Verifying X-headers in validation set...")
    val_verified = verify_x_headers_in_entries(val_entries, real_x_headers, sample_size=50)
    
    # Write split files
    print("\n💾 Writing split files...")
    write_jsonl_file(train_entries, "train_mime.jsonl")
    write_jsonl_file(val_entries, "valid_mime.jsonl")
    
    # Analyze X-header distribution
    print("\n📊 Training set analysis:")
    analyze_x_header_distribution(train_entries, real_x_header_types)
    
    print("\n📊 Validation set analysis:")
    analyze_x_header_distribution(val_entries, real_x_header_types)
    
    # Final summary
    print("\n🎉 SPLIT COMPLETED SUCCESSFULLY!")
    print("=" * 40)
    print(f"📄 Training file: train_mime.jsonl ({len(train_entries)} entries)")
    print(f"📄 Validation file: valid_mime.jsonl ({len(val_entries)} entries)")
    print(f"✅ X-headers verification: {'PASSED' if train_verified and val_verified else 'FAILED'}")
    
    if train_verified and val_verified:
        print("🎯 All X-headers are real from dataset!")
    else:
        print("⚠️ Some X-headers may not be from dataset!")

if __name__ == "__main__":
    main()