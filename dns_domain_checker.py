#!/usr/bin/env python3
"""
DNS Domain Checker for DMARC and SPF
Checks domains for DMARC and SPF records to ensure they meet requirements.
"""

import dns.resolver
import dns.exception
import random
import re
from typing import List, Dict, Tuple, Optional

class DNSDomainChecker:
    """DNS checker for DMARC and SPF records"""
    
    def __init__(self):
        self.resolver = dns.resolver.Resolver()
        self.resolver.timeout = 5
        self.resolver.lifetime = 10
    
    def check_spf_record(self, domain: str) -> Dict[str, any]:
        """Check SPF record for domain"""
        try:
            # Check for SPF record
            txt_records = self.resolver.resolve(domain, 'TXT')
            
            spf_info = {
                'has_spf': False,
                'spf_record': None,
                'spf_policy': 'none',
                'spf_mechanisms': [],
                'allows_all': False,
                'status': 'unknown'
            }
            
            for record in txt_records:
                txt_data = str(record).strip('"')
                if txt_data.startswith('v=spf1'):
                    spf_info['has_spf'] = True
                    spf_info['spf_record'] = txt_data
                    
                    # Parse SPF mechanisms
                    mechanisms = txt_data.split()[1:]  # Skip v=spf1
                    spf_info['spf_mechanisms'] = mechanisms
                    
                    # Check for +all, ~all, -all
                    if '+all' in mechanisms:
                        spf_info['allows_all'] = True
                        spf_info['spf_policy'] = 'pass'
                        spf_info['status'] = 'pass'
                    elif '~all' in mechanisms:
                        spf_info['spf_policy'] = 'softfail'
                        spf_info['status'] = 'softfail'
                    elif '-all' in mechanisms:
                        spf_info['spf_policy'] = 'fail'
                        spf_info['status'] = 'fail'
                    else:
                        spf_info['spf_policy'] = 'neutral'
                        spf_info['status'] = 'neutral'
                    
                    break
            
            return spf_info
            
        except dns.exception.DNSException:
            return {
                'has_spf': False,
                'spf_record': None,
                'spf_policy': 'none',
                'spf_mechanisms': [],
                'allows_all': False,
                'status': 'no_record'
            }
    
    def check_dmarc_record(self, domain: str) -> Dict[str, any]:
        """Check DMARC record for domain"""
        try:
            # Check for DMARC record
            dmarc_domain = f"_dmarc.{domain}"
            txt_records = self.resolver.resolve(dmarc_domain, 'TXT')
            
            dmarc_info = {
                'has_dmarc': False,
                'dmarc_record': None,
                'dmarc_policy': 'none',
                'dmarc_pct': 100,
                'dmarc_rua': None,
                'dmarc_ruf': None,
                'status': 'unknown'
            }
            
            for record in txt_records:
                txt_data = str(record).strip('"')
                if txt_data.startswith('v=DMARC1'):
                    dmarc_info['has_dmarc'] = True
                    dmarc_info['dmarc_record'] = txt_data
                    
                    # Parse DMARC policy
                    if 'p=none' in txt_data:
                        dmarc_info['dmarc_policy'] = 'none'
                        dmarc_info['status'] = 'none'
                    elif 'p=quarantine' in txt_data:
                        dmarc_info['dmarc_policy'] = 'quarantine'
                        dmarc_info['status'] = 'quarantine'
                    elif 'p=reject' in txt_data:
                        dmarc_info['dmarc_policy'] = 'reject'
                        dmarc_info['status'] = 'reject'
                    
                    # Parse percentage
                    pct_match = re.search(r'pct=(\d+)', txt_data)
                    if pct_match:
                        dmarc_info['dmarc_pct'] = int(pct_match.group(1))
                    
                    # Parse RUA and RUF
                    rua_match = re.search(r'rua=([^;]+)', txt_data)
                    if rua_match:
                        dmarc_info['dmarc_rua'] = rua_match.group(1)
                    
                    ruf_match = re.search(r'ruf=([^;]+)', txt_data)
                    if ruf_match:
                        dmarc_info['dmarc_ruf'] = ruf_match.group(1)
                    
                    break
            
            return dmarc_info
            
        except dns.exception.DNSException:
            return {
                'has_dmarc': False,
                'dmarc_record': None,
                'dmarc_policy': 'none',
                'dmarc_pct': 100,
                'dmarc_rua': None,
                'dmarc_ruf': None,
                'status': 'no_record'
            }
    
    def check_domain_compliance(self, domain: str) -> Dict[str, any]:
        """Check if domain meets requirements for email generation"""
        
        print(f"🔍 Checking domain: {domain}")
        
        # Check SPF
        spf_info = self.check_spf_record(domain)
        print(f"  📧 SPF: {spf_info['status']} ({spf_info['spf_policy']})")
        
        # Check DMARC
        dmarc_info = self.check_dmarc_record(domain)
        print(f"  🛡️ DMARC: {dmarc_info['status']} ({dmarc_info['dmarc_policy']})")
        
        # Determine compliance
        compliance = {
            'domain': domain,
            'spf': spf_info,
            'dmarc': dmarc_info,
            'is_compliant': False,
            'compliance_reason': '',
            'recommendation': ''
        }
        
        # Check compliance rules
        if dmarc_info['dmarc_policy'] == 'reject':
            compliance['compliance_reason'] = 'DMARC policy is reject (strict)'
            compliance['recommendation'] = 'Use domain with DMARC none or quarantine'
        elif spf_info['status'] in ['pass', 'softfail', 'fail']:
            compliance['is_compliant'] = True
            compliance['compliance_reason'] = f'DMARC: {dmarc_info["dmarc_policy"]}, SPF: {spf_info["status"]}'
            compliance['recommendation'] = 'Domain is suitable for email generation'
        else:
            compliance['compliance_reason'] = 'No valid SPF record found'
            compliance['recommendation'] = 'Domain needs SPF record for email generation'
        
        print(f"  ✅ Compliance: {compliance['is_compliant']}")
        print(f"  💡 Reason: {compliance['compliance_reason']}")
        
        return compliance
    
    def get_compliant_domains(self, domains: List[str]) -> List[Dict[str, any]]:
        """Get list of compliant domains"""
        
        print(f"🔍 Checking {len(domains)} domains for compliance...")
        print("=" * 60)
        
        compliant_domains = []
        
        for domain in domains:
            try:
                compliance = self.check_domain_compliance(domain)
                if compliance['is_compliant']:
                    compliant_domains.append(compliance)
                print()  # Empty line for readability
            except Exception as e:
                print(f"❌ Error checking {domain}: {e}")
                print()
        
        print(f"✅ Found {len(compliant_domains)} compliant domains out of {len(domains)}")
        return compliant_domains
    
    def extract_domains_from_text(self, text: str) -> List[str]:
        """Extract domains from text"""
        domain_pattern = r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}\b'
        domains = re.findall(domain_pattern, text)
        return list(set(domains))  # Remove duplicates
    
    def get_random_compliant_domain(self, domains: List[str]) -> Optional[str]:
        """Get a random compliant domain"""
        compliant_domains = self.get_compliant_domains(domains)
        
        if compliant_domains:
            random_domain = random.choice(compliant_domains)
            return random_domain['domain']
        
        return None

def test_dns_checker():
    """Test the DNS checker with sample domains"""
    
    print("🧪 Testing DNS Domain Checker")
    print("=" * 50)
    
    checker = DNSDomainChecker()
    
    # Test domains
    test_domains = [
        'gmail.com',
        'outlook.com',
        'yahoo.com',
        'example.com',
        'test.com',
        'google.com',
        'microsoft.com',
        'amazon.com'
    ]
    
    print(f"📋 Testing domains: {', '.join(test_domains)}")
    print()
    
    # Check each domain
    compliant_domains = checker.get_compliant_domains(test_domains)
    
    print("\n📊 Summary:")
    print("=" * 30)
    print(f"Total domains tested: {len(test_domains)}")
    print(f"Compliant domains: {len(compliant_domains)}")
    print(f"Compliance rate: {len(compliant_domains)/len(test_domains)*100:.1f}%")
    
    if compliant_domains:
        print(f"\n✅ Compliant domains:")
        for domain_info in compliant_domains:
            domain = domain_info['domain']
            spf_status = domain_info['spf']['status']
            dmarc_policy = domain_info['dmarc']['dmarc_policy']
            print(f"  - {domain} (SPF: {spf_status}, DMARC: {dmarc_policy})")
    
    return compliant_domains

def main():
    """Main function"""
    
    print("🎯 DNS Domain Checker for Email Generation")
    print("=" * 60)
    
    # Test the checker
    compliant_domains = test_dns_checker()
    
    print(f"\n🚀 Usage Examples:")
    print("=" * 30)
    print("1. Check single domain:")
    print("   checker = DNSDomainChecker()")
    print("   compliance = checker.check_domain_compliance('example.com')")
    print()
    print("2. Get compliant domains from list:")
    print("   domains = ['gmail.com', 'outlook.com', 'test.com']")
    print("   compliant = checker.get_compliant_domains(domains)")
    print()
    print("3. Get random compliant domain:")
    print("   random_domain = checker.get_random_compliant_domain(domains)")
    print()
    print("4. Extract domains from text:")
    print("   text = 'Contact us at support@example.com or visit www.test.com'")
    print("   domains = checker.extract_domains_from_text(text)")

if __name__ == "__main__":
    main()
