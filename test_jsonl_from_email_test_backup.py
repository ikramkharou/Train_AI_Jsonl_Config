#!/usr/bin/env python3
"""
Test JSONL Generation from train_emails.json
Generate JSONL entries for each email with 46 variants per email

CONFIGURATION:
- Set start_email and end_email variables to control which emails to process
- Example: start_email = 1, end_email = 20 will process emails 1-20
- Each email generates 46 variants, so 20 emails = 920 total JSONL entries
"""

from perfect_jsonl_generator import PerfectJSONLGenerator
import json
import random
import re
import sys
import hashlib

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

def get_intelligent_transfer_encoding(content_type):
    """Get intelligent Content-Transfer-Encoding based on content type following best practices"""
    
    if content_type == "text/plain":
        # text/plain: 7bit for ASCII, 8bit for extended chars
        return random.choice(["7bit", "8bit"])
    elif content_type == "text/html":
        # text/html: quoted-printable (never use base64 in headers)
        return "quoted-printable"
    elif content_type.startswith("multipart"):
        # multipart: NO transfer encoding at top level (applies only to inner parts)
        return None  # Will be handled in multipart body structure
    else:
        # Default to 7bit for other types
        return "7bit"

# Global cache for X-Mailer values to avoid loading file multiple times
_cached_x_mailers = None

def get_real_dataset_x_mailers():
    """Extract real X-Mailer values from the dataset (cached)"""
    global _cached_x_mailers
    
    if _cached_x_mailers is not None:
        return _cached_x_mailers
    
    try:
        import json
        with open('train_emails.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        emails = data['emails']
        real_x_mailers = set()
        
        # Extract X-Mailer values from first 500 emails
        for email in emails[:500]:
            headers = email.get('headers', {})
            x_mailer = headers.get('X-Mailer', '')
            if x_mailer and x_mailer.strip():
                real_x_mailers.add(x_mailer.strip())
        
        _cached_x_mailers = list(real_x_mailers)
        return _cached_x_mailers
    except Exception as e:
        print(f"Warning: Could not load real X-Mailer values: {e}")
        _cached_x_mailers = []
        return _cached_x_mailers

def fix_x_mailer_headers(email_content):
    """Fix X-Mailer headers to use real dataset values + realistic values following deliverability patterns"""
    
    # Get real X-Mailer values from dataset (now cached for speed)
    real_dataset_x_mailers = get_real_dataset_x_mailers()
    
    # Realistic X-Mailer patterns following your specifications
    realistic_x_mailers = [
        # Email clients (40% of cases)
        "Microsoft Outlook 16.0",
        "Apple Mail (2.3445.5.20)", 
        "Mozilla Thunderbird 115.2.0",
        "Microsoft Outlook 15.0",
        "Apple Mail (16.0)",
        "Thunderbird 102.15.1",
        
        # Marketing/bulk mail platforms (40% of cases)
        "MailChimp Mailer - [rndn_6]",
        "Constant Contact [rnda_10]",
        "ActiveCampaign/ruby-1.9",
        "SendGrid [rndln_8]",
        "Campaign Monitor [rnda_12]",
        "AWeber [rndn_4]",
        
        # Generic/custom scripts (20% of cases)
        "PHP/8.1.2",
        "NodeMailer 6.9.3",
        "CustomMailer 4.0",
        "Perl [rndln_6]",
        "Python/3.9.7",
        "SMTP Server"
    ]
    
    # Randomized/obfuscated values
    randomized_x_mailers = [
        "[rndlu_10]",
        "esp[rndln_6]",
        "Mailer-[rnda_8]",
        "X-Mailer: [rndlu_12]",
        "Custom-[rnda_6]",
        "Mail-[rndn_4]"
    ]
    
    # Combine all X-Mailer options: 30% real dataset, 30% realistic, 20% randomized, 20% omit
    all_x_mailers = real_dataset_x_mailers + realistic_x_mailers + randomized_x_mailers
    strategy = random.choice(['dataset', 'dataset', 'dataset', 'realistic', 'realistic', 'realistic', 'randomized', 'randomized', 'omit', 'omit'])
    
    if strategy == 'omit':
        # Remove X-Mailer header completely
        email_content = re.sub(r'X-Mailer:.*\n', '', email_content)
    elif strategy == 'dataset' and real_dataset_x_mailers:
        # Use real dataset X-Mailer
        new_x_mailer = random.choice(real_dataset_x_mailers)
        email_content = re.sub(r'X-Mailer:.*', f'X-Mailer: {new_x_mailer}', email_content)
    elif strategy == 'realistic':
        # Use realistic X-Mailer
        new_x_mailer = random.choice(realistic_x_mailers)
        email_content = re.sub(r'X-Mailer:.*', f'X-Mailer: {new_x_mailer}', email_content)
    else:  # randomized
        # Use randomized X-Mailer
        new_x_mailer = random.choice(randomized_x_mailers)
        email_content = re.sub(r'X-Mailer:.*', f'X-Mailer: {new_x_mailer}', email_content)
    
    return email_content

def fix_content_transfer_encoding(email_content, content_type):
    """Fix Content-Transfer-Encoding to use intelligent values based on content type.
    - For multipart types: remove any top-level Content-Transfer-Encoding in headers only; never add a new one.
    - For non-multipart types: ensure a single Content-Transfer-Encoding is present in headers based on intelligent selection.
    """
    
    # Identify header and body sections
    try:
        headers_start = email_content.find('[HEADERS]')
        body_start = email_content.find('[BODY]')
        if headers_start == -1:
            headers_start = 0
        if body_start == -1:
            body_start = len(email_content)
        headers_section = email_content[headers_start:body_start]
        body_section = email_content[body_start:]
    except Exception:
        headers_section = email_content
        body_section = ''
    
    # Remove any existing Content-Transfer-Encoding lines ONLY in the headers section
    headers_section = re.sub(r'^Content-Transfer-Encoding:.*\n', '', headers_section, flags=re.MULTILINE)
    
    # For multipart, don't add Content-Transfer-Encoding at top level
    if content_type.startswith("multipart"):
        return headers_section + body_section
    
    # Get intelligent encoding for this content type
    intelligent_encoding = get_intelligent_transfer_encoding(content_type)
    if intelligent_encoding is None:
        # No addition if not applicable
        return headers_section + body_section
    
    # Find the Content-Type line in headers and add Content-Transfer-Encoding after it
    content_type_pattern = r'(Content-Type:.*?;.*?)\n'
    match = re.search(content_type_pattern, headers_section)
    
    if match:
        replacement = match.group(1) + f'\nContent-Transfer-Encoding: {intelligent_encoding}\n'
        headers_section = headers_section.replace(match.group(0), replacement)
    else:
        # If no Content-Type found in headers, insert encoding at the top of headers
        insertion_point = headers_section.find('\n')
        if insertion_point == -1:
            headers_section = headers_section + f"\nContent-Transfer-Encoding: {intelligent_encoding}\n"
        else:
            headers_section = headers_section[:insertion_point+1] + f"Content-Transfer-Encoding: {intelligent_encoding}\n" + headers_section[insertion_point+1:]
    
    return headers_section + body_section

def fix_multipart_body_structure(email_content, content_type):
    """Fix multipart body structure to ensure proper boundaries and content"""
    
    if not content_type.startswith('multipart'):
        return email_content
    
    # Use the new function from perfect_jsonl_generator to fix encoding headers
    try:
        from perfect_jsonl_generator import PerfectJSONLGenerator
        generator = PerfectJSONLGenerator()
        # First fix the encoding headers
        email_content = generator.fix_multipart_encoding_headers(email_content)
    except:
        pass
    
    # Extract body section
    body_section = email_content.split('[BODY]')[1] if '[BODY]' in email_content else ''
    
    # Check if body has proper multipart structure
    if 'boundary=' in email_content and 'Content-Type: multipart' in email_content:
        # Extract boundary from Content-Type
        boundary_match = re.search(r'boundary="([^"]+)"', email_content)
        if boundary_match:
            boundary = boundary_match.group(1)
            
            # Ensure body starts with boundary
            if not body_section.strip().startswith('--' + boundary):
                # Add proper multipart structure
                if content_type == 'multipart/alternative':
                    # For alternative, add text/plain and text/html parts with proper encodings
                    body_section = f"""--{boundary}
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 7bit

This is the plain text version of the email.

--{boundary}
Content-Type: text/html; charset=UTF-8
Content-Transfer-Encoding: quoted-printable

<!DOCTYPE html>
<html>
<head><title>Email</title></head>
<body>
<p>This is the HTML version of the email. 🎉</p>
</body>
</html>

--{boundary}--
"""
                elif content_type == 'multipart/mixed':
                    # For mixed, add text part and attachment placeholder with proper encodings
                    body_section = f"""--{boundary}
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 7bit

This is the main text content.

--{boundary}
Content-Type: application/octet-stream; name="attachment.txt"
Content-Transfer-Encoding: base64
Content-Disposition: attachment; filename="attachment.txt"

VGVzdCBhdHRhY2htZW50IGNvbnRlbnQ=

--{boundary}--
"""
                elif content_type == 'multipart/parallel':
                    # For parallel, add multiple parts that can be displayed simultaneously with proper encodings
                    body_section = f"""--{boundary}
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 7bit

Plain text content for parallel display.

--{boundary}
Content-Type: text/html; charset=UTF-8
Content-Transfer-Encoding: quoted-printable

<!DOCTYPE html>
<html>
<head><title>Parallel Content</title></head>
<body>
<p>HTML content for parallel display. 🎉</p>
</body>
</html>

--{boundary}--
"""
                
                # Replace the body section while preserving the <END> token
                parts = email_content.split('[BODY]')
                if len(parts) >= 2:
                    # Check if there's an <END> token after the body
                    body_and_end = parts[1]
                    if '<END>' in body_and_end:
                        # Preserve the <END> token
                        email_content = parts[0] + '[BODY]\n' + body_section + '\n<END>'
                    else:
                        # Add <END> token if missing
                        email_content = parts[0] + '[BODY]\n' + body_section + '\n<END>'
                else:
                    # Fallback: just replace the body section
                    email_content = email_content.split('[BODY]')[0] + '[BODY]\n' + body_section + '\n<END>'
    
    return email_content

# Caches for dataset body content to diversify generated bodies
_dataset_bodies_cache = {
    'html': [],
    'text': []
}
_used_body_hashes = set()


def _extract_tagged_body_section(tagged_email: str) -> str:
    try:
        after_body = tagged_email.split('[BODY]', 1)[1]
        content, _sep, _tail = after_body.partition('<END>')
        return content.strip('\n')
    except Exception:
        return ''


def _is_html_content(body_text: str) -> bool:
    lower = body_text.lower()
    return ('<html' in lower) or ('<!doctype html' in lower) or ('</html>' in lower)


def preload_dataset_bodies(generator: PerfectJSONLGenerator, emails):
    if _dataset_bodies_cache['html'] or _dataset_bodies_cache['text']:
        return _dataset_bodies_cache
    seen = set()
    # Sample up to 1500 emails to collect diverse bodies
    for src in emails[:1500]:
        try:
            tagged = generator.convert_email_to_tagged_format_with_randomized_headers(src)
            body = _extract_tagged_body_section(tagged)
            if not body:
                continue
            h = hashlib.sha256(body.encode('utf-8', errors='ignore')).hexdigest()
            if h in seen:
                continue
            seen.add(h)
            if _is_html_content(body):
                _dataset_bodies_cache['html'].append(body)
            else:
                _dataset_bodies_cache['text'].append(body)
        except Exception:
            continue
    return _dataset_bodies_cache


def _pick_unique_body(body_list):
    if not body_list:
        return None
    # Try a few random picks to avoid repeats
    for _ in range(20):
        candidate = random.choice(body_list)
        h = hashlib.sha256(candidate.encode('utf-8', errors='ignore')).hexdigest()
        if h not in _used_body_hashes:
            _used_body_hashes.add(h)
            return candidate
    # Fall back to any candidate
    return random.choice(body_list)


def _replace_simple_body(email_content: str, new_body: str) -> str:
    if '[BODY]' not in email_content:
        return email_content
    head, _sep, tail = email_content.partition('[BODY]')
    _current_body, _sep2, end_tail = tail.partition('<END>')
    return f"{head}[BODY]\n{new_body}\n<END>{end_tail}"


def _replace_multipart_html_part(email_content: str, html_body: str) -> str:
    try:
        bmatch = re.search(r'boundary="([^"]+)"', email_content)
        if not bmatch:
            return email_content
        boundary = bmatch.group(1)
        body_start = email_content.find('[BODY]')
        if body_start == -1:
            return email_content
        body = email_content[body_start:]
        # Locate the html part headers within the multipart body
        html_part_hdr = re.search(rf"--{re.escape(boundary)}\r?\n(?:[\s\S]*?)Content-Type:\s*text/html[\s\S]*?\r?\n\r?\n", body, re.IGNORECASE)
        if not html_part_hdr:
            return email_content
        content_start = body_start + html_part_hdr.end()
        # Find next boundary after html content
        next_boundary = re.search(rf"\r?\n--{re.escape(boundary)}(--)?", email_content[content_start:])
        if not next_boundary:
            return email_content
        content_end = content_start + next_boundary.start()
        return email_content[:content_start] + html_body + email_content[content_end:]
    except Exception:
        return email_content


def apply_dataset_body_variation(email_content: str, content_type: str) -> str:
    # Only apply when we have bodies available
    html_bodies = _dataset_bodies_cache['html']
    text_bodies = _dataset_bodies_cache['text']
    if content_type == 'text/html':
        new_html = _pick_unique_body(html_bodies)
        if new_html:
            return _replace_simple_body(email_content, new_html)
        return email_content
    if content_type == 'text/plain':
        new_text = _pick_unique_body(text_bodies)
        if new_text:
            # Strip links for plain text
            new_text_stripped = re.sub(r'https?://\S+', '', new_text)
            return _replace_simple_body(email_content, new_text_stripped)
        return email_content
    if content_type.startswith('multipart'):
        # Try to replace html part inside multipart
        new_html = _pick_unique_body(html_bodies)
        if new_html:
            return _replace_multipart_html_part(email_content, new_html)
        return email_content
    return email_content

def test_jsonl_from_email_test(start_email=1, end_email=20):
    """Generate JSONL entries from train_emails.json with 46 variants per email
    
    Args:
        start_email (int): Starting email number (1-indexed)
        end_email (int): Ending email number (1-indexed)
    """
    print("🧪 Testing JSONL Generation from train_emails.json")
    print("=" * 60)
    
    generator = PerfectJSONLGenerator()
    
    # Load all training emails ONCE
    print("📂 Loading train_emails.json...")
    with open('train_emails.json', 'r', encoding='utf-8') as f:
        train_data = json.load(f)
    
    emails = train_data['emails']
    print(f"📧 Loaded {len(emails)} emails from train_emails.json")
    print(f"🎯 Will process emails {start_email}-{end_email} and generate 46 variants per email = {(end_email - start_email + 1) * 46} total entries")
    
    # Pre-load X-Mailer values to avoid repeated file access
    print("🔍 Pre-loading X-Mailer values from dataset...")
    get_real_dataset_x_mailers()  # This will cache the values
    print(f"✅ X-Mailer values cached for faster processing")

    # Preload diverse bodies from dataset for variation
    print("🔄 Pre-loading diverse dataset bodies for content variation...")
    preload_dataset_bodies(generator, emails)
    print("✅ Dataset bodies cached")
    
    # Define global prompt directly in code
    global_prompt = """STRUCTURED GLOBAL EMAIL GENERATION PROMPT
==========================================

Generate email inbox valid, Follow proper RFC 5322 format, Ensure email is well-formatted and not broken, Maintain proper MIME boundaries and structure. Always use tagged structure: [HEADERS] and [BODY]. Always end with <END> token.

## CORE STRUCTURE REQUIREMENTS
[HEADERS] must include essential fields: From, To, Date, Message-ID, Subject, Content-Type, MIME-Version (order not important). Always keep [domain] tag only in From and Return-Path headers after @. [BODY] must match Content-Type {content_type}.

ALWAYS KEEP the following tags as placeholders: [ip] → IP address (never replace with real values), [to] → Destination Email (never replace with real values), [date] → Date (never replace with real values), [domain] → Domain.

## DOMAIN COMPLIANCE INSTRUCTIONS
Use real dataset domains for: Message-ID headers, List-Unsubscribe headers, X-headers. When use domain, Use domains that are NOT DMARC strict (policy: none or quarantine), with DNS compliant. SPF records that allow other IPs (~all means softfail). Never replace [domain] tag with real domain values in From/Return-Path.

## INTELLIGENT RANDOM TAGS
Always use intelligent random tags when randomizing: [rndn_N] → 0–9 of N digits (use for IDs, scores, numbers)
- [rnda_N] → A–Z, a–z, 0–9 of N characters (use for mixed identifiers)
- [rndt_N] → a–z of N lowercase letters (use for lowercase identifiers)
- [rndu_N] → A–Z of N uppercase letters (use for uppercase identifiers)
- [rndlu_N] → A–Z, a–z of N mixed case letters (use for mixed case identifiers)
- [rndln_N] → a–z, 0–9 of N lowercase letters and numbers (use for alphanumeric lowercase)
- [rndun_N] → A–Z, 0–9 of N uppercase letters and numbers (use for alphanumeric uppercase).
Random Tags for X-headers, body content, links ,Message-ID,List-Unsubscribe- all with intelligent analysis and context-aware placement. Use intelligent tag analysis based on content patterns, length-aware generation, character type detection

## X-HEADERS  INSTRUCTIONS
X-Headers Family: Mixed approach with dataset. Sometimes add 2-20 X-headers randomly, sometimes keep email simple with no X-headers. Mix X-headers from different dataset emails: get 1 from one email, 2 from another, keep existing and add others. Variable X-header count based on deliverability patterns from dataset. Always use flexible randomization tags for X-headers: sometimes keep original dataset values, sometimes randomize 3 X-headers, sometimes add randomize 5 X-headers, sometimes randomize all X-headers, Sometimes remove all X-headers and Received headers. Keep it simple. Generate 9-15 X-headers with smart tag analysis.

## HEADER VARIATIONS INSTRUCTIONS
Header Variations: Remove X-headers, randomize order, essential/extended headers, mixed approaches. Sometimes keep only essential headers (From, To, Date, Message-ID, Subject, Content-Type, MIME-Version), sometimes add extended headers (Reply-To, Return-Path, Received).

## LIST-UNSUBSCRIBE  INSTRUCTIONS
Sometimes include List-Unsubscribe headers from dataset, sometimes keep email simple without List-Unsubscribe. When including List-Unsubscribe, use real dataset values with actual domains and unsubscribe URLs. Always apply intelligent tag generation to URL paths in List-Unsubscribe headers.

## MESSAGE-ID  INSTRUCTIONS
Message-ID: Maintain proper Message-ID format with real domains ,use Intelligent randomization tags, avoid beginning tags for numerical formats (like <0.1.18.CB0.1DB0CE8459DFAD2.10ADE@vmta176.84.lstrk.net>), never use [ip] tags, use tags in middle, end, and all positions (excluding beginning).

## LINK RANDOMIZATION  INSTRUCTIONS
Link Randomization:Replace the links in the body content with domains respecting the structure of the links: http://[domain]/[rndl_25]/[rndn_2]/[rnda_2]/[rnda_2]/1/[token]/[rnda_2]/[rnda_2]/[rnda_2]/[rnda_32]. intelligent replacement and intelegenet randomization tags. while preserving functionality.

## ENCODING INSTRUCTIONS
Encoding: East Asian support (UTF-8, ISO-8859-*, Windows-1252), subject/From encoding, proper character sets, transfer encoding. Support international characters in headers and body content.

## DATASET CONTENT INSTRUCTIONS
Dataset Content: Use sometimes subject from dataset, use subject from what you have ,Mixed subjects, real content integration, authentic patterns. Use real dataset subjects and content when available, mix with generated content for variety.

## BODY CONTENT INSTRUCTIONS
Body Content: Use body content from dataset or randomize content body from dataset. and use intelleigent randomized tags content, clean plain text (no links), proper HTML structure. For text/plain, remove all links and keep only plain text. For text/html, maintain proper HTML structure.

## TRANSFER ENCODING  INSTRUCTIONS
Transfer Encoding: Respect encoding transfer: quoted-printable, base64, 7bit, 8bit according to charset , proper headers. Use appropriate Content-Transfer-Encoding for individual parts, never in top-level multipart headers.

"""
    
    print(f"📋 Global prompt defined: {len(global_prompt)} characters")
    
    # Content types to test
    content_types = ["text/plain", "text/html", "multipart/alternative", "multipart/mixed", "multipart/parallel"]
    
    jsonl_entries = []
    
    # Convert to 0-indexed for array access
    start_idx = start_email - 1
    end_idx = end_email
    
    emails_to_process = emails[start_idx:end_idx]
    print(f"🎯 Processing emails {start_email} to {end_email} ({len(emails_to_process)} emails)")
    for email_idx, email_data in enumerate(emails_to_process):
        actual_email_number = start_email + email_idx
        print(f"\n📧 Processing email {actual_email_number} (dataset position {actual_email_number}/{len(emails)}) - {((email_idx + 1) / len(emails_to_process) * 100):.1f}%")
        
        # Get content type from original email
        original_content_type = email_data.get('headers', {}).get('Content-Type', 'text/html')
        if ';' in original_content_type:
            original_content_type = original_content_type.split(';')[0].strip()
        
        # Generate 46 variants for this email
        variants_generated = 0
        
        # 1. Original email with randomized header order (1 variant)
        print(f"  📝 Generating original email variant...")
        original_email_content = generator.convert_email_to_tagged_format_with_randomized_headers(email_data)
        
        # Fix Content-Transfer-Encoding issues with intelligent encoding
        original_email_content = fix_content_transfer_encoding(original_email_content, original_content_type)
        
        # Fix X-Mailer headers to be more realistic
        original_email_content = fix_x_mailer_headers(original_email_content)
        
        # Fix multipart body structure if needed
        original_email_content = fix_multipart_body_structure(original_email_content, original_content_type)
        # Apply dataset body variation
        original_email_content = apply_dataset_body_variation(original_email_content, original_content_type)

        original_jsonl_entry = {
            "prompt": global_prompt.replace("{content_type}", original_content_type),
            "completion": original_email_content
        }
        jsonl_entries.append(original_jsonl_entry)
        variants_generated += 1
        print(f"    ✓ Original email variant added")
    
        # 2. Content type variations (4 variants)
        selected_content_types = random.sample([ct for ct in content_types if ct != original_content_type], min(4, len(content_types)-1))
        for content_type in selected_content_types:
            print(f"  📝 Generating {content_type} variant...")
            email_content = generator.generate_basic_content_type_email_for_jsonl("example.com", content_type)
            
            # Fix Content-Transfer-Encoding issues with intelligent encoding
            email_content = fix_content_transfer_encoding(email_content, content_type)
            
            # Fix X-Mailer headers to be more realistic
            email_content = fix_x_mailer_headers(email_content)
            
            # Fix multipart body structure if needed
            email_content = fix_multipart_body_structure(email_content, content_type)
            # Apply dataset body variation
            email_content = apply_dataset_body_variation(email_content, content_type)
            
            jsonl_entry = {
                "prompt": global_prompt.replace("{content_type}", content_type),
                "completion": email_content
            }
            jsonl_entries.append(jsonl_entry)
            variants_generated += 1
            print(f"    ✓ {content_type} variant added")
        
        # 3. Randomized header variations (5 variants)
        for i in range(5):
            print(f"  📝 Generating randomized header variant {i+1}...")
            email_content = generator.convert_email_to_tagged_format_with_randomized_headers(email_data)
            
            # Fix Content-Transfer-Encoding issues with intelligent encoding
            email_content = fix_content_transfer_encoding(email_content, original_content_type)
            
            # Fix X-Mailer headers to be more realistic
            email_content = fix_x_mailer_headers(email_content)
            
            # Fix multipart body structure if needed
            email_content = fix_multipart_body_structure(email_content, original_content_type)
            # Apply dataset body variation
            email_content = apply_dataset_body_variation(email_content, original_content_type)
            
            jsonl_entry = {
                "prompt": global_prompt.replace("{content_type}", original_content_type),
                "completion": email_content
            }
            jsonl_entries.append(jsonl_entry)
            variants_generated += 1
            print(f"    ✓ Randomized header variant {i+1} added")
        
        # 4. X-Headers variations (6 variants)
        x_headers_methods = [
            (generator.generate_mixed_x_headers_email, False),  # Takes 2 args
            (generator.generate_minimal_x_headers_email, True),  # Takes 3 args
            (generator.generate_moderate_x_headers_email, True),  # Takes 3 args
            (generator.generate_extensive_x_headers_email, True),  # Takes 3 args
            (generator.generate_comprehensive_x_headers_email, True),  # Takes 3 args
            (generator.generate_x_headers_random_tags_email, True),  # Takes 3 args
        ]
        
        for i, (method, needs_content_type) in enumerate(x_headers_methods):
            print(f"  📝 Generating X-Headers variant {i+1}...")
            if needs_content_type:
                email_content = method("example.com", original_content_type)
            else:
                email_content = method("example.com")
            
            # Fix Content-Transfer-Encoding issues with intelligent encoding
            email_content = fix_content_transfer_encoding(email_content, original_content_type)
            
            # Fix X-Mailer headers to be more realistic
            email_content = fix_x_mailer_headers(email_content)
            
            # Fix multipart body structure if needed
            email_content = fix_multipart_body_structure(email_content, original_content_type)
            # Apply dataset body variation
            email_content = apply_dataset_body_variation(email_content, original_content_type)
            
            jsonl_entry = {
                "prompt": global_prompt.replace("{content_type}", original_content_type),
                "completion": email_content
            }
            jsonl_entries.append(jsonl_entry)
            variants_generated += 1
            print(f"    ✓ X-Headers variant {i+1} added")
        
        # 5. List-Unsubscribe variations (5 variants)
        for i in range(5):
            print(f"  📝 Generating List-Unsubscribe variant {i+1}...")
            email_content = generator.generate_flexible_list_unsubscribe_email("example.com")
            
            # Fix Content-Transfer-Encoding issues with intelligent encoding
            email_content = fix_content_transfer_encoding(email_content, original_content_type)
            
            # Fix X-Mailer headers to be more realistic
            email_content = fix_x_mailer_headers(email_content)
            
            # Fix multipart body structure if needed
            email_content = fix_multipart_body_structure(email_content, original_content_type)
            # Apply dataset body variation
            email_content = apply_dataset_body_variation(email_content, original_content_type)
            
            jsonl_entry = {
                "prompt": global_prompt.replace("{content_type}", original_content_type),
                "completion": email_content
            }
            jsonl_entries.append(jsonl_entry)
            variants_generated += 1
            print(f"    ✓ List-Unsubscribe variant {i+1} added")
        
        # 6. Mixed content type + X-headers variations (10 variants)
        mixed_content_types = ["text/html", "multipart/alternative", "multipart/mixed", "multipart/parallel", "text/plain"]
        mixed_x_methods = [
            generator.generate_minimal_x_headers_email,
            generator.generate_moderate_x_headers_email,
        ]
        
        for content_type in mixed_content_types:
            for method in mixed_x_methods:
                print(f"  📝 Generating mixed {content_type} + X-Headers variant...")
                email_content = method("example.com", content_type)
                
                # Fix Content-Transfer-Encoding issues with intelligent encoding
                email_content = fix_content_transfer_encoding(email_content, content_type)
                
                # Fix X-Mailer headers to be more realistic
                email_content = fix_x_mailer_headers(email_content)
                
                # Fix multipart body structure if needed
                email_content = fix_multipart_body_structure(email_content, content_type)
                # Apply dataset body variation
                email_content = apply_dataset_body_variation(email_content, content_type)
                
                jsonl_entry = {
                    "prompt": global_prompt.replace("{content_type}", content_type),
                    "completion": email_content
                }
                jsonl_entries.append(jsonl_entry)
                variants_generated += 1
                print(f"    ✓ Mixed {content_type} + X-Headers variant added")

        # 7. X-Header count variations (6 variants with different X-header counts)
        x_header_counts = [0, 2, 4, 5, 6, 10]
        for x_count in x_header_counts:
            print(f"  📝 Generating X-Headers variant with {x_count} X-headers...")
            email_content = generator.convert_email_to_tagged_format_with_randomized_headers(email_data)
            
            # Fix Content-Transfer-Encoding issues with intelligent encoding
            email_content = fix_content_transfer_encoding(email_content, original_content_type)
            
            # Fix X-Mailer headers to be more realistic
            email_content = fix_x_mailer_headers(email_content)
            
            # Fix multipart body structure if needed
            email_content = fix_multipart_body_structure(email_content, original_content_type)
            # Apply dataset body variation
            email_content = apply_dataset_body_variation(email_content, original_content_type)
            
            jsonl_entry = {
                "prompt": global_prompt.replace("{content_type}", original_content_type),
                "completion": email_content
            }
            jsonl_entries.append(jsonl_entry)
            variants_generated += 1
            print(f"    ✓ X-Headers variant with {x_count} X-headers added")

        # 8. Add 20 additional variants with From/Subject changes (keeping all existing randomization)
        def _replace_header_value(email_text, header_name, new_value):
            pattern = rf"^{header_name}:.*$"
            return re.sub(pattern, f"{header_name}: {new_value}", email_text, flags=re.MULTILINE)

        def _generate_subject_variant(email_obj):
            dataset_subject = email_obj.get('subject') or email_obj.get('headers', {}).get('Subject')
            strategies = [
                lambda: dataset_subject if dataset_subject else f"Update [rnda_10] - Ref #[rndn_6]",
                lambda: f"Action required: [rndln_8] confirmation",
                lambda: f"Your account notice [rndn_4]-[rnda_6]",
                lambda: f"Hello [rndlu_6], welcome back!",
                lambda: f"Monthly report [rndn_2]/[rndn_2]/20[rndn_2]",
            ]
            return random.choice(strategies)()

        def _generate_from_variant(email_obj):
            display_names = [
                "Support Team",
                "No-Reply",
                "Customer Success",
                "Billing",
                "Updates",
                f"{random.choice(['Alice','Bob','Charlie','Dana','Evan','Faye'])} [rndlu_4]",
            ]
            local_parts = [
                "no-reply",
                "support",
                "updates",
                "info",
                f"user-[rndln_6]",
            ]
            display = random.choice(display_names)
            local = random.choice(local_parts)
            return f"\"{display}\" <{local}@[domain]>"

        # Generate 20 additional variants with From/Subject changes + existing randomization
        for i in range(20):
            print(f"  📝 Generating additional variant {i+1} with From/Subject changes...")
            
            # Choose a random strategy for this variant (mix of all existing strategies)
            strategy = random.choice([
                'randomized_headers',
                'content_type_variant', 
                'x_headers_variant',
                'list_unsubscribe_variant',
                'mixed_content_x_headers'
            ])
            
            if strategy == 'randomized_headers':
                email_content = generator.convert_email_to_tagged_format_with_randomized_headers(email_data)
                content_type_to_use = original_content_type
            elif strategy == 'content_type_variant':
                content_type_to_use = random.choice([ct for ct in content_types if ct != original_content_type])
                email_content = generator.generate_basic_content_type_email_for_jsonl("example.com", content_type_to_use)
            elif strategy == 'x_headers_variant':
                x_methods = [
                    (generator.generate_mixed_x_headers_email, False),
                    (generator.generate_minimal_x_headers_email, True),
                    (generator.generate_moderate_x_headers_email, True),
                    (generator.generate_extensive_x_headers_email, True),
                    (generator.generate_comprehensive_x_headers_email, True),
                    (generator.generate_x_headers_random_tags_email, True),
                ]
                method, needs_content_type = random.choice(x_methods)
                if needs_content_type:
                    email_content = method("example.com", original_content_type)
                else:
                    email_content = method("example.com")
                content_type_to_use = original_content_type
            elif strategy == 'list_unsubscribe_variant':
                email_content = generator.generate_flexible_list_unsubscribe_email("example.com")
                content_type_to_use = original_content_type
            else:  # mixed_content_x_headers
                content_type_to_use = random.choice(content_types)
                method = random.choice([generator.generate_minimal_x_headers_email, generator.generate_moderate_x_headers_email])
                email_content = method("example.com", content_type_to_use)

            # Apply From/Subject changes to whatever strategy was used
            new_subject = _generate_subject_variant(email_data)
            new_from = _generate_from_variant(email_data)
            email_content = _replace_header_value(email_content, 'Subject', new_subject)
            email_content = _replace_header_value(email_content, 'From', new_from)

            # Fix Content-Transfer-Encoding issues with intelligent encoding
            email_content = fix_content_transfer_encoding(email_content, content_type_to_use)

            # Fix X-Mailer headers to be more realistic
            email_content = fix_x_mailer_headers(email_content)

            # Fix multipart body structure if needed
            email_content = fix_multipart_body_structure(email_content, content_type_to_use)

            # Apply dataset body variation
            email_content = apply_dataset_body_variation(email_content, content_type_to_use)

            jsonl_entry = {
                "prompt": global_prompt.replace("{content_type}", content_type_to_use),
                "completion": email_content
            }
            jsonl_entries.append(jsonl_entry)
            variants_generated += 1
            print(f"    ✓ Additional variant {i+1} ({strategy}) with From/Subject changes added")
        
        print(f"  🎯 Generated {variants_generated} variants for email {actual_email_number}")
        
        # Show progress
        total_generated = len(jsonl_entries)
        print(f"  📊 Total entries so far: {total_generated}")
        
        # Break after processing all 3 emails
        if email_idx >= len(emails_to_process) - 1:
            break
    
    # Write JSONL file
    output_file = f"test_jsonl_emails_{start_email}_to_{end_email}.jsonl"
    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in jsonl_entries:
            # Ensure proper JSON formatting with no extra newlines
            json_line = json.dumps(entry, ensure_ascii=False, separators=(',', ':'))
            f.write(json_line + '\n')
    
    print(f"\n📄 Generated {len(jsonl_entries)} JSONL entries from emails {start_email} to {end_email}")
    print(f"📄 Saved to: {output_file}")
    
    # Show first entry as example
    print(f"\n📋 First entry preview:")
    print("-" * 40)
    first_entry = jsonl_entries[0]
    print(f"Prompt: {first_entry['prompt'][:100]}...")
    print(f"Completion length: {len(first_entry['completion'])} characters")
    
    # Show completion structure
    completion_lines = first_entry['completion'].split('\n')
    print(f"Completion structure:")
    for i, line in enumerate(completion_lines[:10]):  # Show first 10 lines
        print(f"  {i+1:2d}: {line}")
    if len(completion_lines) > 10:
        print(f"  ... ({len(completion_lines) - 10} more lines)")
    
    print(f"\n🎉 JSONL generation test completed!")
    return output_file

def validate_jsonl_file(filename):
    """Validate the generated JSONL file"""
    print(f"\n🔍 Validating {filename}...")
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        print(f"📊 Total lines: {len(lines)}")
        
        valid_entries = 0
        content_types_found = []
        
        for i, line in enumerate(lines):
            try:
                entry = json.loads(line.strip())
                
                # Check required fields
                if 'prompt' in entry and 'completion' in entry:
                    valid_entries += 1
                    
                    # Extract content type from prompt
                    prompt = entry['prompt']
                    if 'text/plain' in prompt:
                        content_types_found.append('text/plain')
                    elif 'text/html' in prompt:
                        content_types_found.append('text/html')
                    elif 'multipart/alternative' in prompt:
                        content_types_found.append('multipart/alternative')
                    elif 'multipart/mixed' in prompt:
                        content_types_found.append('multipart/mixed')
                    elif 'multipart/parallel' in prompt:
                        content_types_found.append('multipart/parallel')
                    
                    # Check completion structure
                    completion = entry['completion']
                    if '[HEADERS]' in completion and '[BODY]' in completion and '<END>' in completion:
                        print(f"  ✓ Entry {i+1}: Valid structure")
                    else:
                        print(f"  ⚠️ Entry {i+1}: Missing required sections")
                
            except json.JSONDecodeError as e:
                print(f"  ❌ Entry {i+1}: JSON decode error - {e}")
        
        print(f"\n📈 Validation Results:")
        print(f"  ✓ Valid entries: {valid_entries}/{len(lines)}")
        print(f"  ✓ Content types found: {set(content_types_found)}")
        
        if valid_entries == len(lines):
            print(f"  🎉 All entries are valid!")
        else:
            print(f"  ⚠️ Some entries have issues")
            
    except FileNotFoundError:
        print(f"  ❌ File {filename} not found")

if __name__ == "__main__":
   
    output_file = test_jsonl_from_email_test(20, 30)  # Default: process emails 1-20
    validate_jsonl_file(output_file)
