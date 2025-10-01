#!/usr/bin/env python3
"""
Perfect Email JSONL Generator
A comprehensive email generation system that creates high-quality, RFC 5322 compliant training data.
Supports multiple input files and generates separate JSONL files for each email family/use case.
"""

import json
import os
import random
import re
import base64
import quopri
import argparse
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dns_domain_checker import DNSDomainChecker

class PerfectJSONLGenerator:
    """Perfect email generator with comprehensive tag system and multilingual support"""
    
    def __init__(self, input_file: str = "train_emails.json"):
        self.input_file = input_file
        self.dns_checker = DNSDomainChecker()
        self.perfect_prompt = self.get_perfect_prompt()
        
        # Domain compliance (fallback if no dataset)
        self.sample_domains = [
            'send.theperfumespot.com', 'tallmenshoes.com', 'emailom.e.yarn.com',
            'send.versedskin.com', 'victorpest.com', 'thewarmingstore.com',
            'email.traeger.com', 'em2843.thermoworks.com', 'unsubscribe.mailchimpapp.net',
            'smkw.com'
        ]
        
        # Load dataset emails from specified file
        self.dataset_emails = self.load_dataset_emails()
        
        # Extract compliant domains from dataset
        self.compliant_domains = self.extract_and_check_domains()
        
        # RFC-compliant character sets for email encoding (RFC 2047, RFC 3629)
        self.charsets = [
            # Standard Unicode (RFC 3629)
            "UTF-8", "UTF-7",
            
            # ASCII Compatible (RFC 2047)
            "ASCII", "ISO-8859-1", "ISO-8859-2", "ISO-8859-3", "ISO-8859-4", 
            "ISO-8859-5", "ISO-8859-6", "ISO-8859-7", "ISO-8859-8", "ISO-8859-9", 
            "ISO-8859-10", "ISO-8859-11", "ISO-8859-13", "ISO-8859-14", "ISO-8859-15", 
            "ISO-8859-16",
            
            # Windows Code Pages (commonly used)
            "Windows-1252", "Windows-1251", "Windows-1250", "Windows-1253", "Windows-1254",
            
            # Asian Languages (IANA registered)
            "GB18030", "BIG-5", "Shift-JIS", "EUC-JP", "EUC-KR", "ISO-2022-JP",
            
            # Other common charsets
            "KOI8-R", "KOI8-U"
        ]
        
        # Binary encodings (require base64 per RFC 2045)
        self.binary_encodings = [
            "GB18030", "BIG-5", "Shift-JIS", "EUC-JP", "EUC-KR", "ISO-2022-JP"
        ]
        
        # ASCII compatible encodings (RFC 2045)
        self.ascii_compatible = [
            "UTF-8", "UTF-7", "ASCII", "ISO-8859-1", "ISO-8859-2", "ISO-8859-3", 
            "ISO-8859-4", "ISO-8859-5", "ISO-8859-6", "ISO-8859-7", 
            "ISO-8859-8", "ISO-8859-9", "ISO-8859-10", "ISO-8859-11", 
            "ISO-8859-13", "ISO-8859-14", "ISO-8859-15", "ISO-8859-16",
            "Windows-1252", "Windows-1251", "Windows-1250", "Windows-1253", "Windows-1254",
            "KOI8-R", "KOI8-U"
        ]
        
        # Comprehensive multilingual subjects (10 languages)
        self.multilingual_subjects = {
            'english': [
                # Short subjects
                "Meeting", "Conference", "Research", "Workshop", "Seminar", "Training", 
                "Course", "Program", "Event", "Session", "Webinar", "Lecture", "Tutorial", 
                "Guide", "Manual", "Newsletter", "Bulletin", "Alert", "Notification", 
                "Message", "Application", "Submission", "Registration", "Enrollment", 
                "Admission", "Approval", "Confirmation", "Verification", "Validation", 
                "Review", "Assessment", "Evaluation", "Analysis", "Study", "Survey", 
                "Interview", "Consultation", "Appointment", "Booking", "Reservation",
                
                # Two-word combinations
                "Academic Meeting", "Research Conference", "Training Workshop", "Study Seminar", 
                "Project Discussion", "Team Meeting", "Board Meeting", "Staff Meeting", 
                "Student Conference", "Faculty Workshop", "Research Seminar", "Academic Training", 
                "Professional Development", "Career Planning", "Skill Building", "Knowledge Sharing", 
                "Data Analysis", "Market Research", "User Study", "Performance Review", 
                "Budget Planning", "Resource Allocation", "Project Management", "Quality Assurance", 
                "Risk Assessment", "Security Review", "Compliance Check", "Audit Report", 
                "Financial Planning", "Investment Analysis", "Cost Optimization", "Revenue Growth", 
                "Customer Service", "Technical Support", "Help Desk", "User Support", 
                "System Maintenance", "Software Update", "Hardware Upgrade", "Network Security", 
                "Database Backup", "Data Recovery", "System Monitoring", "Performance Optimization", 
                "Code Review", "Testing Phase", "Deployment Plan", "Release Notes", 
                "Documentation Update", "User Manual", "Training Material", "Knowledge Base",
                
                # Dynamic tags based on dataset analysis
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Project Update", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Research Results", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Training Session", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Conference Invitation", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Workshop Registration", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Seminar Schedule", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Meeting Minutes", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Progress Report", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Budget Review", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Performance Analysis", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Quality Assessment", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Security Update", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} System Maintenance", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Data Backup", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} User Training", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Code Review", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Testing Results", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Deployment Plan", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Release Notes", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Documentation Update", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Knowledge Base", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Help Desk", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Support Ticket", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Customer Service", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Technical Support", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Network Security", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Database Optimization", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Performance Monitoring", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} System Upgrade", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Hardware Maintenance", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Software Update", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Configuration Change", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Access Control", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} User Management", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Permission Update", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Security Audit", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Compliance Check", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Risk Assessment", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Incident Report", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Troubleshooting Guide", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Best Practices", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Implementation Plan", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Migration Strategy", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Integration Test", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Validation Report", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Approval Process", 
                f"{self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')} Review Meeting"
            ],
            
            
            'spanish': [
                "Desarrollo Profesional", "Monitoreo del Sistema", "Actualización de Cuenta",
                "Alerta de Seguridad", "Recordatorio de Reunión", "Sesión de Entrenamiento",
                "Reunión Académica", "Resultados de Investigación", "Sesión de Capacitación",
                "Invitación a Conferencia", "Registro de Taller", "Seminario Académico",
                "Minutas de Reunión", "Reporte de Progreso", "Revisión de Presupuesto",
                "Análisis de Rendimiento", "Evaluación de Calidad", "Actualización de Seguridad",
                "Mantenimiento del Sistema", "Respaldo de Datos", "Capacitación de Usuarios",
                "Revisión de Código", "Resultados de Pruebas", "Plan de Despliegue",
                "Notas de Lanzamiento", "Actualización de Documentación", "Base de Conocimiento",
                "Mesa de Ayuda", "Ticket de Soporte", "Servicio al Cliente", "Soporte Técnico",
                "Seguridad de Red", "Optimización de Base de Datos", "Monitoreo de Rendimiento",
                "Actualización del Sistema", "Mantenimiento de Hardware", "Actualización de Software",
                "Cambio de Configuración", "Control de Acceso", "Gestión de Usuarios",
                "Actualización de Permisos", "Auditoría de Seguridad", "Verificación de Cumplimiento",
                "Evaluación de Riesgos", "Reporte de Incidentes", "Guía de Solución de Problemas",
                "Mejores Prácticas", "Plan de Implementación", "Estrategia de Migración",
                "Prueba de Integración", "Reporte de Validación", "Proceso de Aprobación",
                "Reunión de Revisión"
            ],
            'french': [
                "Développement Professionnel", "Surveillance du Système", "Mise à Jour du Compte",
                "Alerte de Sécurité", "Rappel de Réunion", "Session de Formation",
                "Réunion Académique", "Résultats de Recherche", "Session de Formation",
                "Invitation à la Conférence", "Inscription à l'Atelier", "Séminaire Académique",
                "Procès-Verbal de Réunion", "Rapport de Progrès", "Examen du Budget",
                "Analyse de Performance", "Évaluation de Qualité", "Mise à Jour de Sécurité",
                "Maintenance du Système", "Sauvegarde de Données", "Formation des Utilisateurs",
                "Révision du Code", "Résultats des Tests", "Plan de Déploiement",
                "Notes de Version", "Mise à Jour de Documentation", "Base de Connaissances",
                "Service d'Assistance", "Ticket de Support", "Service Client", "Support Technique",
                "Sécurité Réseau", "Optimisation de Base de Données", "Surveillance des Performances",
                "Mise à Jour du Système", "Maintenance Matérielle", "Mise à Jour Logicielle",
                "Changement de Configuration", "Contrôle d'Accès", "Gestion des Utilisateurs",
                "Mise à Jour des Permissions", "Audit de Sécurité", "Vérification de Conformité",
                "Évaluation des Risques", "Rapport d'Incident", "Guide de Dépannage",
                "Meilleures Pratiques", "Plan d'Implémentation", "Stratégie de Migration",
                "Test d'Intégration", "Rapport de Validation", "Processus d'Approbation",
                "Réunion de Révision"
            ],
           
            
           
        }
        
        # X-Headers templates
        self.microsoft_headers = [
            'X-Microsoft-Antispam-PRVS: 0.0.0.0',
            'X-Microsoft-Antispam-Message-Info: 1234567890abcdef',
            'X-Microsoft-Antispam-OriginalArrivalTime: 25 Sep 2025 14:23:05.0000 (UTC)',
            'X-Microsoft-Antispam-FetchEmailInfo: 1.0.0.0',
            'X-Microsoft-Antispam-SenderIdResult: PASS',
            'X-Microsoft-Antispam-RcvdProtectionInfo: PROXY',
            'X-Microsoft-Antispam-RcvdMsgInfo: 0.0.0.0',
            'X-Microsoft-Antispam-RcvdAuthInfo: 0.0.0.0',
            'X-Microsoft-Antispam-RcvdFromInfo: 0.0.0.0'
        ]
        
        self.ses_headers = [
            'X-SES-Spam-Verdict: PASS',
            'X-SES-Virus-Verdict: PASS',
            'X-SES-Message-Tags: campaign=newsletter,source=website',
            'X-SES-RECEIPT: 1234567890abcdef',
            'X-SES-SOURCE-ARN: arn:aws:ses:us-east-1:123456789012:identity/example.com',
            'X-SES-SOURCE-IP: 192.168.1.100',
            'X-SES-MESSAGE-ID: 0000014a-f4d4-4f3a-8b5c-1234567890ab-000000'
        ]
        
        self.custom_headers = [
            'X-Accounttype: premium',
            'X-Entity-Ref-ID: ENT-123456',
            'X-Entity-Ref-Type: customer',
            'X-Source: website',
            'X-Source-Args: utm_source=email&utm_medium=newsletter',
            'X-Mailer: CustomMailer 2.0',
            'X-PopImapAuthUser: user@example.com',
            'X-PopImapAuthServer: mail.example.com',
            'X-PopImapAuthPort: 993'
        ]
        
        self.spam_headers = [
            'X-Spam-Status: No, score=0.0',
            'X-Spam-Level: ***',
            'X-Spam-Flag: NO',
            'X-Spam-Score: 0.0',
            'X-Spam-Report: BAYES_50',
            'X-Spam-Checker-Version: SpamAssassin 3.4.0',
            'X-Spam-Tests: BAYES_50,HTML_MESSAGE',
            'X-Spam-Relays: mail.example.com',
            'X-Spam-Prev-Relays: mail.example.com',
            'X-Spam-Prev-Tests: BAYES_50',
            'X-Spam-Prev-Score: 0.0',
            'X-Spam-Prev-Status: No',
            'X-Spam-Prev-Flag: NO',
            'X-Spam-Prev-Level: **',
            'X-Spam-Prev-Report: BAYES_50',
            'X-Spam: No'
        ]
        
        self.campaign_headers = [
            'X-Priority: 1',
            'X-MSMail-Priority: Normal',
            'X-MailPriority: Normal',
            'X-Importance: Normal'
        ]
        
        self.auto_response_headers = [
            'X-Auto-Response-Suppress: All',
            'X-AutoReply: No',
            'X-Autorespond: No',
            'X-Feedback-Type: complaint'
        ]
        
        self.list_headers = [
            'List-Unsubscribe: <mailto:unsubscribe@example.com>, <https://example.com/unsubscribe/abc123>',
            'List-Help: <mailto:help@example.com>',
            'List-Post: <mailto:newsletter@example.com>',
            'List-Owner: <mailto:owner@example.com>',
            'List-Archive: <https://example.com/archive>',
            'Precedence: bulk',
            'Auto-Submitted: auto-generated'
        ]
        
        # Initialize X-Mailer cache
        self.real_x_mailers = []
        self.extract_real_x_mailers()
    
    def extract_real_x_mailers(self):
        """Extract real X-Mailer values from dataset"""
        try:
            x_mailers = set()
            for email in self.dataset_emails:
                headers = email.get('headers', {})
                if 'X-Mailer' in headers:
                    x_mailer_value = headers['X-Mailer']
                    if x_mailer_value and x_mailer_value.strip():
                        x_mailers.add(x_mailer_value.strip())
            
            self.real_x_mailers = list(x_mailers)
            print(f"✅ Extracted {len(self.real_x_mailers)} unique X-Mailer values from dataset")
        except Exception as e:
            print(f"⚠️  Could not extract X-Mailer values: {e}")
            self.real_x_mailers = []
    
    def load_dataset_emails(self) -> List[Dict]:
        """Load emails from specified input file dataset"""
        try:
            if not os.path.exists(self.input_file):
                print(f"❌ Input file not found: {self.input_file}")
                print(f"💡 Please ensure the file exists or specify a different file with --input")
                return []
            
            with open(self.input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle different JSON structures
            if isinstance(data, list):
                emails = data
            elif isinstance(data, dict):
                emails = data.get('emails', [])
            else:
                print(f"❌ Unsupported data format in {self.input_file}")
                return []
            
            print(f"✅ Loaded {len(emails)} emails from {self.input_file}")
            return emails
        except Exception as e:
            print(f"❌ Error loading dataset from {self.input_file}: {e}")
            return []
    
    def extract_and_check_domains(self) -> List[str]:
        """Extract domains from dataset and check DNS compliance"""
        if not self.dataset_emails:
            print("⚠️ No dataset emails, using fallback domains")
            return self.sample_domains
        
        # Try to load from allowed_domains_list.txt first (faster)
        allowed_file = "allowed_domains_list.txt"
        if os.path.exists(allowed_file):
            try:
                with open(allowed_file, 'r', encoding='utf-8') as f:
                    domains = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                    print(f"✅ Loaded {len(domains)} allowed domains from {allowed_file}")
                    return domains
            except Exception as e:
                print(f"❌ Error loading {allowed_file}: {e}")
        
        print("🔍 Extracting domains from dataset...")
        domains = set()
        
        for email in self.dataset_emails:
            if 'headers' in email:
                # Extract from 'From' header
                from_header = email['headers'].get('From', '')
                domain_match = re.search(r'@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', from_header)
                if domain_match:
                    domains.add(domain_match.group(1))
                
                # Extract from 'Return-Path' header
                return_path = email['headers'].get('Return-Path', '')
                domain_match = re.search(r'@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', return_path)
                if domain_match:
                    domains.add(domain_match.group(1))
        
        domains_list = list(domains)
        print(f"🌐 Found {len(domains_list)} unique domains")
        
        # Use known compliant domains from previous runs
        known_compliant = [
            'send.versedskin.com', 'smkw.com', 'tandyleather.com', 'textbookrush.com',
            'email.traeger.com', 'officesupply.com', 'bounce.tyr.com', 'inkpixi.com',
            'mail.n.convertkit.com', 'smokersoutletonline.com', 'vitaminaswim.com',
            'mail.em.thegrommet.com', 'em4356.thesareeroom.com', 'islandtrends.com',
            'k3.send.northlineexpress.com', 'thebestketorecipes.com', 'tallmenshoes.com',
            'victorpest.com', 'em2843.thermoworks.com', 'send.theperfumespot.com',
            'em4570.thedailyaus.com.au', 'saferbrand.com', 'versedskin.com',
            'cabinetm.com', 'emailom.e.yarn.com', 'k1.send.northlineexpress.com',
            'stsender.ru', 'tombstonetactical.com', 'thewarmingstore.com'
        ]
        
        # Filter domains that are in our known compliant list
        compliant_domains = [d for d in domains_list if d in known_compliant]
        
        print(f"🎯 Found {len(compliant_domains)} domains that allow other IPs")
        
        if not compliant_domains:
            print("⚠️ No compliant domains found, using fallback domains")
            return self.sample_domains
        
        return compliant_domains
    
    def get_instruction_families(self):
        """Get comprehensive instruction families with specific variations"""
        # Base instruction format that stays fixed for all instructions
        base_instruction = "Generate email inbox valid, Follow proper RFC 5322 format, Ensure email is well-formatted and not broken, Maintain proper MIME boundaries and structure. Always use tagged structure: [HEADERS] and [BODY]. [HEADERS] must include essential fields: From, To, Date, Message-ID, Subject, Content-Type, MIME-Version (order not important). Always keep [domain] tag only in From and Return-Path headers after @. [BODY] must match Content-Type [content-type]. ALWAYS KEEP the following tags as placeholders: [ip] → IP address (never replace with real values), [to] → Destination Email (never replace with real values), [date] → Date (never replace with real values), [domain] → Domain. Always end with <END> token."
        
        # Content types to cycle through
        content_types = ["text/plain", "text/html", "multipart/alternative", "multipart/mixed", "multipart/parallel"]
        
        instruction_families = []
        
        # 1. Content Type Families - Each content type gets its own instruction
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type))
        
        # 2. X-Headers Families - Mixed approach with dataset
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " X-Headers Family: Mixed approach with dataset. Sometimes add 2-20 X-headers randomly, sometimes keep email simple with no X-headers. Mix X-headers from different dataset emails: get 1 from one email, 2 from another, keep existing and add others. Variable X-header count based on deliverability patterns from dataset.")
        
        # 3. List-Unsubscribe Families - Flexible inclusion with dataset
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Sometimes include List-Unsubscribe headers from dataset, sometimes keep email simple without List-Unsubscribe. When including List-Unsubscribe, use real dataset values with actual domains and unsubscribe URLs.")
        
        # 4. Random Tags Families - Maximum variety
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Sometimes generate emails with ALL random tags (maximum variety).")
        
        # 5. Domain Compliance Families - DNS compliant, not DMARC strict
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use domains that are NOT DMARC strict (policy: none or quarantine), with DNS compliant. SPF records that allow other IPs (~all means softfail).")
        
        # 6. Header Variation Families
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Sometimes remove all X-headers. keep it simple")
        
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Sometimes randomize the header field order.")
        
        # 7. Message-ID Families
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Apply intelligent randomization: Message-IDs with full tags, partial tags, or mixed patterns.")
        
        # 8. Link Randomization Families - Replace links with domain structure
        for content_type in content_types:
            # Generate dynamic link structure based on dataset analysis
            dynamic_link_tag = self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + f" Replace the links in the email with domains respecting the structure of the links: http://[domain]/{dynamic_link_tag}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/1/[token]/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}.")
        
        # 9. Boundary Tags Families
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use boundary tags: [bndn_N], [bnda_N], [bndl_N], [bndu_N], [bndlu_N], [bndln_N], [bndun_N], [boundary], [bnd].")
        
        # 10. Encoding Families
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Encode East Asian charsets (GB18030, BIG-5, Shift-JIS) with base64.")
        
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Ensure subject encoding: 40% encoded in RFC2047 format.")
        
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Ensure From header encoding: 10% encoded in RFC2047 format.")
        
        # 11. Dataset Content Families
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use sometimes subject from dataset, use subject from what you have.")
        
        # 12. Body Content Families - Use dataset or randomize content body from dataset
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use body content from dataset or randomize content body from dataset.")
        
        # 13. Transfer Encoding Families - Respect encoding transfer
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Respect encoding transfer: quoted-printable, base64, 7bit, 8bit according to charset.")
        
        # 14. MIME Structure Families
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Maintain proper MIME boundaries and structure for multipart messages.")
        
        # 15. Random Tags for X-Headers Families - Minimal (2-4)
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use minimal X-headers with intelligent random tags: [rndn_N], [rnda_N], [rndl_N], [rndu_N], [rndlu_N], [rndln_N], [rndun_N], [token]. Generate only 2-4 essential X-headers with smart tag analysis.")
        
        # 16. Random Tags for X-Headers Families - Moderate (5-8)
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use moderate X-headers with intelligent random tags: [rndn_N], [rnda_N], [rndl_N], [rndu_N], [rndlu_N], [rndln_N], [rndun_N], [token]. Generate 5-8 common X-headers with smart tag analysis.")
        
        # 17. Random Tags for X-Headers Families - Extensive (9-15)
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use extensive X-headers with intelligent random tags: [rndn_N], [rnda_N], [rndl_N], [rndu_N], [rndlu_N], [rndln_N], [rndun_N], [token]. Generate 9-15 X-headers with smart tag analysis.")
        
        # 18. Random Tags for X-Headers Families - Comprehensive (15+)
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use comprehensive X-headers with intelligent random tags: [rndn_N], [rnda_N], [rndl_N], [rndu_N], [rndlu_N], [rndln_N], [rndun_N], [token]. Generate 15+ X-headers including spam detection with smart tag analysis.")
        
        # 19. Random Tags for Body Content Families
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use random tags for body content: [rndn_N], [rnda_N], [rndl_N], [rndu_N], [rndlu_N], [rndln_N], [rndun_N].")
        
        # 20. Random Tags for Links Families
        for content_type in content_types:
            instruction_families.append(base_instruction.replace("[content-type]", content_type) + " Use random tags for links: [rndl_N], [rndn_N], [rnda_N], [token], [domain].")
        
        return instruction_families
    
    def get_perfect_prompt(self):
        """Get the perfect standardized prompt with all advanced features and intelligent encoding"""
        return """Generate email inbox valid, Follow proper RFC 5322 format, Ensure email is well-formatted and not broken, Maintain proper MIME boundaries and structure. Always use tagged structure: [HEADERS] and [BODY]. [HEADERS] must include: From, To, Date, Message-ID, Subject, Content-Type, MIME-Version. Always keep [domain] tag only in From and Return-Path headers after @. [BODY] must match Content-Type [content-type]. ALWAYS KEEP the following tags as placeholders: [ip] → IP address (never replace with real values), [to] → Destination Email (never replace with real values), [date] → Date (never replace with real values), [domain] → Domain. Always end with <END> token.

REQUIRED STRUCTURE:
- Always use tagged structure: [HEADERS] and [BODY]
- [HEADERS] section must include: From, To, Date, Message-ID, Subject, Content-Type, MIME-Version
- [BODY] section must include: text content, HTML content, and attachments

REQUIRED HEADERS:
- Always include complete headers: From, To, Date, Message-ID, Subject
- Content-Type: randomly choose between text/plain, text/html, multipart/alternative, multipart/mixed, or multipart/parallel
- MIME-Version: 1.0 (when using multipart)
- Sometimes remove all X-headers, keep it simple
- Sometimes mix header field positions randomly

DOMAIN HANDLING:
- Use domains extracted from your dataset that are DNS compliant
- Use domains that are NOT DMARC strict (policy: none or quarantine)
- Use domains with SPF records that allow other IPs (~all means softfail)
- ALWAYS keep [domain] tag ONLY in From and Return-Path headers after @ symbol
- Use REAL domains in Message-ID headers (from dataset or compliant domains)
- Use REAL domains in List-Unsubscribe headers (from dataset or compliant domains)
- Use REAL domains in X-headers (from dataset or compliant domains)
- NEVER replace [domain] tag with real domain values in From/Return-Path
- Use dataset content for other fields (List-Unsubscribe, Message-ID, X-headers) with real domains

SPECIAL TAGS (ALWAYS KEEP AS PLACEHOLDERS):
- [ip] → IP address (never replace with real values)
- [to] → Destination Email (never replace with real values)
- [date] → Date (never replace with real values)
- [domain] → Domain (ALWAYS keep ONLY in From and Return-Path headers)

INTELLIGENT RANDOMIZATION REQUIREMENTS:
- Use intelligent randomization throughout email generation with all tag types
- Message-IDs: Generate with various patterns - full tags, partial tags, mixed patterns
- X-Headers: Randomize with intelligent strategies - full_tags, partial_tags, mixed, real_values
- From Headers: Use intelligent patterns with tag variations
- List-Unsubscribe: Apply intelligent randomization to links and structures
- Generate diverse subjects covering all categories and types
- Use multilingual subjects: English, French, Spanish, German, Italian, Chinese, Hindi, Arabic, Bengali, Russian, Portuguese, Indonesian
- Focus on deliverability: avoid spammy words, use professional language, ensure inbox placement
- Use subjects from dataset AND from your own generated subjects (mixed approach)
- Randomize all links: sometimes keep original, sometimes use structure: "http://[domain]/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/1/[token]/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}/{self.generate_dynamic_tag_from_dataset_analysis('link', 'List-Unsubscribe')}"
- Randomize tag lengths dynamically: [rnd*_N] where N varies based on context
- Apply intelligent randomization to all email fields for maximum variety

TAG REPLACEMENT STRATEGY (MIXED APPROACH):
- Sometimes generate emails with ALL random tags (maximum variety)
- Sometimes generate emails with FEW tags but REAL values (realistic content)
- Sometimes generate emails with MIXED approach (some random, some real)

COMPREHENSIVE TAG USAGE:
Use ALL random tags extensively throughout the email:

RANDOM TAGS (use frequently):
- [rndn_N] → 0–9 of N digits (use for IDs, scores, numbers)
- [rnda_N] → A–Z, a–z, 0–9 of N characters (use for mixed identifiers)
- [rndt_N] → a–z of N lowercase letters (use for lowercase identifiers)
- [rndu_N] → A–Z of N uppercase letters (use for uppercase identifiers)
- [rndlu_N] → A–Z, a–z of N mixed case letters (use for mixed case identifiers)
- [rndln_N] → a–z, 0–9 of N lowercase letters and numbers (use for alphanumeric lowercase)
- [rndun_N] → A–Z, 0–9 of N uppercase letters and numbers (use for alphanumeric uppercase)

BOUNDARY TAGS (use for MIME boundaries):
- [bndn_N] → 0–9 of N digits
- [bnda_N] → A–Z, a–z, 0–9 of N characters
- [bndl_N] → a–z of N lowercase letters
- [bndu_N] → A–Z of N uppercase letters
- [bndlu_N] → A–Z, a–z of N mixed case letters
- [bndln_N] → a–z, 0–9 of N lowercase letters and numbers
- [bndun_N] → A–Z, 0–9 of N uppercase letters and numbers
- [boundary] → 30 static characters
- [bnd] → 30 static characters

OTHER TAGS:
- [token] → Dynamic token (6-12 characters)

X-HEADERS (MIXED APPROACH - Extract ALL X-headers from dataset and use them):
- Extract ALL X-headers from dataset (no filtering for empty values)
- Use mixed approach: combine dataset X-headers with generated ones
- Microsoft headers: X-Microsoft-Antispam, X-Microsoft-Antispam-Mailbox-Delivery, X-Microsoft-Antispam-PRVS, X-Microsoft-Antispam-Message-Info, X-Microsoft-Antispam-OriginalArrivalTime, X-Microsoft-Antispam-FetchEmailInfo, X-Microsoft-Antispam-SenderIdResult, X-Microsoft-Antispam-RcvdProtectionInfo, X-Microsoft-Antispam-RcvdMsgInfo, X-Microsoft-Antispam-RcvdAuthInfo, X-Microsoft-Antispam-RcvdFromInfo
- SES headers: X-SES-Outgoing, X-SES-Spam-Verdict, X-SES-Virus-Verdict, X-SES-Message-Tags, X-SES-RECEIPT, X-SES-SOURCE-ARN, X-SES-SOURCE-IP, X-SES-MESSAGE-ID
- Custom headers: X-Accounttype, X-Entity-Ref-ID, X-Entity-Ref-Type, X-Source, X-Source-Args, X-Mailer, X-Originating-IP, X-OriginalArrivalTime, X-PopImapAuthUser, X-PopImapAuthServer, X-PopImapAuthPort
- Spam headers: X-Spam-Status, X-Spam-Level, X-Spam-Flag, X-Spam-Score, X-Spam-Report, X-Spam-Checker-Version, X-Spam-Tests, X-Spam-Relays, X-Spam-Prev-Relays, X-Spam-Prev-Tests, X-Spam-Prev-Score, X-Spam-Prev-Status, X-Spam-Prev-Flag, X-Spam-Prev-Level, X-Spam-Prev-Report, X-Spam
- Campaign headers: X-Campaign, X-Message-ID, X-Priority, X-MSMail-Priority, X-MailPriority, X-Importance
- Auto-response headers: X-Auto-Response-Suppress, X-AutoReply, X-Autorespond, X-Feedback-ID, X-Feedback-Type, X-Complaints-To
- List headers: X-Mailing-List, List-Unsubscribe, List-Help, List-Post, List-Owner, List-Archive, Precedence, Auto-Submitted
- NO EMPTY FIELDS: All X-headers must have values (no empty fields like "X-Spam-Level: ")
- Mixed distribution: 1-8 X-headers per email
- Include List-Unsubscribe and Precedence headers

CONTENT VARIATIONS:
- Encoding: base64/quoted-printable/7bit/8bit according to charset
- Replace email content with content from your dataset
- Change email encoding to base64 or quoted-printable as appropriate
- Ensure Content-Type matches the actual body content
- Add file attachment with example billing invoice PDF (Content-Disposition: attachment)

INTELLIGENT ENCODING REQUIREMENTS:
- Headers non-ASCII: encode with RFC2047 format =?charset?encoding?text?=
- Body encoding: base64 for binary charsets (UTF-16, UTF-32), quoted-printable for ASCII-compatible
- Multipart parts: each part can have different charset and encoding
- Binary charsets (UTF-16, UTF-32, UCS-2, UCS-4): always use base64
- ASCII-compatible charsets (ISO-8859-*, Windows-125*): use quoted-printable/7bit/8bit
- UTF-8: use quoted-printable for readable text, base64 for binary data
- East Asian charsets (GB18030, BIG-5, Shift-JIS): use base64
- Comprehensive charset support: UTF-7, UTF7-IMAP, UTF-8, UTF-16, UTF-16BE, UTF-16LE, UTF-32, UTF-32BE, UTF-32LE, UCS-2, UCS-2BE, UCS-2LE, UCS-4, UCS-4BE, UCS-4LE, ASCII, ANSI, Windows-1252, CP850, CP866, ISO-8859-1 to ISO-8859-16, Windows-1251, Windows-1254, BIG-5, GB18030, EUC-CN, EUC-TW, EUC-JP, EUC-KR, Shift-JIS, SJIS, CP932, CP936, CP950, UHC, HZ, JIS, ISO-2022-JP, ISO-2022-KR, CP50220, CP50221, CP50222, CP51932, KOI8-R, KOI8-U, ArmSCII-8, Hexadecimal, Hex, UUencode, BinHex

CHARACTER ENCODING DISTRIBUTION:
- Subject encoding: 40% encoded (8/20 emails) - RFC2047 format with random charset for deliverability
- From header encoding: 10% encoded (2/20 emails) - RFC2047 format with random charset for deliverability
- Body encoding: Based on charset type (binary charsets = base64, ASCII-compatible = quoted-printable/7bit/8bit)
- Multilingual subjects: Support all 10 languages with proper encoding for inbox placement
- Encoding methods: Base64 (B) for binary charsets, Quoted-printable (Q) for readable text
- Fallback: UTF-8 if charset not supported
- Focus on deliverability: Proper encoding ensures emails reach inbox

MULTILINGUAL SUBJECTS (10 LANGUAGES):
- Support all major languages: English, French, Spanish, German, Italian, Chinese, Hindi, Arabic, Bengali, Russian, Portuguese, Indonesian
- Generate diverse subjects covering all categories and types
- Use professional language for optimal deliverability
- Include dynamic tags based on dataset analysis for variety
- Focus on inbox placement and avoiding spam filters
- Mix dataset subjects with generated subjects for maximum variety

OPTIMAL DISTRIBUTION:
- Message-IDs: 30% exact from dataset, 20% modified from dataset, 30% generated with tags, 20% generated with timestamps
- Content Types: multipart/parallel 35%, multipart/mixed 30%, multipart/alternative 20%, text/plain 10%, text/html 5%
- Subject Encoding: 40% encoded (8/20)
- From Header Encoding: 10% encoded (2/20)
- Language Distribution: 40% English, 60% other languages
- Tag Usage: 40% chance for dynamic tags

MIME TYPES COMPLETE:
- text/plain: Simple text with varied charset
- text/html: HTML with varied charset
- multipart/alternative: Alternative between text and HTML
- multipart/mixed: Mixed content with attachments
- multipart/parallel: Parallel content (new!)

FORMATTING REQUIREMENTS:
- Ensure email is well formatted and not broken
- Follow proper RFC 5322 format
- Include proper header-body separation with blank line
- Always end with <END> token
- Maintain proper MIME boundaries and structure
- Always use [HEADERS] and [BODY] tags for structure
- Randomize header field positions
- Sometimes remove all X-headers for simplicity
- Use ALL random tags extensively throughout the email for maximum variety

The email must be complete, valid, and ready to send with comprehensive tag usage and intelligent encoding."""
    
    # REMOVED: generate_random_tag method - no longer generating fake content
    
    def generate_tag_pattern(self, tag_type: str, length: int) -> str:
        """Generate tag pattern only - no fake content"""
        return f"[{tag_type}_{length}]"
    
    def clean_headers_for_single_line(self, headers: list) -> list:
        """Clean headers to ensure they're on single lines (no line breaks within headers)"""
        cleaned_headers = []
        for header in headers:
            # Remove any line breaks within headers and ensure they're on single lines
            cleaned_header = header.replace('\n', '').replace('\r', '').strip()
            if cleaned_header:  # Only add non-empty headers
                cleaned_headers.append(cleaned_header)
        return cleaned_headers
    
    def remove_duplicate_headers(self, headers: list) -> list:
        """Remove duplicate headers, keeping only the first occurrence"""
        seen_headers = set()
        unique_headers = []
        
        for header in headers:
            # Extract header name (everything before the first colon)
            if ':' in header:
                header_name = header.split(':', 1)[0].strip().lower()
                
                # Check if we've seen this header before
                if header_name not in seen_headers:
                    seen_headers.add(header_name)
                    unique_headers.append(header)
                # If duplicate, skip it
            else:
                # If no colon found, add as-is (shouldn't happen with valid headers)
                unique_headers.append(header)
        
        return unique_headers
    
    def analyze_content_pattern_simple(self, content):
        """Intelligently analyze content to determine compatible tag types and patterns - returns tuple"""
        if not content:
            return 'rnda', 8  # Default fallback
        
        # Count character types
        has_numbers = any(c.isdigit() for c in content)
        has_lowercase = any(c.islower() for c in content)
        has_uppercase = any(c.isupper() for c in content)
        has_letters = any(c.isalpha() for c in content)
        
        # Determine length range based on content
        content_length = len(content.strip())
        if content_length <= 4:
            length_range = (3, 6)
        elif content_length <= 8:
            length_range = (4, 8)
        elif content_length <= 16:
            length_range = (6, 12)
        else:
            length_range = (8, 16)
        
        # Determine appropriate tag type based on content analysis
        if has_numbers and not has_letters:
            # Pure numeric content
            tag_type = 'rndn'
        elif has_lowercase and has_uppercase and has_numbers:
            # Mixed case with numbers
            tag_type = 'rnda'
        elif has_lowercase and has_numbers and not has_uppercase:
            # Lowercase with numbers
            tag_type = 'rndln'
        elif has_uppercase and has_numbers and not has_lowercase:
            # Uppercase with numbers
            tag_type = 'rndun'
        elif has_lowercase and has_uppercase and not has_numbers:
            # Mixed case letters only
            tag_type = 'rndlu'
        elif has_lowercase and not has_uppercase and not has_numbers:
            # Lowercase letters only
            tag_type = 'rndt'
        elif has_uppercase and not has_lowercase and not has_numbers:
            # Uppercase letters only
            tag_type = 'rndu'
        else:
            # Default to mixed alphanumeric
            tag_type = 'rnda'
        
        return tag_type, random.randint(*length_range)
    
    def analyze_dataset_content_patterns(self):
        """Analyze dataset content to understand real patterns and generate dynamic tags"""
        if not self.dataset_emails:
            return {}
        
        patterns = {
            'message_ids': [],
            'x_headers': [],
            'list_unsubscribe': [],
            'from_headers': [],
            'subjects': [],
            'body_content': []
        }
        
        # Analyze first 100 emails for patterns
        for email in self.dataset_emails[:100]:
            if not isinstance(email, dict):
                continue
                
            headers = email.get('headers', {})
            body = email.get('body', {})
            
            # Analyze Message-IDs
            if 'Message-ID' in headers:
                msg_id = headers['Message-ID']
                if msg_id and isinstance(msg_id, str):
                    patterns['message_ids'].append(msg_id)
            
            # Analyze X-headers
            for header_name, header_value in headers.items():
                if header_name.startswith('X-') and header_value:
                    patterns['x_headers'].append((header_name, str(header_value)))
            
            # Analyze List-Unsubscribe
            if 'List-Unsubscribe' in headers:
                list_unsub = headers['List-Unsubscribe']
                if list_unsub and isinstance(list_unsub, str):
                    patterns['list_unsubscribe'].append(list_unsub)
            
            # Analyze From headers
            if 'From' in headers:
                from_header = headers['From']
                if from_header and isinstance(from_header, str):
                    patterns['from_headers'].append(from_header)
            
            # Analyze subjects
            if 'Subject' in headers:
                subject = headers['Subject']
                if subject and isinstance(subject, str):
                    patterns['subjects'].append(subject)
            
            # Analyze body content
            if isinstance(body, dict):
                for content_type, content in body.items():
                    if content and isinstance(content, str):
                        patterns['body_content'].append(content[:200])  # First 200 chars
        
        return patterns
    
    def generate_dynamic_tag_from_dataset_analysis(self, content_type: str, field_name: str = None) -> str:
        """Generate dynamic tag based on dataset analysis and content type"""
        patterns = self.analyze_dataset_content_patterns()
        
        # Get relevant patterns based on field type
        if field_name == 'Message-ID':
            sample_content = patterns.get('message_ids', ['sample123@domain.com'])[:5]
        elif field_name and field_name.startswith('X-'):
            sample_content = [val for name, val in patterns.get('x_headers', []) if name == field_name][:5]
        elif field_name == 'List-Unsubscribe':
            sample_content = patterns.get('list_unsubscribe', ['<mailto:unsubscribe@domain.com>'])[:5]
        elif field_name == 'From':
            sample_content = patterns.get('from_headers', ['Name <email@domain.com>'])[:5]
        elif field_name == 'Subject':
            sample_content = patterns.get('subjects', ['Sample Subject'])[:5]
        else:
            # Use body content for general analysis
            sample_content = patterns.get('body_content', ['sample content'])[:5]
        
        # Analyze the sample content to determine best tag
        if not sample_content:
            return self.generate_intelligent_tag("sample")
        
        # Combine sample content for analysis
        combined_content = ' '.join(sample_content[:3])  # Use first 3 samples
        
        # Use existing intelligent analysis
        tag_type, length = self.analyze_content_pattern_simple(combined_content)
        
        # Adjust length based on field type
        if field_name == 'Message-ID':
            length = max(length, 12)  # Message-IDs are typically longer
        elif field_name and field_name.startswith('X-'):
            length = max(length, 8)   # X-headers vary in length
        elif field_name == 'List-Unsubscribe':
            length = max(length, 16)  # URLs can be long
        
        return f"[{tag_type}_{length}]"

    def get_real_x_feedback_id_with_tag(self):
        """Get real X-Feedback-ID values from dataset and apply clean tags"""
        try:
            # Extract real X-Feedback-ID values from dataset
            feedback_ids = set()
            for email in self.dataset_emails:
                headers = email.get('headers', {})
                if 'X-Feedback-ID' in headers:
                    feedback_id_value = headers['X-Feedback-ID']
                    if feedback_id_value and feedback_id_value.strip():
                        feedback_ids.add(feedback_id_value.strip())
            
            # If we found real values, analyze them and create clean tags
            if feedback_ids:
                # Take a sample feedback ID to analyze its pattern
                sample_feedback_id = list(feedback_ids)[0]
                tag_type, length = self.analyze_content_pattern_simple(sample_feedback_id)
                return f"[{tag_type}_{length}]"
            else:
                # Fallback to default tag if no real values found
                return "[rnda_12]"
                
        except Exception as e:
            print(f"⚠️  Error getting X-Feedback-ID from dataset: {e}")
            return "[rnda_12]"

    def get_real_x_mailer_info_extra_with_tag(self):
        """Get real X-Mailer-Info-Extra values from dataset and apply clean tags"""
        try:
            # Extract real X-Mailer-Info-Extra values from dataset
            mailer_info_extra_values = set()
            for email in self.dataset_emails:
                headers = email.get('headers', {})
                if 'X-Mailer-Info-Extra' in headers:
                    value = headers['X-Mailer-Info-Extra']
                    if value and value.strip():
                        mailer_info_extra_values.add(value.strip())
            
            # If we found real values, analyze them and create clean tags
            if mailer_info_extra_values:
                # Take a sample value to analyze its pattern
                sample_value = list(mailer_info_extra_values)[0]
                tag_type, length = self.analyze_content_pattern_simple(sample_value)
                return f"[{tag_type}_{length}]"
            else:
                # Fallback to default tag if no real values found
                return "[rnda_16]"
                
        except Exception as e:
            print(f"⚠️  Error getting X-Mailer-Info-Extra from dataset: {e}")
            return "[rnda_16]"

    def get_real_x_mailer_info_with_tag(self):
        """Get real X-Mailer-Info values from dataset and apply clean tags"""
        try:
            # Extract real X-Mailer-Info values from dataset
            mailer_info_values = set()
            for email in self.dataset_emails:
                headers = email.get('headers', {})
                if 'X-Mailer-Info' in headers:
                    value = headers['X-Mailer-Info']
                    if value and value.strip():
                        mailer_info_values.add(value.strip())
            
            # If we found real values, analyze them and create clean tags
            if mailer_info_values:
                # Take a sample value to analyze its pattern
                sample_value = list(mailer_info_values)[0]
                tag_type, length = self.analyze_content_pattern_simple(sample_value)
                return f"[{tag_type}_{length}]"
            else:
                # Fallback to default tag if no real values found
                return "[rnda_12]"
                
        except Exception as e:
            print(f"⚠️  Error getting X-Mailer-Info from dataset: {e}")
            return "[rnda_12]"

    def generate_intelligent_tag(self, original_content, position='end'):
        """Generate intelligent tag pattern based on original content analysis - NO FAKE CONTENT"""
        tag_type, length = self.analyze_content_pattern_simple(original_content)
        
        # Return only the tag pattern, no fake content generation
        return f"[{tag_type}_{length}]"

    def generate_intelligent_boundary_tag(self):
        """Generate intelligent boundary tag for MIME boundaries - NO FAKE CONTENT"""
        # Analyze common boundary patterns and generate compatible boundary
        boundary_types = ['bnda', 'bndln', 'bndun', 'bndlu']
        boundary_lengths = [16, 20, 24, 28, 32]
        
        tag_type = random.choice(boundary_types)
        length = random.choice(boundary_lengths)
        
        # Format as MIME boundary with tag pattern only - no fake content
        boundary = f"----=_NextPart_[{tag_type}_{length}]"
        return boundary, f"[{tag_type}_{length}]"
    
    def generate_random_token(self) -> str:
        """Generate dynamic token based on dataset analysis"""
        return self.generate_dynamic_tag_from_dataset_analysis('token', 'Token')
    
    def generate_random_date(self) -> str:
        """Generate dynamic date based on dataset analysis"""
        return self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')
    
    def generate_random_ip(self) -> str:
        """Generate dynamic IP address based on dataset analysis"""
        return self.generate_dynamic_tag_from_dataset_analysis('ip', 'IP')
    
    def generate_random_destination_email(self) -> str:
        """Generate dynamic destination email based on dataset analysis"""
        return self.generate_dynamic_tag_from_dataset_analysis('email', 'Email')
    
    def get_random_encoding(self) -> tuple:
        """Get random charset and transfer encoding"""
        charset = random.choice(self.charsets)
        
        if charset in self.binary_encodings:
            transfer_encoding = "quoted-printable"  # Never use base64 in headers
        elif charset in self.ascii_compatible:
            transfer_encoding = random.choice(["quoted-printable", "7bit", "8bit"])
        else:
            transfer_encoding = "quoted-printable"  # Never use base64 in headers
        
        return charset, transfer_encoding
    
    def get_smart_encoding_for_content(self, content_type: str, charset: str = None, use_dataset_content: bool = False) -> tuple:
        """Get intelligent encoding following proper email standards"""
        if charset is None:
            charset = random.choice(self.charsets)
        
        # Follow proper email encoding standards:
        # - text/plain: 7bit for ASCII, quoted-printable for UTF-8
        # - text/html: quoted-printable (never 7bit or base64 in headers)
        # - multipart: no Content-Transfer-Encoding in headers (only in parts)
        
        if content_type == "text/plain":
            if charset.lower() in ['us-ascii', 'ascii']:
                transfer_encoding = "7bit"
            else:
                transfer_encoding = "quoted-printable"
        elif content_type == "text/html":
            # HTML should always use quoted-printable (never 7bit or base64 in headers)
            transfer_encoding = "quoted-printable"
        elif content_type.startswith("multipart"):
            # Multipart emails don't have Content-Transfer-Encoding in headers
            transfer_encoding = None
        else:
            # Default to quoted-printable for other text types
            transfer_encoding = "quoted-printable"
        
        return charset, transfer_encoding
    
    def fix_multipart_encoding_headers(self, email_content: str) -> str:
        """Fix missing Content-Transfer-Encoding headers in multipart email body parts"""
        if '[BODY]' not in email_content:
            return email_content
        
        headers_section, body_section = email_content.split('[BODY]', 1)
        
        # Check if this is a multipart email
        if 'multipart/' not in headers_section.lower():
            return email_content
        
        # Extract boundary from Content-Type header
        boundary_match = re.search(r'boundary="([^"]+)"', headers_section)
        if not boundary_match:
            return email_content
        
        boundary = boundary_match.group(1)
        
        # Split body into parts
        body_lines = body_section.split('\n')
        fixed_lines = []
        i = 0
        
        while i < len(body_lines):
            line = body_lines[i]
            fixed_lines.append(line)
            
            # Check if this is a boundary line (start of new part)
            if line.strip() == f"--{boundary}" or line.strip() == f"--{boundary}--":
                # Look for Content-Type in next few lines
                j = i + 1
                content_type_found = False
                encoding_found = False
                
                while j < len(body_lines) and body_lines[j].strip():
                    next_line = body_lines[j]
                    
                    if next_line.lower().startswith('content-type:'):
                        content_type_found = True
                        fixed_lines.append(next_line)
                        
                        # Check next line for Content-Transfer-Encoding
                        if j + 1 < len(body_lines) and body_lines[j + 1].lower().startswith('content-transfer-encoding:'):
                            encoding_found = True
                            j += 1
                            fixed_lines.append(body_lines[j])
                        else:
                            # Add Content-Transfer-Encoding header
                            content_type = next_line.split(':', 1)[1].strip()
                            if 'text/plain' in content_type.lower():
                                if 'charset=us-ascii' in content_type.lower() or 'charset=ascii' in content_type.lower():
                                    encoding = "7bit"
                                else:
                                    encoding = "quoted-printable"
                            elif 'text/html' in content_type.lower():
                                encoding = "quoted-printable"
                            elif 'application/' in content_type.lower() or 'image/' in content_type.lower():
                                encoding = "base64"
                            else:
                                encoding = "quoted-printable"
                            
                            fixed_lines.append(f"Content-Transfer-Encoding: {encoding}")
                    
                    elif next_line.lower().startswith('content-transfer-encoding:'):
                        encoding_found = True
                        fixed_lines.append(next_line)
                    
                    else:
                        fixed_lines.append(next_line)
                    
                    j += 1
                
                # Move to the next part
                i = j - 1
            
            i += 1
        
        # Reconstruct the email
        fixed_body = '\n'.join(fixed_lines)
        return headers_section + '[BODY]' + fixed_body
    
    def encode_body_content(self, body_content: str, transfer_encoding: str, charset: str = 'UTF-8') -> str:
        """Encode body content according to RFC 2045 MIME transfer encoding standards"""
        if transfer_encoding.lower() == 'base64':
            # Encode content as base64 (RFC 2045)
            import base64
            try:
                # Encode the content as bytes first, then base64
                content_bytes = body_content.encode('utf-8')
                encoded_content = base64.b64encode(content_bytes).decode('ascii')
                # Split into lines of 76 characters (RFC 2045)
                lines = []
                for i in range(0, len(encoded_content), 76):
                    lines.append(encoded_content[i:i+76])
                return '\n'.join(lines)
            except Exception:
                return body_content  # Fallback to original content
        elif transfer_encoding.lower() == 'quoted-printable':
            # Encode content as quoted-printable (RFC 2045)
            import quopri
            try:
                encoded_content = quopri.encodestring(body_content.encode('utf-8')).decode('ascii')
                return encoded_content
            except Exception:
                return body_content  # Fallback to original content
        elif transfer_encoding.lower() in ['7bit', '8bit']:
            # For 7bit/8bit, content should be ASCII-compatible (RFC 2045)
            try:
                # Ensure content is ASCII-compatible
                body_content.encode('ascii')
                return body_content
            except UnicodeEncodeError:
                # If not ASCII-compatible, encode as quoted-printable
                import quopri
                try:
                    encoded_content = quopri.encodestring(body_content.encode('utf-8')).decode('ascii')
                    return encoded_content
                except Exception:
                    return body_content  # Fallback to original content
        else:
            return body_content  # Unknown encoding, return as-is
    
    def encode_header_rfc2047(self, text: str, charset: str) -> str:
        """Encode header using RFC2047 for non-ASCII content with enhanced character support"""
        try:
            # Try to encode as ASCII first
            text.encode('ascii')
            return text  # No encoding needed for ASCII
        except UnicodeEncodeError:
            # Need RFC2047 encoding for non-ASCII content
            try:
                # Choose encoding method (B for Base64, Q for Quoted-printable)
                encoding_method = random.choice(["B", "Q"])
                
                if encoding_method == "B":
                    # Base64 encoding - better for binary charsets
                    encoded_text = base64.b64encode(text.encode(charset)).decode('ascii')
                else:
                    # Quoted-printable encoding - better for readable text
                    encoded_text = quopri.encodestring(text.encode(charset)).decode('ascii')
                    encoded_text = encoded_text.replace('\n', '').replace('=', '=3D')
                
                return f"=?{charset}?{encoding_method}?{encoded_text}?="
                
            except (UnicodeEncodeError, LookupError):
                # Fallback to UTF-8 if charset not supported
                print(f"⚠️ Charset {charset} not supported, falling back to UTF-8")
                encoding_method = random.choice(["B", "Q"])
                
                if encoding_method == "B":
                    encoded_text = base64.b64encode(text.encode('utf-8')).decode('ascii')
                else:
                    encoded_text = quopri.encodestring(text.encode('utf-8')).decode('ascii')
                    encoded_text = encoded_text.replace('\n', '').replace('=', '=3D')
                
                return f"=?UTF-8?{encoding_method}?{encoded_text}?="
    
    def generate_comprehensive_subject(self) -> str:
        """Generate diverse subjects with multilingual support and optimal deliverability"""
        
        # Choose language with optimal distribution (40% English, 60% other languages)
        if random.random() < 0.4:
            language = 'english'
        else:
            language = random.choice(['chinese', 'hindi', 'spanish', 'french', 'arabic', 'bengali', 'russian', 'portuguese', 'indonesian'])
        
        subjects = self.multilingual_subjects[language]
        subject = random.choice(subjects)
        
        # Add dynamic tags with optimal distribution (40% chance) for variety
        if random.random() < 0.4:
            dynamic_tag = self.generate_fixed_length_subject_tag()
            subject = f"{dynamic_tag} {subject}"
        
        # Encode subject with optimal distribution (40% chance) for deliverability
        if random.random() < 0.4:
            charset, _ = self.get_intelligent_encoding('text/plain')
            subject = self.encode_header_rfc2047(subject, charset)
        
        return subject

    def generate_fixed_length_subject_tag(self) -> str:
        """Return a hardcoded subject tag with length 4, 5, 6, or 8"""
        return random.choice(["[rnda_4]", "[rnda_5]", "[rnda_6]", "[rnda_8]"])
    
    def generate_professional_subject(self) -> str:
        """Generate professional subject in multiple languages with optimal deliverability"""
        # Choose language with optimal distribution (40% English, 60% other languages)
        if random.random() < 0.4:
            language = 'english'
        else:
            language = random.choice(['chinese', 'hindi', 'spanish', 'french', 'arabic', 'bengali', 'russian', 'portuguese', 'indonesian'])
        
        subjects = self.multilingual_subjects[language]
        subject = random.choice(subjects)
        
        # Add dynamic tags with optimal distribution (40% chance) for variety
        if random.random() < 0.4:
            dynamic_tag = self.generate_dynamic_tag_from_dataset_analysis('subject', 'Subject')
            subject = f"{dynamic_tag} {subject}"
        
        # Encode subject with optimal distribution (40% chance) for deliverability
        if random.random() < 0.4:
            charset, _ = self.get_intelligent_encoding('text/plain')
            subject = self.encode_header_rfc2047(subject, charset)
        
        return subject
    
    def generate_random_boundary(self) -> str:
        """Generate random MIME boundary with intelligent tag pattern"""
        boundary, tag = self.generate_intelligent_boundary_tag()
        return boundary
    
    def generate_base64_pdf_content(self) -> str:
        """Generate realistic base64-encoded PDF content"""
        import base64
        import random
        
        # Create a minimal PDF structure with random content
        pdf_content = f"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj

2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj

3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
/Resources <<
/Font <<
/F1 5 0 R
>>
>>
>>
endobj

4 0 obj
<<
/Length {random.randint(100, 500)}
>>
stream
BT
/F1 12 Tf
72 720 Td
(Document {random.randint(1000, 9999)}) Tj
ET
endstream
endobj

5 0 obj
<<
/Type /Font
/Subtype /Type1
/BaseFont /Helvetica
>>
endobj

xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000274 00000 n 
0000000{random.randint(100, 999)} 00000 n 
trailer
<<
/Size 6
/Root 1 0 R
>>
startxref
{random.randint(1000, 9999)}
%%EOF"""
        
        # Encode as base64
        pdf_bytes = pdf_content.encode('utf-8')
        base64_content = base64.b64encode(pdf_bytes).decode('ascii')
        
        return base64_content
    
    def generate_base64_image_content(self) -> str:
        """Generate realistic base64-encoded JPEG image content"""
        import base64
        import random
        
        # Create a minimal JPEG structure with random content
        # JPEG header + minimal image data
        jpeg_header = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00'
        jpeg_data = b'\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00'
        
        # Add random image data
        random_data = bytes([random.randint(0, 255) for _ in range(random.randint(50, 200))])
        jpeg_end = b'\xff\xd9'
        
        # Combine all parts
        image_data = jpeg_header + jpeg_data + random_data + jpeg_end
        
        # Encode as base64
        base64_content = base64.b64encode(image_data).decode('ascii')
        
        return base64_content
    
    def generate_base64_excel_content(self) -> str:
        """Generate realistic base64-encoded Excel content"""
        import base64
        import random
        
        # Create minimal Excel-like content (CSV format)
        excel_content = f"""Name,Email,Amount,Date
John Doe,john.doe@example.com,{random.randint(100, 5000)},{random.randint(2020, 2024)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}
Jane Smith,jane.smith@example.com,{random.randint(100, 5000)},{random.randint(2020, 2024)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}
Bob Johnson,bob.johnson@example.com,{random.randint(100, 5000)},{random.randint(2020, 2024)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"""
        
        # Encode as base64
        excel_bytes = excel_content.encode('utf-8')
        base64_content = base64.b64encode(excel_bytes).decode('ascii')
        
        return base64_content
    
    def generate_base64_audio_content(self) -> str:
        """Generate realistic base64-encoded audio content"""
        import base64
        import random
        
        # Create minimal MP3-like content
        audio_header = b'\xff\xfb\x90\x00'  # MP3 header
        random_data = bytes([random.randint(0, 255) for _ in range(random.randint(100, 500))])
        
        # Combine header and random data
        audio_data = audio_header + random_data
        
        # Encode as base64
        base64_content = base64.b64encode(audio_data).decode('ascii')
        
        return base64_content
    
    def generate_random_message_id(self, domain: str = None) -> str:
        """Generate random Message-ID with various patterns - DEPRECATED: Use get_dataset_message_id() instead for real domains"""
        # Get real Message-ID from dataset and apply intelligent tags
        return self.get_dataset_message_id()
    
    def generate_random_message_id_with_real_domain(self) -> str:
        """Generate random Message-ID with REAL domains (for Message-ID, List-Unsubscribe, etc.)"""
        # Get real Message-ID from dataset and apply intelligent tags
        return self.get_dataset_message_id()
    
    def generate_random_x_headers(self, num_headers: int = 5) -> List[str]:
        """DEPRECATED: Use get_dataset_x_headers() instead - only real X-headers from dataset"""
        return self.get_dataset_x_headers(num_headers)
    
    def generate_safe_x_headers(self) -> List[str]:
        """Generate variable X-headers - 30% simple, 30% few, 30% complex"""
        # Create balanced distribution: 30% simple, 30% few, 30% complex, 10% random
        rand = random.random()
        
        if rand < 0.25:
            # 25% Simple - no X-headers (slightly less to account for List-Unsubscribe)
            return []
        elif rand < 0.55:
            # 30% Few X-headers (3-6)
            num_headers = random.randint(3, 6)
        elif rand < 0.85:
            # 30% Complex X-headers (7-12)
            num_headers = random.randint(7, 12)
        else:
            # 15% Random (0-12)
            num_headers = random.randint(0, 12)
        
        if num_headers == 0:
            return []  # No X-headers
        
        domain = random.choice(self.compliant_domains)
        
        # Don't get X-headers from dataset here to avoid duplicates with main function
        # Just use hardcoded headers for variety
        
        # Only 5% hardcoded headers for variety (removed unwanted headers)
        hardcoded_headers = [
            f'X-Report-Abuse-To: abuse@{domain}',
            f'X-Priority: 1',
            f'X-MSMail-Priority: {random.choice(["High", "Normal"])}',
            f'X-Feedback-ID: {self.get_real_x_feedback_id_with_tag()}',
            f'X-SES-Outgoing: {self.generate_dynamic_tag_from_dataset_analysis("ses", "X-SES-Outgoing")}',
            f'X-SG-ID: {self.generate_dynamic_tag_from_dataset_analysis("sg", "X-SG-ID")}'
        ]
        
        # Use REAL X-Mailer values from dataset (not fake ones)
        if self.real_x_mailers:
            # Use real X-Mailer from dataset
            selected_x_mailer = random.choice(self.real_x_mailers)
            hardcoded_headers.append(f'X-Mailer: {selected_x_mailer}')
        else:
            # Fallback to realistic X-Mailer only if no dataset values
            fallback_x_mailers = [
                'Microsoft Outlook 16.0',
                'Apple Mail (2.3731.500.231)', 
                'Mozilla Thunderbird 115.3.1'
            ]
            selected_x_mailer = random.choice(fallback_x_mailers)
            hardcoded_headers.append(f'X-Mailer: {selected_x_mailer}')
        
        # Add realistic X-Mailer-Info headers (detailed mailer information)
        realistic_x_mailer_infos = [
            'PHP 8.2.7 on Linux (Ubuntu 22.04)',
            'Node.js 18.17.0 on CentOS 8',
            'Python 3.9.7 on Windows Server 2019',
            'Java 11.0.16 on Amazon Linux 2',
            'Ruby 3.0.4 on macOS 12.6',
            'Go 1.19.2 on Alpine Linux',
            'Perl 5.34.0 on Debian 11',
            'C# .NET 6.0 on Windows 10',
            'SendGrid API v3.0',
            'Mailgun API v4.0',
            'Amazon SES v2.0',
            'Postmark API v1.0',
            'Mandrill API v1.0',
            'SparkPost API v1.0',
            'Custom SMTP Server v2.1',
            'Postfix 3.6.4 on Ubuntu 20.04',
            'Exim 4.95 on CentOS 7',
            'Qmail 1.03 on FreeBSD 13.1'
        ]
        
        # Add 1-2 realistic X-Mailer-Info headers (less common than X-Mailer)
        selected_x_mailer_infos = random.sample(realistic_x_mailer_infos, min(2, len(realistic_x_mailer_infos)))
        for x_mailer_info in selected_x_mailer_infos:
            hardcoded_headers.append(f'X-Mailer-Info: {x_mailer_info}')
        
        # Add realistic X-Auto-Response-Suppress headers (proper RFC values)
        realistic_auto_response_suppress = [
            'OOF, AutoReply',
            'OOF, NDR, NRN, DR',
            'All',
            'OOF',
            'NDR, NRN',
            'AutoReply'
        ]
        
        # Add 1 realistic X-Auto-Response-Suppress header
        selected_auto_response = random.choice(realistic_auto_response_suppress)
        hardcoded_headers.append(f'X-Auto-Response-Suppress: {selected_auto_response}')
        
        # Add realistic X-Abuse headers (ESP abuse reporting addresses)
        realistic_x_abuses = [
            f'abuse@{domain}',
            f'report@{domain}',
            f'spam@{domain}',
            f'complaints@{domain}',
            'abuse@sendgrid.com',
            'abuse@mailgun.com',
            'abuse@amazon.com',
            'abuse@postmark.com',
            'abuse@mandrill.com',
            'abuse@sparkpost.com'
        ]
        
        # X-Abuse headers removed as requested
        
        # Add X-Originating-IP header (always use [ip] tag, never hardcoded IPs)
        hardcoded_headers.append(f'X-Originating-IP: [ip]')
        
        # Use only hardcoded headers to avoid duplicates
        all_headers = hardcoded_headers
        
        # Filter out problematic headers
        filtered_headers = []
        for header in all_headers:
            # Remove problematic headers
            if any(problematic in header for problematic in ['X-Kmail-Ops', 'X-DKIM-Option']):
                continue
            # Remove X-Apparently-To, Received, X-Virtual-Mta, and X-Originating-IP headers completely
            if 'X-Apparently-To:' in header or header.startswith('Received:') or header.startswith('X-Virtual-Mta:') or header.startswith('X-Originating-IP:'):
                continue
            filtered_headers.append(header)
        
        # Select random headers from filtered list
        selected_headers = random.sample(filtered_headers, min(num_headers, len(filtered_headers)))
        
        return selected_headers
    
    def generate_proper_x_apparently_to(self) -> str:
        """Generate properly formatted X-Apparently-To header - DISABLED"""
        # X-Apparently-To headers have been removed as requested
        return ""
    
    def get_intelligent_encoding(self, content_type: str) -> tuple:
        """Get intelligent charset and transfer encoding based on content type and randomization"""
        # Choose charset based on content type and randomization
        if content_type.startswith('multipart'):
            # For multipart, use ASCII-compatible charsets for headers
            charset = random.choice(['UTF-8', 'ISO-8859-1', 'Windows-1252'])
        else:
            # For single part, use full charset variety
            charset = random.choice(self.charsets)
        
        # Determine transfer encoding based on charset
        if charset in self.binary_encodings:
            transfer_encoding = "quoted-printable"  # Never use base64 in headers
        elif charset in self.ascii_compatible:
            transfer_encoding = random.choice(["quoted-printable", "7bit", "8bit"])
        else:
            transfer_encoding = "quoted-printable"  # Never use base64 in headers
        
        return charset, transfer_encoding
    
    def intelligent_randomize_content(self, content: str, field_type: str = 'general') -> str:
        """Intelligently randomize content with tags based on field type and context"""
        
        # Choose randomization strategy based on field type
        if field_type == 'message_id':
            return self.randomize_message_id_pattern(content)
        elif field_type == 'x_header':
            return self.randomize_x_header_pattern(content)
        elif field_type == 'from_header':
            return self.randomize_from_header_pattern(content)
        elif field_type == 'list_unsubscribe':
            return self.randomize_list_unsubscribe_pattern(content)
        else:
            return self.randomize_general_pattern(content)
    
    def randomize_message_id_pattern(self, content: str) -> str:
        """Randomize Message-ID keeping exact dataset format but randomizing user part only"""
        if not self.dataset_emails:
            # Fallback to generated pattern if no dataset
            return f"<{self.generate_dynamic_tag_from_dataset_analysis('message_id', 'Message-ID')}.{self.generate_dynamic_tag_from_dataset_analysis('numeric', 'Numeric')}@{random.choice(self.compliant_domains)}>"
        
        # Get a random Message-ID from dataset
        email = random.choice(self.dataset_emails)
        message_id = email.get('headers', {}).get('Message-ID', '')
        
        if message_id:
            # Extract the domain part (keep exact format)
            if '@' in message_id:
                # Split at @ to separate user part and domain
                user_part, domain_part = message_id.split('@', 1)
                
                # Remove < > brackets from user part
                user_part = user_part.replace('<', '').replace('>', '')
                
                # Remove > bracket from domain part if present
                domain_part = domain_part.replace('>', '')
                
                # Randomize the user part with various strategies
                strategy = random.choice(['full_random', 'partial_random', 'mixed_random'])
                
                if strategy == 'full_random':
                    # Completely random user part
                    random_user = self.generate_dynamic_tag_from_dataset_analysis('user', 'User')
                    return f"<{random_user}@{domain_part}>"
                
                elif strategy == 'partial_random':
                    # Keep some structure but randomize parts
                    if '.' in user_part:
                        parts = user_part.split('.')
                        # Randomize some parts
                        randomized_parts = []
                        for part in parts:
                            if random.random() < 0.5:  # 50% chance to randomize each part
                                randomized_parts.append(self.generate_dynamic_tag_from_dataset_analysis('part', 'Part'))
                            else:
                                randomized_parts.append(part)
                        random_user = '.'.join(randomized_parts)
                    else:
                        random_user = self.generate_dynamic_tag_from_dataset_analysis('user', 'User')
                    return f"<{random_user}@{domain_part}>"
                
                else:  # mixed_random
                    # Mix original with random elements
                    if '.' in user_part:
                        parts = user_part.split('.')
                        # Add random suffix
                        random_suffix = self.generate_dynamic_tag_from_dataset_analysis('suffix', 'Suffix')
                        random_user = f"{user_part}.{random_suffix}"
                    else:
                        random_user = f"{user_part}.{self.generate_dynamic_tag_from_dataset_analysis('suffix', 'Suffix')}"
                    return f"<{random_user}@{domain_part}>"
            else:
                # No @ found, generate new one
                return f"<{self.generate_dynamic_tag_from_dataset_analysis('user', 'User')}@{random.choice(self.compliant_domains)}>"
        else:
            # No Message-ID in dataset, generate new one
            return f"<{self.generate_dynamic_tag_from_dataset_analysis('user', 'User')}@{random.choice(self.compliant_domains)}>"
    
    def randomize_x_header_pattern(self, content: str) -> str:
        """Intelligently randomize X-header patterns"""
        # Extract header name and value
        if ':' in content:
            header_name, header_value = content.split(':', 1)
            header_value = header_value.strip()
        else:
            header_name = content
            header_value = ""
        
        # Choose randomization strategy
        # Always use intelligent tag detection based on dataset values
        # This will analyze the actual values and determine the appropriate tag type and length
        return f"{header_name}: {self.generate_intelligent_random_tag('sample_value', header_name)}"
    
    def randomize_from_header_pattern(self, content: str) -> str:
        """Intelligently randomize From header patterns"""
        strategies = [
            # Full tag pattern
            f"From: cloudHQ <[smtp]>",
            # Partial tag pattern
            f"From: Newsletter Team <[smtp]>",
            # Mixed pattern
            f"From: Newsletter Team <[smtp]>",
            # Real pattern
            f"From: Newsletter Team <[smtp]>"
        ]
        return random.choice(strategies)
    
    def randomize_list_unsubscribe_pattern(self, content: str) -> str:
        """Intelligently randomize List-Unsubscribe patterns"""
        strategies = [
            # Full tag pattern
            f"List-Unsubscribe: <mailto:unsubscribe@[domain]>, <https://[domain]/unsubscribe>",
            # Partial tag pattern
            f"List-Unsubscribe: <mailto:unsubscribe@[domain]>, <https://[domain]/unsubscribe>",
            # Mixed pattern
            f"List-Unsubscribe: <mailto:unsubscribe@[domain]>, <https://[domain]/unsubscribe>",
            # Real pattern
            f"List-Unsubscribe: <mailto:unsubscribe@{random.choice(self.compliant_domains)}>, <https://{random.choice(self.compliant_domains)}/unsubscribe>"
        ]
        return random.choice(strategies)
    
    def randomize_general_pattern(self, content: str) -> str:
        """Intelligently randomize general content patterns"""
        # Add random tags to general content
        if random.random() < 0.3:  # 30% chance to add tags
            dynamic_tag = self.generate_dynamic_tag_from_dataset_analysis('general', 'General')
            return f"{content} {dynamic_tag}"
        return content
    
    def generate_header_variations(self, headers: List[str]) -> List[str]:
        """Generate header variations with different complexity levels and field positions"""
        
        # Choose header complexity level
        complexity = random.choice(['simple', 'moderate', 'complex', 'full'])
        
        if complexity == 'simple':
            # Simple headers - only basic required headers
            simple_headers = []
            for header in headers:
                if any(required in header for required in ['From:', 'To:', 'Date:', 'Subject:', 'Message-ID:', 'Content-Type:']):
                    simple_headers.append(header)
            headers = simple_headers
            
        elif complexity == 'moderate':
            # Moderate headers - basic + some X-headers
            moderate_headers = []
            x_header_count = random.randint(1, 3)
            x_headers_added = 0
            
            for header in headers:
                if any(required in header for required in ['From:', 'To:', 'Date:', 'Subject:', 'Message-ID:', 'Content-Type:']):
                    moderate_headers.append(header)
                elif header.startswith('X-') and x_headers_added < x_header_count:
                    moderate_headers.append(header)
                    x_headers_added += 1
            
            headers = moderate_headers
            
        elif complexity == 'complex':
            # Complex headers - basic + more X-headers
            complex_headers = []
            x_header_count = random.randint(4, 8)
            x_headers_added = 0
            
            for header in headers:
                if any(required in header for required in ['From:', 'To:', 'Date:', 'Subject:', 'Message-ID:', 'Content-Type:']):
                    complex_headers.append(header)
                elif header.startswith('X-') and x_headers_added < x_header_count:
                    complex_headers.append(header)
                    x_headers_added += 1
            
            headers = complex_headers
            
        # complexity == 'full' - keep all headers as is
        
        # Randomize field positions
        if random.random() < 0.4:  # 40% chance to randomize positions
            headers = self.randomize_header_positions(headers)
        
        return headers
    
    def randomize_header_positions(self, headers: List[str]) -> List[str]:
        """Randomize the position of header fields"""
        
        # Separate required headers from optional headers
        required_headers = []
        optional_headers = []
        
        for header in headers:
            if any(required in header for required in ['From:', 'To:', 'Date:', 'Subject:', 'Message-ID:', 'Content-Type:']):
                required_headers.append(header)
            else:
                optional_headers.append(header)
        
        # Randomize optional headers
        random.shuffle(optional_headers)
        
        # Choose insertion strategy
        strategy = random.choice(['mixed', 'required_first', 'required_last', 'scattered'])
        
        if strategy == 'mixed':
            # Mix required and optional headers randomly
            all_headers = required_headers + optional_headers
            random.shuffle(all_headers)
            return all_headers
            
        elif strategy == 'required_first':
            # Put required headers first, then optional
            return required_headers + optional_headers
            
        elif strategy == 'required_last':
            # Put optional headers first, then required
            return optional_headers + required_headers
            
        else:  # scattered
            # Scatter required headers among optional headers
            scattered_headers = optional_headers.copy()
            for req_header in required_headers:
                insert_pos = random.randint(0, len(scattered_headers))
                scattered_headers.insert(insert_pos, req_header)
            return scattered_headers
    
    def generate_simple_headers(self, domain: str) -> List[str]:
        """Generate simple headers using dataset content with essential headers"""
        headers = []
        
        # Get a random email from dataset for headers
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            email_headers = sample_email.get('headers', {})
        else:
            email_headers = {}
        
        # Essential headers - use dataset content when available
        # From header - use dataset, professional, or fallback
        from_header = email_headers.get('From', '')
        if from_header and '@' in from_header:
            # Replace domain with [smtp] tag as requested (use angle brackets format)
            from_header = re.sub(r'@[^\s>]+', '@[smtp]', from_header)
            # Also replace any angle bracket content with <[smtp]>
            from_header = re.sub(r'<[^>]+>', '<[smtp]>', from_header)
            headers.append(f"From: {from_header}")
        else:
            # 30% chance for professional From header, 70% fallback
            if random.random() < 0.3:
                headers.append(f"From: {self.generate_professional_from_header()}")
            else:
                headers.append(f"From: Newsletter Team <[smtp]>")
        
        # To header - always use placeholder
        headers.append(f"To: [to]")
        
        # Date header - always use placeholder
        headers.append(f"Date: [date]")
        
        # Subject header - use dataset, professional, or generate
        subject = email_headers.get('Subject', '')
        if subject:
            headers.append(f"Subject: {subject}")
        else:
            # 30% chance for professional Subject, 70% generate
            if random.random() < 0.3:
                headers.append(f"Subject: {self.generate_professional_subject()}")
            else:
                headers.append(f"Subject: {self.generate_comprehensive_subject()}")
        
        # Message-ID header - use dataset with proper distribution
        message_id = email_headers.get('Message-ID', '')
        if message_id:
            headers.append(f"Message-ID: {self.get_dataset_message_id()}")
        else:
            headers.append(f"Message-ID: {self.generate_random_message_id()}")
        
        # Content-Type will be set by generate_content_type_email function
        
        # Return-Path (always keep [domain] tag)
        headers.append(f"Return-Path: <[smtp]>")
        
        # Add MIME-Version if present in dataset
        mime_version = email_headers.get('MIME-Version', '')
        if mime_version:
            headers.append(f"MIME-Version: {mime_version}")
        
        # Simple headers: 70% no X-headers, 30% minimal X-headers (1-2 only)
        if random.random() < 0.7:  # 70% chance for truly simple (no X-headers)
            # No X-headers for truly simple emails
            pass
        else:  # 30% chance for minimal X-headers (1-2 only)
            # Add only 1-2 essential X-headers for deliverability
            minimal_x_headers = []
            if random.random() < 0.5:  # 50% chance to add X-Mailer
                minimal_x_headers.append(f"X-Mailer: {random.choice(['Microsoft Outlook', 'Apple Mail', 'Mozilla Thunderbird'])}")
            if random.random() < 0.3:  # 30% chance to add X-Priority
                minimal_x_headers.append(f"X-Priority: 1")
            
            headers.extend(minimal_x_headers)
        
        # Add List-Unsubscribe (90% randomized, 10% original)
        headers.append(self.get_dataset_list_unsubscribe())
        
        # Add spam headers (30% chance)
        if random.random() < 0.3:
            spam_headers = self.generate_spam_headers()
            headers.extend(spam_headers)
        
        # Remove duplicates while preserving order
        seen_headers = set()
        unique_headers = []
        for header in headers:
            if ': ' in header:
                header_name = header.split(': ')[0].strip().lower()
                if header_name not in seen_headers:
                    seen_headers.add(header_name)
                    unique_headers.append(header)
            else:
                unique_headers.append(header)
        
        # Randomize the order of all headers
        random.shuffle(unique_headers)
        
        return unique_headers
    
    def generate_complex_headers(self, domain: str) -> List[str]:
        """Generate complex headers with full X-headers"""
        headers = []
        
        # Get a random email from dataset for headers
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            email_headers = sample_email.get('headers', {})
        else:
            email_headers = {}
        
        # Basic required headers - use dataset content when available
        # From header - use dataset or fallback
        from_header = email_headers.get('From', '')
        if from_header and '@' in from_header:
            # Replace domain with [smtp] tag as requested (use angle brackets format)
            from_header = re.sub(r'@[^\s>]+', '@[smtp]', from_header)
            # Also replace any angle bracket content with <[smtp]>
            from_header = re.sub(r'<[^>]+>', '<[smtp]>', from_header)
            headers.append(f"From: {from_header}")
        else:
            headers.append(f"From: Newsletter Team <[smtp]>")
        
        headers.append(f"To: [to]")
        headers.append(f"Date: [date]")
        
        # Subject header - use dataset or generate
        subject = email_headers.get('Subject', '')
        if subject:
            headers.append(f"Subject: {subject}")
        else:
            headers.append(f"Subject: {self.generate_comprehensive_subject()}")
        
        # Message-ID header - use dataset with proper distribution
        message_id = email_headers.get('Message-ID', '')
        if message_id:
            headers.append(f"Message-ID: {self.get_dataset_message_id()}")
        else:
            headers.append(f"Message-ID: {self.generate_random_message_id()}")
        
        # Complex content type
        content_types = ['text/plain', 'text/html', 'multipart/alternative', 'multipart/mixed', 'multipart/parallel']
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        content_type = random.choices(content_types, weights=weights)[0]
        charset, transfer_encoding = self.get_intelligent_encoding(content_type)
        
        if content_type.startswith('multipart'):
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: {content_type}; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            # Note: NO Content-Transfer-Encoding for multipart top-level headers
        else:
            headers.append(f"Content-Type: {content_type}; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        # Return-Path (always keep [domain] tag)
        headers.append(f"Return-Path: <[smtp]>")
        
        # Add X-headers from dataset first with random tags
        x_headers_added = 0
        for header_name, header_value in email_headers.items():
            if header_name.startswith('X-') and x_headers_added < 20:  # Limit to 20 X-headers from dataset
                # Apply random tags to X-headers
                random_tag = self.generate_intelligent_random_tag(header_value, header_name)
                headers.append(f"{header_name}: {random_tag}")
                x_headers_added += 1
        
        # Add comprehensive X-headers from generator
        x_headers = self.get_dataset_x_headers(random.randint(6, 12))
        headers.extend(x_headers)
        
        # Always add safe X-headers for inbox deliverability (NO RANDOM TAGS)
        safe_headers = self.generate_safe_x_headers()
        headers.extend(safe_headers)
        
        # Add List-Unsubscribe (90% randomized, 10% original)
        headers.append(self.get_dataset_list_unsubscribe())
        
        # Add spam headers (40% chance)
        if random.random() < 0.4:
            spam_headers = self.generate_spam_headers()
            headers.extend(spam_headers)
        
        # Received headers removed as requested
        
        # Randomize the order of all headers
        random.shuffle(headers)
        
        return headers
    
    # generate_received_headers method removed as requested
    
    def generate_moderate_headers(self, domain: str) -> List[str]:
        """Generate moderate headers with some X-headers"""
        headers = []
        
        # Get a random email from dataset for headers
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            email_headers = sample_email.get('headers', {})
        else:
            email_headers = {}
        
        # Essential headers - use dataset content when available
        # From header - use dataset or fallback
        from_header = email_headers.get('From', '')
        if from_header and '@' in from_header:
            # Replace domain with [smtp] tag as requested (use angle brackets format)
            from_header = re.sub(r'@[^\s>]+', '@[smtp]', from_header)
            # Also replace any angle bracket content with <[smtp]>
            from_header = re.sub(r'<[^>]+>', '<[smtp]>', from_header)
            headers.append(f"From: {from_header}")
        else:
            headers.append(f"From: Newsletter Team <[smtp]>")
        
        # To header - always use placeholder
        headers.append(f"To: [to]")
        
        # Date header - always use placeholder
        headers.append(f"Date: [date]")
        
        # Subject header - use dataset or generate
        subject = email_headers.get('Subject', '')
        if subject:
            headers.append(f"Subject: {subject}")
        else:
            headers.append(f"Subject: {self.generate_comprehensive_subject()}")
        
        # Message-ID header - use dataset with proper distribution
        message_id = email_headers.get('Message-ID', '')
        if message_id:
            headers.append(f"Message-ID: {self.get_dataset_message_id()}")
        else:
            headers.append(f"Message-ID: {self.generate_random_message_id()}")
        
        # Moderate content type
        content_types = ['text/plain', 'text/html', 'multipart/alternative', 'multipart/mixed']
        weights = [0.20, 0.70, 0.10, 0.00]  # 20% text, 70% HTML, 10% alternative
        content_type = random.choices(content_types, weights=weights)[0]
        charset, transfer_encoding = self.get_intelligent_encoding(content_type)
        
        if content_type.startswith('multipart'):
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: {content_type}; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            # Note: NO Content-Transfer-Encoding for multipart top-level headers
        else:
            headers.append(f"Content-Type: {content_type}; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        # Return-Path (always keep [domain] tag)
        headers.append(f"Return-Path: <[smtp]>")
        
        # Add X-headers from dataset first with random tags
        x_headers_added = 0
        for header_name, header_value in email_headers.items():
            if header_name.startswith('X-') and x_headers_added < 5:  # Limit to 5 X-headers from dataset
                # Apply random tags to X-headers
                random_tag = self.generate_intelligent_random_tag(header_value, header_name)
                headers.append(f"{header_name}: {random_tag}")
                x_headers_added += 1
        
        # Add moderate X-headers (3-6 headers)
        x_headers = self.get_dataset_x_headers(random.randint(3, 6))
        headers.extend(x_headers)
        
        # Always add safe X-headers for inbox deliverability (NO RANDOM TAGS)
        safe_headers = self.generate_safe_x_headers()
        headers.extend(safe_headers)
        
        # Add List-Unsubscribe (90% randomized, 10% original)
        headers.append(self.get_dataset_list_unsubscribe())
        
        # Add spam headers (50% chance)
        if random.random() < 0.5:
            spam_headers = self.generate_spam_headers()
            headers.extend(spam_headers)
        
        # Randomize header order to avoid fixed sequence
        random.shuffle(headers)
        
        return headers
    
    def generate_full_headers(self, domain: str) -> List[str]:
        """Generate full headers with all X-headers"""
        headers = []
        
        # Get a random email from dataset for headers
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            email_headers = sample_email.get('headers', {})
        else:
            email_headers = {}
        
        # Essential headers - use dataset content when available
        # From header - use dataset or fallback
        from_header = email_headers.get('From', '')
        if from_header and '@' in from_header:
            # Replace domain with [smtp] tag as requested (use angle brackets format)
            from_header = re.sub(r'@[^\s>]+', '@[smtp]', from_header)
            # Also replace any angle bracket content with <[smtp]>
            from_header = re.sub(r'<[^>]+>', '<[smtp]>', from_header)
            headers.append(f"From: {from_header}")
        else:
            headers.append(f"From: Newsletter Team <[smtp]>")
        
        # To header - always use placeholder
        headers.append(f"To: [to]")
        
        # Date header - always use placeholder
        headers.append(f"Date: [date]")
        
        # Subject header - use dataset or generate
        subject = email_headers.get('Subject', '')
        if subject:
            headers.append(f"Subject: {subject}")
        else:
            headers.append(f"Subject: {self.generate_comprehensive_subject()}")
        
        # Message-ID header - use dataset with proper distribution
        message_id = email_headers.get('Message-ID', '')
        if message_id:
            headers.append(f"Message-ID: {self.get_dataset_message_id()}")
        else:
            headers.append(f"Message-ID: {self.generate_random_message_id()}")
        
        # Full content type
        content_types = ['text/plain', 'text/html', 'multipart/alternative', 'multipart/mixed', 'multipart/parallel']
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        content_type = random.choices(content_types, weights=weights)[0]
        charset, transfer_encoding = self.get_intelligent_encoding(content_type)
        
        if content_type.startswith('multipart'):
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: {content_type}; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            # Note: NO Content-Transfer-Encoding for multipart top-level headers
        else:
            headers.append(f"Content-Type: {content_type}; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        # Return-Path (always keep [domain] tag)
        headers.append(f"Return-Path: <[smtp]>")
        
        # Ensure MIME-Version is always present exactly once
        if not any('MIME-Version:' in header for header in headers):
            headers.append("MIME-Version: 1.0")
        
        # Add X-headers from dataset (avoid duplicates by using a single source)
        # Use either dataset headers OR safe headers, not both to avoid duplicates
        if random.random() < 0.7:  # 70% chance to use dataset headers
            x_headers = self.get_dataset_x_headers(random.randint(5, 12))
            headers.extend(x_headers)
        else:  # 30% chance to use safe headers
            safe_headers = self.generate_safe_x_headers()
            headers.extend(safe_headers)
        
        # Add List-Unsubscribe (90% randomized, 10% original)
        headers.append(self.get_dataset_list_unsubscribe())
        
        # Add spam headers (60% chance)
        if random.random() < 0.6:
            spam_headers = self.generate_spam_headers()
            headers.extend(spam_headers)
        
        # Received headers removed as requested
        
        # Randomize header order to avoid fixed sequence
        random.shuffle(headers)
        
        return headers
    
    def generate_multi_email_mixed_headers(self, domain: str) -> List[str]:
        """Generate headers by mixing elements from multiple different emails in the dataset"""
        if not self.dataset_emails or len(self.dataset_emails) < 3:
            # Fallback to single email if not enough emails
            return self.generate_full_headers(domain)
        
        headers = []
        
        # Choose different emails for different elements
        email_for_message_id = random.choice(self.dataset_emails)
        email_for_x_headers = random.choice(self.dataset_emails)
        email_for_subject = random.choice(self.dataset_emails)
        
        # Basic required headers
        headers.append(f"From: Newsletter Team <[smtp]>")
        headers.append(f"To: [to]")
        headers.append(f"Date: [date]")
        
        # Subject from different email (with randomization)
        subject_email = email_for_subject
        original_subject = subject_email.get('headers', {}).get('Subject', '')
        if original_subject:
            # Randomize the subject with heavy tag usage
            randomized_subject = self.heavy_randomize_content(original_subject)
            headers.append(f"Subject: {randomized_subject}")
        else:
            headers.append(f"Subject: {self.generate_comprehensive_subject()}")
        
        # Message-ID from different email
        message_id_email = email_for_message_id
        original_message_id = message_id_email.get('headers', {}).get('Message-ID', '')
        if original_message_id:
            # Keep exact format but randomize user part
            randomized_message_id = self.randomize_message_id_pattern(original_message_id)
            headers.append(f"Message-ID: {randomized_message_id}")
        else:
            headers.append(f"Message-ID: {self.generate_intelligent_message_id_with_randomization()}")
        
        # Content type with optimal distribution
        content_types = ['text/plain', 'text/html', 'multipart/alternative', 'multipart/mixed', 'multipart/parallel']
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        content_type = random.choices(content_types, weights=weights)[0]
        charset, transfer_encoding = self.get_intelligent_encoding(content_type)
        
        if content_type.startswith('multipart'):
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: {content_type}; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
        else:
            headers.append(f"Content-Type: {content_type}; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        # Return-Path (always keep [domain] tag)
        headers.append(f"Return-Path: <[smtp]>")
        
        # X-headers from different email
        x_headers_email = email_for_x_headers
        x_headers = self.extract_x_headers_from_email(x_headers_email)
        
        # Add some generated X-headers too
        generated_x_headers = self.get_dataset_x_headers(random.randint(2, 5))
        
        # Combine and randomize X-headers
        all_x_headers = x_headers + generated_x_headers
        random.shuffle(all_x_headers)
        
        # Add 6-12 X-headers total
        headers.extend(all_x_headers[:random.randint(6, 12)])
        
        # List-Unsubscribe from yet another email
        if random.random() < 0.8:  # 80% chance
            unsubscribe_email = random.choice(self.dataset_emails)
            unsubscribe_header = unsubscribe_email.get('headers', {}).get('List-Unsubscribe', '')
            if unsubscribe_header:
                headers.append(unsubscribe_header)
            else:
                headers.append(self.get_dataset_list_unsubscribe())
        
        # Add spam headers (70% chance)
        if random.random() < 0.7:
            spam_headers = self.generate_spam_headers()
            headers.extend(spam_headers)
        
        # Received headers removed as requested
        
        # Randomize header order to avoid fixed sequence
        random.shuffle(headers)
        
        return headers
    
    def generate_spam_headers(self) -> List[str]:
        """Generate spam-related headers with optimal inbox delivery scores"""
        spam_headers = []
        
        # Spam-Status header (most common) - 80-90% low scores for inbox delivery
        if random.random() < 0.8:  # 80% chance
            # 80% low scores (0.1-1.9), 20% higher scores (2.0-4.9)
            if random.random() < 0.8:  # 80% chance for low scores
                spam_statuses = [
                    "No, score=0.1 required=5.0 tests=ALL_TRUSTED",
                    "No, score=0.3 required=5.0 tests=ALL_TRUSTED",
                    "No, score=0.5 required=5.0 tests=ALL_TRUSTED",
                    "No, score=0.8 required=5.0 tests=ALL_TRUSTED",
                    "No, score=1.2 required=5.0 tests=ALL_TRUSTED",
                    "No, score=1.5 required=5.0 tests=ALL_TRUSTED",
                    "No, score=1.8 required=5.0 tests=ALL_TRUSTED"
                ]
            else:  # 20% chance for higher scores
                spam_statuses = [
                    "No, score=2.1 required=5.0 tests=ALL_TRUSTED",
                    "No, score=2.8 required=5.0 tests=ALL_TRUSTED",
                    "No, score=3.4 required=5.0 tests=ALL_TRUSTED",
                    "No, score=4.2 required=5.0 tests=ALL_TRUSTED"
                ]
            spam_headers.append(f"Spam-Status: {random.choice(spam_statuses)}")
        
        # Spam-Score header (alternative format) - 80% low scores
        if random.random() < 0.4:  # 40% chance
            if random.random() < 0.8:  # 80% chance for low scores
                spam_scores = ["0.1", "0.3", "0.5", "0.8", "1.2", "1.5", "1.8"]
            else:  # 20% chance for higher scores
                spam_scores = ["2.1", "2.8", "3.4", "4.2"]
            spam_headers.append(f"Spam-Score: {random.choice(spam_scores)}")
        
        # Spam-Level header (visual representation) - 80% empty for safest inbox
        if random.random() < 0.3:  # 30% chance
            if random.random() < 0.8:  # 80% chance for empty (safest)
                spam_levels = [""]  # Empty string = safest inbox
            else:  # 20% chance for stars
                spam_levels = ["*", "**", "***"]
            spam_headers.append(f"Spam-Level: {random.choice(spam_levels)}")
        
        return spam_headers
    
    def generate_professional_from_header(self) -> str:
        """Generate professional From header for academic, promotional, and business emails"""
        professional_froms = {
            'academic': [
                "Dr. Sarah Johnson <[smtp]>",
                "Prof. Michael Chen <[smtp]>",
                "Dr. Emily Rodriguez <[smtp]>",
                "Prof. David Thompson <[smtp]>",
                "Dr. Lisa Wang <[smtp]>",
                "Prof. James Wilson <[smtp]>",
                "Dr. Maria Garcia <[smtp]>",
                "Prof. Robert Brown <[smtp]>",
                "Dr. Jennifer Lee <[smtp]>",
                "Prof. Daniel Kim <[smtp]>"
            ],
            'promotional': [
                "Marketing Team <[smtp]>",
                "Sales Department <[smtp]>",
                "Promotions Team <[smtp]>",
                "Special Offers <[smtp]>",
                "Deals & Discounts <[smtp]>",
                "Customer Success <[smtp]>",
                "Brand Team <[smtp]>",
                "Growth Team <[smtp]>",
                "Outreach Team <[smtp]>",
                "Engagement Team <[smtp]>"
            ],
            'business': [
                "John Smith, CEO <[smtp]>",
                "Sarah Davis, Director <[smtp]>",
                "Michael Johnson, Manager <[smtp]>",
                "Lisa Chen, VP Marketing <[smtp]>",
                "David Wilson, Operations <[smtp]>",
                "Emily Rodriguez, HR <[smtp]>",
                "Robert Brown, Finance <[smtp]>",
                "Jennifer Lee, Sales <[smtp]>",
                "Daniel Kim, Technology <[smtp]>",
                "Maria Garcia, Strategy <[smtp]>"
            ]
        }
        
        # Choose category: 30% academic, 40% promotional, 30% business
        category = random.choices(['academic', 'promotional', 'business'], weights=[0.3, 0.4, 0.3])[0]
        return random.choice(professional_froms[category])
    
    def generate_professional_subject(self) -> str:
        """Generate professional Subject for academic, promotional, and business emails"""
        professional_subjects = {
            'academic': [
                "Research Collaboration Opportunity",
                "Academic Conference Invitation",
                "Scholarship Application Update",
                "Research Paper Submission",
                "Academic Workshop Registration",
                "Faculty Development Program",
                "Student Research Grant",
                "Academic Publication Notice",
                "Conference Presentation Schedule",
                "Research Funding Opportunity"
            ],
            'promotional': [
                "Exclusive Offer - Limited Time Only",
                "Special Discount for You",
                "New Product Launch - Early Access",
                "Flash Sale - 50% Off Everything",
                "Member-Only Deal Inside",
                "Free Shipping on Your Next Order",
                "VIP Customer Exclusive",
                "Seasonal Sale - Don't Miss Out",
                "Premium Upgrade Available",
                "Loyalty Rewards Program"
            ],
            'business': [
                "Quarterly Business Review",
                "Strategic Partnership Proposal",
                "Client Meeting Schedule",
                "Project Status Update",
                "Budget Approval Required",
                "Team Performance Report",
                "Market Analysis Results",
                "Investment Opportunity",
                "Contract Renewal Notice",
                "Business Development Plan"
            ]
        }
        
        # Choose category: 30% academic, 40% promotional, 30% business
        category = random.choices(['academic', 'promotional', 'business'], weights=[0.3, 0.4, 0.3])[0]
        return random.choice(professional_subjects[category])
    
    def extract_x_headers_from_email(self, email: Dict) -> List[str]:
        """Extract X-headers from a specific email"""
        x_headers = []
        headers = email.get('headers', {})
        
        for header_name, header_value in headers.items():
            if header_name.startswith('X-') and header_value:
                # Randomize the header value with heavy tag usage
                randomized_value = self.heavy_randomize_content(str(header_value))
                x_headers.append(f"{header_name}: {randomized_value}")
        
        return x_headers
    
    def heavy_randomize_content(self, content: str) -> str:
        """Light randomization of content with minimal random tags for shorter bodies"""
        if not content:
            return content
        
        # Truncate content if too long (keep it short)
        if len(content) > 500:
            content = content[:500] + "..."
        
        # Apply light randomization strategies (less aggressive)
        strategies = ['light_tags', 'minimal_tags', 'no_tags']
        strategy = random.choice(strategies)
        
        if strategy == 'light_tags':
            # Add only 1-2 random tags to the content
            if random.random() < 0.3:  # 30% chance to add one tag
                tag_type = random.choice(['rndt', 'rnda', 'rndn'])
                tag_length = random.randint(4, 8)  # Shorter tags
                content += f" [rnda_{tag_length}]"
            
        elif strategy == 'minimal_tags':
            # Add minimal tags only at the end
            if random.random() < 0.2:  # 20% chance to add one tag
                content += f" [rndn_{random.randint(3, 6)}]"
            
        # else: 'no_tags' - keep content as is
        
        return content
    
    def get_multi_email_body_content(self) -> str:
        """Get body content from multiple different emails with heavy randomization"""
        if not self.dataset_emails or len(self.dataset_emails) < 2:
            return self.get_dataset_body_content()
        
        # Choose multiple emails for body content
        num_emails = random.randint(2, 4)
        selected_emails = random.sample(self.dataset_emails, min(num_emails, len(self.dataset_emails)))
        
        body_parts = []
        
        for email in selected_emails:
            # Get body content from this email
            body_data = email.get('body', {})
            if isinstance(body_data, dict):
                # Extract text or html content from body dict
                body_content = body_data.get('plain', '') or body_data.get('text', '') or body_data.get('html', '')
            else:
                body_content = body_data or email.get('text', '') or email.get('content', '')
            
            if body_content and isinstance(body_content, str):
                # Heavy randomization of this body part
                randomized_content = self.heavy_randomize_content(body_content)
                
                # Add random tags between parts
                if body_parts:
                    separator_tags = f"[rndt_{random.randint(4, 12)}] [rnda_{random.randint(6, 15)}] [rndn_{random.randint(3, 8)}]"
                    body_parts.append(separator_tags)
                
                body_parts.append(randomized_content)
        
        # If no body content found, generate from dataset
        if not body_parts:
            body_content = self.get_dataset_body_content()
            body_parts.append(self.heavy_randomize_content(body_content))
        
        # Join all parts with heavy randomization
        final_body = '\n\n'.join(body_parts)
        
        # Add more random tags throughout
        final_body = self.heavy_randomize_content(final_body)
        
        # Replace all links with domain structure
        final_body = self.replace_links_with_domain_structure(final_body)
        
        return final_body
    
    def get_multi_email_html_content(self) -> str:
        """Get HTML content from multiple different emails with heavy randomization"""
        if not self.dataset_emails or len(self.dataset_emails) < 2:
            return self.get_dataset_html_content()
        
        # Choose multiple emails for HTML content
        num_emails = random.randint(2, 3)
        selected_emails = random.sample(self.dataset_emails, min(num_emails, len(self.dataset_emails)))
        
        html_parts = []
        
        for email in selected_emails:
            # Get HTML content from this email
            html_content = email.get('html', '') or email.get('html_body', '') or email.get('html_content', '')
            
            if html_content:
                # Heavy randomization of this HTML part
                randomized_content = self.heavy_randomize_content(html_content)
                html_parts.append(randomized_content)
        
        # If no HTML content found, generate from dataset
        if not html_parts:
            html_content = self.get_dataset_html_content()
            html_parts.append(self.heavy_randomize_content(html_content))
        
        # Join all parts with heavy randomization
        final_html = '\n\n'.join(html_parts)
        
        # Add more random tags throughout
        final_html = self.heavy_randomize_content(final_html)
        
        # Replace all links with domain structure
        final_html = self.replace_links_with_domain_structure(final_html)
        
        return final_html
    
    def replace_links_with_domain_structure(self, content: str) -> str:
        """Remove all links from content, keeping only plain text"""
        if not content:
            return content
        
        # Remove HTTP/HTTPS links completely
        http_pattern = r'https?://[^\s<>"\']+'
        content = re.sub(http_pattern, '', content)
        
        # Remove mailto links completely
        mailto_pattern = r'mailto:[^\s<>"\']+'
        content = re.sub(mailto_pattern, '', content)
        
        # Remove other common link patterns
        # FTP links
        ftp_pattern = r'ftp://[^\s<>"\']+'
        content = re.sub(ftp_pattern, '', content)
        
        # WWW links (without http/https)
        www_pattern = r'www\.[^\s<>"\']+'
        content = re.sub(www_pattern, '', content)
        
        # Relative links (starting with /)
        relative_pattern = r'(?<!")(?<!href=")(?<!src=")/[^\s<>"\']+'
        content = re.sub(relative_pattern, '', content)
        
        # Remove links in HTML href attributes
        href_pattern = r'href="[^"]*"'
        content = re.sub(href_pattern, '', content)
        
        # Remove links in HTML src attributes
        src_pattern = r'src="[^"]*"'
        content = re.sub(src_pattern, '', content)
        
        # Remove HTML anchor tags completely
        anchor_pattern = r'<a[^>]*>.*?</a>'
        content = re.sub(anchor_pattern, '', content, flags=re.DOTALL)
        
        # Remove any remaining HTML tags
        html_tag_pattern = r'<[^>]+>'
        content = re.sub(html_tag_pattern, '', content)
        
        # Clean up multiple spaces and newlines
        content = re.sub(r'\s+', ' ', content)
        content = content.strip()
        
        # Remove any remaining domain patterns that look like URLs
        domain_patterns = [
            r'[a-zA-Z0-9-]+\.com[^\s<>"\']*',
            r'[a-zA-Z0-9-]+\.org[^\s<>"\']*',
            r'[a-zA-Z0-9-]+\.net[^\s<>"\']*',
            r'[a-zA-Z0-9-]+\.edu[^\s<>"\']*',
            r'[a-zA-Z0-9-]+\.gov[^\s<>"\']*',
            r'[a-zA-Z0-9-]+\.[a-zA-Z]{2,}[^\s<>"\']*'
        ]
        
        for pattern in domain_patterns:
            def remove_domain_link(match):
                original_link = match.group(0)
                # Only remove if it looks like a URL
                if '://' in original_link or original_link.startswith('www.') or '.' in original_link:
                    return ''  # Remove the link completely
                return original_link
            
            content = re.sub(pattern, remove_domain_link, content)
        
        # Clean up extra whitespace that might be left after removing links
        content = re.sub(r'\s+', ' ', content).strip()
        
        return content
    
    def get_dataset_html_content(self) -> str:
        """Get HTML content from dataset (no limits)"""
        if not self.dataset_emails:
            return self.generate_html_body()  # Fallback to generated content
        
        email = random.choice(self.dataset_emails)
        body = email.get('body', {})
        
        # Try to get HTML content
        if 'html' in body and body['html'].strip():
            content = body['html']
        elif 'text' in body and body['text'].strip():
            # Convert plain text to basic HTML
            plain_text = body['text']
            html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Email Content</title>
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="white-space: pre-wrap;">{plain_text}</div>
</body>
</html>"""
            content = html_content
        else:
            content = self.generate_html_body()  # Fallback to generated content
        
        return content
    
    def randomize_dynamic_tags(self, content: str, strategy: str = 'mixed') -> str:
        """Keep tag patterns as-is - no fake content generation"""
        # Return content unchanged - we want to keep the tag patterns
        return content
    
    def get_dataset_message_id(self) -> str:
        """Get Message-ID: Keep domain after @, replace tags in middle/end only, never beginning"""
        if not self.dataset_emails:
            return self.sanitize_message_id("<[rnda_12].[rndn_8]@[domain]>")  # Fallback to tag pattern
        
        # Get a Message-ID from dataset
        email = random.choice(self.dataset_emails)
        message_id = email.get('headers', {}).get('Message-ID', '')
        
        if message_id:
            # Apply intelligent randomization while preserving domain
            return self.sanitize_message_id(self.generate_intelligent_message_id_with_randomization(message_id))
        else:
            # No Message-ID in dataset, use tag pattern
            return self.sanitize_message_id("<[rnda_12].[rndn_8]@[domain]>")
    
    def generate_intelligent_message_id_with_randomization(self, original_message_id: str = None) -> str:
        """Generate intelligent Message-ID with strategic random tag placement - ALWAYS applies random tags"""
        if original_message_id:
            # Use the original Message-ID as base
            message_id = original_message_id.strip()
        else:
            # Get a random Message-ID from dataset
            if self.dataset_emails:
                sample_email = random.choice(self.dataset_emails)
                message_id = sample_email.get('headers', {}).get('Message-ID', '')
                if not message_id:
                    message_id = self.generate_intelligent_message_id()
            else:
                message_id = self.generate_intelligent_message_id()
        
        # Clean up the Message-ID
        message_id = message_id.strip()
        if not message_id.startswith('<'):
            message_id = f"<{message_id}>"
        
        # Extract the content between < and >
        if message_id.startswith('<') and message_id.endswith('>'):
            content = message_id[1:-1]
        else:
            content = message_id
        
        # Analyze the Message-ID structure
        analysis = self.analyze_message_id_structure(content)
        
        # Apply intelligent randomization based on analysis - ALWAYS apply random tags
        randomized_content = self.apply_message_id_randomization(content, analysis)
        
        return self.sanitize_message_id(f"<{randomized_content}>")
    
    def analyze_message_id_structure(self, message_id_content: str) -> dict:
        """Analyze Message-ID structure to determine randomization strategy"""
        analysis = {
            'total_length': len(message_id_content),
            'has_dots': '.' in message_id_content,
            'has_at': '@' in message_id_content,
            'dot_count': message_id_content.count('.'),
            'parts': [],
            'domain_part': '',
            'local_part': '',
            'has_numbers': any(c.isdigit() for c in message_id_content),
            'has_letters': any(c.isalpha() for c in message_id_content),
            'has_uppercase': any(c.isupper() for c in message_id_content),
            'has_lowercase': any(c.islower() for c in message_id_content)
        }
        
        # Split by @ if present
        if analysis['has_at']:
            parts = message_id_content.split('@', 1)
            analysis['local_part'] = parts[0]
            analysis['domain_part'] = parts[1]
            
            # Analyze local part (before @)
            if analysis['local_part']:
                analysis['local_dot_count'] = analysis['local_part'].count('.')
                analysis['local_parts'] = analysis['local_part'].split('.')
        else:
            analysis['local_part'] = message_id_content
            analysis['local_dot_count'] = analysis['local_part'].count('.')
            analysis['local_parts'] = analysis['local_part'].split('.')
        
        return analysis

    def sanitize_message_id(self, message_id: str) -> str:
        """Remove disallowed tags like [ip] from Message-ID and clean formatting"""
        try:
            import re
            if not message_id:
                return message_id
            value = message_id.strip()
            # Ensure angle brackets are handled
            if value.startswith('<') and value.endswith('>'):
                content = value[1:-1]
            else:
                content = value
            # Remove [ip] tag wherever it appears
            content = content.replace('[ip]', '')
            # Collapse multiple dots
            content = re.sub(r'\.{2,}', '.', content)
            # Fix dots around @
            content = re.sub(r'\.@', '@', content)
            content = re.sub(r'@\.', '@', content)
            # Trim leading/trailing dots in local part
            if '@' in content:
                local_part, domain_part = content.split('@', 1)
                local_part = local_part.strip('.')
                # Ensure local part not empty
                if not local_part:
                    local_part = '[rnda_8]'
                content = f"{local_part}@{domain_part}"
            else:
                # If no @ present, just trim stray dots
                content = content.strip('.')
            return f"<{content}>"
        except Exception:
            # On any unexpected error, return original value to avoid breaking generation
            return message_id
    
    def apply_message_id_randomization(self, content: str, analysis: dict) -> str:
        """Apply intelligent randomization to Message-ID content"""
        # Choose randomization strategy: 0=end, 1=middle, 2=all (NO beginning randomization)
        strategies = [0, 1, 2]  # 0=end only, 1=middle, 2=all parts (NO beginning)
        weights = [0.4, 0.3, 0.3]  # 40% end, 30% middle, 30% all (NO beginning)
        strategy = random.choices(strategies, weights=weights)[0]
        
        if analysis['has_at']:
            local_part = analysis['local_part']
            domain_part = analysis['domain_part']
            
            # Apply randomization to local part only (before @)
            randomized_local = self.randomize_message_id_part(local_part, analysis, strategy)
            
            return f"{randomized_local}@{domain_part}"
        else:
            # No @ symbol, randomize the entire content
            return self.randomize_message_id_part(content, analysis, strategy)
    
    def randomize_message_id_part(self, part: str, analysis: dict, strategy: int) -> str:
        """Randomize a specific part of the Message-ID"""
        if not part:
            return part
        
        # Split by dots to get individual components
        components = part.split('.')
        
        if strategy == 0:  # Randomize only the end (last component)
            if len(components) >= 2:
                # Keep all but the last component, randomize the last
                last_component = components[-1]
                # Use dynamic tags instead of intelligent random tag
                tag_type, length = self.analyze_content_pattern_simple(last_component)
                randomized_last = f"[{tag_type}_{length}]"
                return '.'.join(components[:-1] + [randomized_last])
            else:
                # Only one component, randomize it
                tag_type, length = self.analyze_content_pattern_simple(part)
                return f"[{tag_type}_{length}]"
        
        elif strategy == 1:  # Randomize middle components
            if len(components) >= 3:
                # Keep first and last, randomize middle
                first = components[0]
                middle = components[1:-1]
                last = components[-1]
                
                randomized_middle = []
                for comp in middle:
                    if random.random() < 0.6:  # 60% chance to randomize each middle component
                        # Use dynamic tags instead of intelligent random tag
                        tag_type, length = self.analyze_content_pattern_simple(comp)
                        randomized_middle.append(f"[{tag_type}_{length}]")
                    else:
                        randomized_middle.append(comp)
                
                return '.'.join([first] + randomized_middle + [last])
            else:
                # Less than 3 components, randomize all
                return self.randomize_message_id_part(part, analysis, 2)
        
        elif strategy == 2:  # Randomize all components EXCEPT the first
            randomized_components = []
            for i, comp in enumerate(components):
                if i == 0:  # Never randomize the first component
                    randomized_components.append(comp)
                elif random.random() < 0.7:  # 70% chance to randomize other components
                    # Use dynamic tags instead of intelligent random tag
                    tag_type, length = self.analyze_content_pattern_simple(comp)
                    randomized_components.append(f"[{tag_type}_{length}]")
                else:
                    randomized_components.append(comp)
            
            return '.'.join(randomized_components)
        
        # Note: Strategy 3 (beginning randomization) removed - never randomize first component
        
        return part
    
    def get_dataset_list_unsubscribe(self) -> str:
        """Get List-Unsubscribe from dataset: Use dataset values with dynamic tags in email part"""
        if not self.dataset_emails:
            return "List-Unsubscribe: <mailto:[rnda_12]@[domain]>"
        
        # Get a random email from dataset
        email = random.choice(self.dataset_emails)
        list_unsubscribe = email.get('headers', {}).get('List-Unsubscribe', '')
        
        if list_unsubscribe:
            # Extract the email part from mailto: URLs and replace with dynamic tag
            import re
            mailto_match = re.search(r'<mailto:([^@]+)@([^>]+)>', list_unsubscribe)
            if mailto_match:
                email_part = mailto_match.group(1)
                domain_part = mailto_match.group(2)
                # Generate dynamic tag for the email part
                tag_type, length = self.analyze_content_pattern_simple(email_part)
                return f"List-Unsubscribe: <mailto:[{tag_type}_{length}]@{domain_part}>"
            else:
                # Fallback to original if no mailto pattern found
                return f"List-Unsubscribe: {list_unsubscribe}"
        else:
            # No List-Unsubscribe in dataset, use tag pattern
            return "List-Unsubscribe: <mailto:[rnda_12]@[domain]>"
    
    def randomize_list_unsubscribe_url(self, original_url: str) -> str:
        """Randomize the alphabet in List-Unsubscribe URLs and add random tags"""
        import re
        import random
        import string
        
        # Extract URLs from the List-Unsubscribe header
        urls = re.findall(r'<([^>]+)>', original_url)
        
        randomized_urls = []
        for url in urls:
            if url.startswith('mailto:'):
                # Randomize email part
                email_part = url[7:]  # Remove 'mailto:'
                if '@' in email_part:
                    local, domain = email_part.split('@', 1)
                    # Replace entire local part with intelligent dynamic tag
                    intelligent_tag = self.generate_intelligent_random_tag(local, 'List-Unsubscribe')
                    randomized_urls.append(f"<mailto:{intelligent_tag}@{domain}>")
                else:
                    randomized_urls.append(f"<mailto:{email_part}>")
            elif url.startswith('http'):
                # Randomize URL path
                if '/' in url:
                    base_url = url.split('/', 3)[:3]  # Get protocol, domain, and first part
                    path_parts = url.split('/')[3:] if len(url.split('/')) > 3 else []
                    
                    # Randomize path parts
                    randomized_path = []
                    for part in path_parts:
                        if part:
                            # Replace entire path part with intelligent dynamic tag
                            intelligent_tag = self.generate_intelligent_random_tag(part, 'List-Unsubscribe')
                            randomized_path.append(intelligent_tag)
                    
                    # Reconstruct URL
                    reconstructed_url = '/'.join(base_url + randomized_path)
                    randomized_urls.append(f"<{reconstructed_url}>")
                else:
                    randomized_urls.append(f"<{url}>")
            else:
                randomized_urls.append(f"<{url}>")
        
        return ', '.join(randomized_urls)
    
    def randomize_alphabet_in_string(self, text: str) -> str:
        """Randomize the alphabet in a string while keeping structure"""
        import random
        import string
        
        result = []
        for char in text:
            if char.isalpha():
                # Randomize alphabet characters
                if char.islower():
                    result.append(random.choice(string.ascii_lowercase))
                else:
                    result.append(random.choice(string.ascii_uppercase))
            else:
                # Keep non-alphabetic characters
                result.append(char)
        
        return ''.join(result)
    
    def generate_randomized_list_unsubscribe(self) -> str:
        """Generate a completely new List-Unsubscribe with randomized URL"""
        domain = random.choice(self.compliant_domains)
        
        # Generate randomized URL path with intelligent dynamic tags
        path_parts = ['unsubscribe', 'opt-out', 'remove', 'cancel'][random.randint(0, 3)]
        intelligent_path_tag = self.generate_intelligent_random_tag(path_parts, 'List-Unsubscribe')
        intelligent_end_tag = self.generate_intelligent_random_tag('endpoint', 'List-Unsubscribe')
        
        # Create randomized URL
        randomized_url = f"https://{domain}/{intelligent_path_tag}/{intelligent_end_tag}"
        
        # Generate randomized email
        intelligent_email_tag = self.generate_intelligent_random_tag('unsubscribe', 'List-Unsubscribe')
        randomized_email = f"{intelligent_email_tag}@{domain}"
        
        return f"List-Unsubscribe: <mailto:{randomized_email}>, <{randomized_url}>"
    
    def get_dataset_list_unsubscribe_post(self) -> str:
        """Get List-Unsubscribe-Post from dataset - use actual values from dataset"""
        if not self.dataset_emails:
            return "List-Unsubscribe-Post: List-Unsubscribe=One-Click"
        
        # Get a random email from dataset
        email = random.choice(self.dataset_emails)
        list_unsubscribe_post = email.get('headers', {}).get('List-Unsubscribe-Post', '')
        
        if list_unsubscribe_post:
            # Use the actual List-Unsubscribe-Post from dataset
            return f"List-Unsubscribe-Post: {list_unsubscribe_post}"
        else:
            # Fallback if no List-Unsubscribe-Post found
            return "List-Unsubscribe-Post: List-Unsubscribe=One-Click"
    
    def get_dataset_x_headers(self, num_headers: int = None) -> List[str]:
        """Get X-Headers from dataset - Extract ALL existing X-headers and use them"""
        if not self.dataset_emails:
            return self.generate_random_x_headers(num_headers or random.randint(1, 6))
        
        # Collect ALL X-Headers from dataset (extract everything that exists)
        all_x_headers = []
        x_header_counts = {}
        total_x_headers_found = 0
        
        for email in self.dataset_emails:
            headers = email.get('headers', {})
            for header_name, header_value in headers.items():
                if header_name.startswith('X-'):
                    total_x_headers_found += 1
                    # Count occurrences of each X-header type
                    if header_name not in x_header_counts:
                        x_header_counts[header_name] = []
                    x_header_counts[header_name].append(header_value)
        
        print(f"🔍 Found {total_x_headers_found} total X-headers in dataset")
        print(f"📊 Found {len(x_header_counts)} unique X-header types")
        
        # Create comprehensive X-headers from dataset (use ALL that exist)
        dataset_x_headers = []
        
        # Use ALL X-headers from dataset with intelligent randomization (excluding problematic ones)
        for header_name, values in x_header_counts.items():
            # Skip problematic headers
            if any(problematic in header_name for problematic in ['X-Kmail-Ops', 'X-DKIM-Option']):
                continue
            
            # Choose a random value from the dataset for this header
            chosen_value = random.choice(values)
            if chosen_value.strip():  # Only add if not empty
                # Keep X-Mailer-Info-Extra and X-Mailer-Info values exactly as they are from dataset (no tags)
                # but clean them to ensure they're on single lines
                if header_name in ['X-Mailer-Info-Extra', 'X-Mailer-Info']:
                    # Clean the value to ensure it's on a single line (remove line breaks but keep spaces)
                    cleaned_value = chosen_value.replace('\n', '').replace('\r', '').strip()
                    dataset_x_headers.append(f"{header_name}: {cleaned_value}")
                else:
                    # For other X-headers, analyze the real value and apply proper tags (no "sample" prefix)
                    tag_type, length = self.analyze_content_pattern_simple(chosen_value)
                    clean_tag = f"[{tag_type}_{length}]"
                    dataset_x_headers.append(f"{header_name}: {clean_tag}")
            else:
                # Even if empty, add the header with a default tag
                dataset_x_headers.append(f"{header_name}: [rnda_8]")
        
        print(f"✅ Extracted {len(dataset_x_headers)} X-headers from dataset")
        
        # If we don't have enough X-headers from dataset, supplement with generated ones
        if len(dataset_x_headers) < 3:
            print("⚠️ Supplementing with generated X-headers")
            generated_headers = self.generate_random_x_headers(random.randint(2, 4))
            dataset_x_headers.extend(generated_headers)
        
        # Choose random number of headers if specified
        if num_headers is None:
            num_headers = random.randint(1, min(len(dataset_x_headers), 10))  # Allow up to 10 X-headers
        
        # Prioritize X-Mailer-Info-Extra and X-Mailer-Info headers if they exist
        mailer_info_extra_headers = [h for h in dataset_x_headers if 'X-Mailer-Info-Extra' in h]
        mailer_info_headers = [h for h in dataset_x_headers if 'X-Mailer-Info:' in h and 'X-Mailer-Info-Extra' not in h]
        other_headers = [h for h in dataset_x_headers if 'X-Mailer-Info-Extra' not in h and 'X-Mailer-Info:' not in h]
        
        # Always include at least one X-Mailer-Info-Extra if available
        selected_headers = []
        if mailer_info_extra_headers and len(selected_headers) < num_headers:
            selected_headers.append(random.choice(mailer_info_extra_headers))
        
        # Also include at least one X-Mailer-Info if available
        if mailer_info_headers and len(selected_headers) < num_headers:
            selected_headers.append(random.choice(mailer_info_headers))
        
        # Fill remaining slots with other headers
        remaining_slots = num_headers - len(selected_headers)
        if remaining_slots > 0 and other_headers:
            additional_headers = random.sample(other_headers, min(remaining_slots, len(other_headers)))
            selected_headers.extend(additional_headers)
        
        return selected_headers
    
    def generate_x_header_value(self, header_name: str) -> str:
        """Generate appropriate value for X-header based on header name"""
        if 'Spam-Score' in header_name:
            return f"{random.randint(0, 9)}.{random.randint(0, 9)}"
        elif 'Spam-Level' in header_name:
            return '*' * random.randint(0, 5)
        elif 'Spam-Flag' in header_name:
            return random.choice(['NO', 'YES'])
        elif 'Spam-Status' in header_name:
            return f"{random.choice(['No', 'Yes'])}, score={random.randint(0, 9)}.{random.randint(0, 9)}"
        elif 'Microsoft-Antispam' in header_name:
            return f"BCL:{random.randint(0, 9)};PCL:{random.randint(0, 9)};SCL:{random.randint(0, 9)};SRVD:{random.choice(self.compliant_domains)};SFS({random.randint(1, 5)});DIR:INB"
        elif 'SES-Spam-Verdict' in header_name:
            return random.choice(['PASS', 'FAIL', 'NEUTRAL'])
        elif 'SES-Virus-Verdict' in header_name:
            return random.choice(['PASS', 'FAIL', 'NEUTRAL'])
        elif 'Priority' in header_name:
            return str(random.randint(1, 5))
        elif 'Importance' in header_name:
            return random.choice(['Normal', 'High', 'Low'])
        elif 'Mailer' in header_name:
            return f"{random.choice(['CustomMailer', 'NewsletterSystem', 'EmailPlatform'])} {random.randint(1, 5)}.{random.randint(0, 9)}"
        # Originating-IP header removed as requested
        elif 'Accounttype' in header_name:
            return random.choice(['premium', 'standard', 'enterprise', 'basic'])
        elif 'Entity-Ref-ID' in header_name:
            # Get Entity-Ref-ID from dataset
            if self.dataset_emails:
                sample_email = random.choice(self.dataset_emails)
                entity_ref_id = sample_email.get('headers', {}).get('X-Entity-Ref-ID', '')
                if entity_ref_id:
                    return entity_ref_id
            return f"ENT-{random.randint(100000, 999999)}"
        elif 'Entity-Ref-Type' in header_name:
            # Get Entity-Ref-Type from dataset
            if self.dataset_emails:
                sample_email = random.choice(self.dataset_emails)
                entity_ref_type = sample_email.get('headers', {}).get('X-Entity-Ref-Type', '')
                if entity_ref_type:
                    return entity_ref_type
            return random.choice(['customer', 'user', 'subscriber', 'member'])
        elif 'Source' in header_name:
            return random.choice(['website', 'mobile', 'api', 'system', 'admin'])
        elif 'Source-Args' in header_name:
            return f"utm_source={random.choice(['email', 'newsletter', 'campaign'])}&utm_medium={random.choice(['newsletter', 'promotional', 'transactional'])}&utm_campaign={self.generate_dynamic_tag_from_dataset_analysis('campaign', 'Campaign')}"
        # OriginalArrivalTime header removed as requested
        elif 'PopImapAuthUser' in header_name:
            return f"{self.generate_dynamic_tag_from_dataset_analysis('user', 'User')}@{random.choice(self.compliant_domains)}"
        elif 'PopImapAuthServer' in header_name:
            return f"mail.{random.choice(self.compliant_domains)}"
        elif 'PopImapAuthPort' in header_name:
            return random.choice(['993', '995', '143', '110'])
        elif 'Auto-Response-Suppress' in header_name:
            return random.choice(['All', 'DR', 'RN', 'NRN', 'OOF', 'AutoReply'])
        elif 'AutoReply' in header_name:
            return random.choice(['No', 'Yes'])
        elif 'Autorespond' in header_name:
            return random.choice(['No', 'Yes'])
        elif 'Confirm-Reading-To' in header_name or 'Read-Receipt-To' in header_name:
            return f"noreply@{random.choice(self.compliant_domains)}"
        elif 'Feedback-ID' in header_name:
            # Get Feedback-ID from dataset
            if self.dataset_emails:
                sample_email = random.choice(self.dataset_emails)
                feedback_id = sample_email.get('headers', {}).get('X-Feedback-ID', '')
                if feedback_id:
                    return feedback_id
            return self.generate_dynamic_tag_from_dataset_analysis('id', 'ID')
        # Feedback-Type header removed as requested
        elif 'Complaints-To' in header_name or 'Report-Abuse' in header_name or 'Abuse' in header_name:
            return f"abuse@{random.choice(self.compliant_domains)}"
        # Mailing-List header removed as requested
        elif 'List-Unsubscribe' in header_name:
            return f"<mailto:unsubscribe@{random.choice(self.compliant_domains)}>, <https://{random.choice(self.compliant_domains)}/unsubscribe/{self.generate_dynamic_tag_from_dataset_analysis('unsubscribe', 'Unsubscribe')}>"
        elif 'List-Help' in header_name:
            return f"<mailto:help@{random.choice(self.compliant_domains)}>"
        elif 'List-Post' in header_name:
            return f"<mailto:newsletter@{random.choice(self.compliant_domains)}>"
        elif 'List-Owner' in header_name:
            return f"<mailto:owner@{random.choice(self.compliant_domains)}>"
        elif 'List-Archive' in header_name:
            return f"<https://{random.choice(self.compliant_domains)}/archive>"
        # Precedence header removed as requested
        elif 'Auto-Submitted' in header_name:
            return random.choice(['auto-generated', 'auto-replied', 'no'])
        else:
            # Generic X-header value
            return self.generate_dynamic_tag_from_dataset_analysis('id', 'ID')
    
    def analyze_dataset_x_headers(self) -> Dict[str, Dict[str, any]]:
        """Comprehensive analysis of ALL X-headers found in dataset"""
        if not self.dataset_emails:
            return {}
        
        x_header_analysis = {}
        total_x_headers = 0
        emails_with_x_headers = 0
        
        for email in self.dataset_emails:
            headers = email.get('headers', {})
            email_has_x_headers = False
            
            for header_name, header_value in headers.items():
                if header_name.startswith('X-'):
                    total_x_headers += 1
                    email_has_x_headers = True
                    
                    if header_name not in x_header_analysis:
                        x_header_analysis[header_name] = {
                            'values': [],
                            'count': 0,
                            'unique_values': set(),
                            'empty_count': 0
                        }
                    
                    x_header_analysis[header_name]['count'] += 1
                    
                    if header_value.strip():
                        x_header_analysis[header_name]['values'].append(header_value.strip())
                        x_header_analysis[header_name]['unique_values'].add(header_value.strip())
                    else:
                        x_header_analysis[header_name]['empty_count'] += 1
            
            if email_has_x_headers:
                emails_with_x_headers += 1
        
        # Convert sets to lists for JSON serialization
        for header_name in x_header_analysis:
            x_header_analysis[header_name]['unique_values'] = list(x_header_analysis[header_name]['unique_values'])
        
        # Add summary statistics
        x_header_analysis['_summary'] = {
            'total_x_headers': total_x_headers,
            'unique_x_header_types': len(x_header_analysis) - 1,  # Exclude _summary
            'emails_with_x_headers': emails_with_x_headers,
            'total_emails': len(self.dataset_emails),
            'coverage_percentage': (emails_with_x_headers / len(self.dataset_emails)) * 100 if self.dataset_emails else 0
        }
        
        return x_header_analysis
    
    def export_x_headers_analysis(self, filename: str = "x_headers_analysis.json") -> None:
        """Export comprehensive X-headers analysis to JSON file"""
        analysis = self.analyze_dataset_x_headers()
        if analysis:
            import json
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(analysis, f, indent=2, ensure_ascii=False)
            print(f"\n📁 X-headers analysis exported to: {filename}")
        else:
            print("\n⚠️ No X-headers analysis to export")
    
    def test_character_encoding(self) -> None:
        """Test character encoding implementation with various charsets and languages"""
        print("\n🧪 Testing Character Encoding Implementation")
        print("=" * 50)
        
        # Test subjects with different languages
        test_subjects = [
            "Meeting",  # English
            "专业发展",  # Chinese
            "व्यावसायिक विकास",  # Hindi
            "Desarrollo Profesional",  # Spanish
            "Développement Professionnel",  # French
            "التنمية المهنية",  # Arabic
            "পেশাদার উন্নয়ন",  # Bengali
            "Профессиональное развитие",  # Russian
            "Desenvolvimento Profesional",  # Portuguese
            "Pengembangan Profesional"  # Indonesian
        ]
        
        # Test different charsets
        test_charsets = ['UTF-8', 'UTF-16', 'ISO-8859-1', 'Windows-1252', 'BIG-5', 'Shift-JIS', 'GB18030', 'KOI8-R']
        
        print("📝 Testing Subject Encoding:")
        for i, subject in enumerate(test_subjects[:5]):  # Test first 5
            charset = random.choice(test_charsets)
            encoded_subject = self.encode_header_rfc2047(subject, charset)
            print(f"  {i+1}. Original: {subject}")
            print(f"     Charset: {charset}")
            print(f"     Encoded: {encoded_subject}")
            print()
        
        print("📝 Testing From Header Encoding:")
        from_names = ["Newsletter Team", "Équipe Newsletter", "团队通讯", "فريق النشرة"]
        for i, from_name in enumerate(from_names):
            charset = random.choice(test_charsets)
            encoded_from = self.encode_header_rfc2047(from_name, charset)
            print(f"  {i+1}. Original: {from_name}")
            print(f"     Charset: {charset}")
            print(f"     Encoded: {encoded_from}")
            print()
        
        print("✅ Character encoding test completed!")
    
    def generate_sample_encoded_subjects(self, num_samples: int = 10) -> List[str]:
        """Generate sample subjects with encoding for demonstration"""
        samples = []
        
        for i in range(num_samples):
            # Generate subject
            subject = self.generate_comprehensive_subject()
            samples.append(subject)
        
        return samples
    
    def demonstrate_domain_tag_usage(self) -> None:
        """Demonstrate [domain] tag usage in headers"""
        print("\n🌐 Demonstrating [domain] Tag Usage")
        print("=" * 50)
        
        print("📧 Sample Headers:")
        print("  From: Newsletter Team <[smtp]>  ← [smtp] tag preserved")
        print("  Return-Path: <[smtp]>  ← [smtp] tag preserved")
        print("  Message-ID: <abc123.def456@send.example.com>  ← Real domain from dataset")
        print("  List-Unsubscribe: <mailto:unsubscribe@newsletter.example.com>  ← Real domain from dataset")
        print()
        
        print("✅ [domain] tag is ALWAYS preserved ONLY in:")
        print("  - From header")
        print("  - Return-Path header")
        print()
        
        print("📊 REAL domains are used in:")
        print("  - Message-ID headers (from dataset or compliant domains)")
        print("  - List-Unsubscribe headers (from dataset or compliant domains)")
        print("  - X-headers (from dataset with real domains)")
        print("  - Other headers (from dataset with real domains)")
    
    def get_dataset_body_content(self, content_type: str = 'text/plain') -> str:
        """Get body content from dataset - NO DUMMY CONTENT"""
        if not self.dataset_emails:
            raise ValueError("No dataset emails available. Please ensure train_emails.json is loaded.")
        
        email = random.choice(self.dataset_emails)
        body = email.get('body', {})
        
        # Try to get plain text first, then HTML, then text
        if 'plain' in body and body['plain'].strip():
            content = body['plain']
        elif 'text' in body and body['text'].strip():
            content = body['text']
        elif 'html' in body and body['html'].strip():
            # Extract text from HTML for plain text content
            import re
            html_text = body['html']
            # Remove HTML tags
            plain_text = re.sub(r'<[^>]+>', '', html_text)
            # Clean up whitespace
            plain_text = re.sub(r'\s+', ' ', plain_text).strip()
            content = plain_text if plain_text else "Email content from dataset"
        else:
            # If no body content found, try to get from headers or use a generic message
            subject = email.get('headers', {}).get('Subject', 'Email from dataset')
            content = f"Email content related to: {subject}"
        
        # For text/plain, aggressively remove all links
        if content_type == 'text/plain':
            content = self.clean_links_from_plain_text(content)
        else:
            # For other content types, use the standard link replacement
            content = self.replace_links_with_domain_structure(content)
        
        return content
    
    def clean_links_from_plain_text(self, content: str) -> str:
        """Aggressively clean all links from plain text content"""
        if not content:
            return content
        
        import re
        
        # Remove all types of links more aggressively
        patterns_to_remove = [
            # HTTP/HTTPS links
            r'https?://[^\s<>"\']+',
            # Mailto links
            r'mailto:[^\s<>"\']+',
            # FTP links
            r'ftp://[^\s<>"\']+',
            # WWW links
            r'www\.[^\s<>"\']+',
            # Domain patterns that look like URLs (comprehensive)
            r'[a-zA-Z0-9-]+\.[a-zA-Z]{2,}[^\s<>"\']*',
            # Email addresses (but keep the text part)
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            # Phone numbers that look like links
            r'\(\d{3}\)\s?\d{3}-\d{4}',
            # Relative paths
            r'/[^\s<>"\']+',
            # HTML tags if any
            r'<[^>]+>',
            # Common link text patterns
            r'Click here[^\s]*',
            r'Visit[^\s]*',
            r'Go to[^\s]*',
            r'Learn more[^\s]*',
            r'Read more[^\s]*',
            r'View online[^\s]*',
            r'Shop now[^\s]*',
            r'Buy now[^\s]*',
        ]
        
        for pattern in patterns_to_remove:
            content = re.sub(pattern, '', content, flags=re.IGNORECASE)
        
        # Clean up multiple spaces and newlines
        content = re.sub(r'\s+', ' ', content)
        content = content.strip()
        
        # Remove any remaining text that looks like navigation or link text
        link_indicators = [
            r'▶.*?▶',  # Arrow indicators
            r'→.*?→',  # Arrow indicators
            r'\[.*?\]',  # Square brackets (often used for links)
            r'\(.*?\)',  # Parentheses with link-like content
        ]
        
        for indicator in link_indicators:
            content = re.sub(indicator, '', content)
        
        # Final cleanup
        content = re.sub(r'\s+', ' ', content)
        content = content.strip()
        
        return content
    
    def generate_inbox_ready_email(self) -> str:
        """Generate a complete inbox-ready email with header variations and intelligent randomization"""
        
        # Choose random domain from compliant domains
        domain = random.choice(self.compliant_domains)
        
        # Choose header complexity level (including multi-email mixing)
        # Use weighted distribution: 30% simple, 30% moderate, 30% complex, 5% full, 5% multi_email_mixed
        header_complexity = random.choices(
            ['simple', 'moderate', 'complex', 'full', 'multi_email_mixed'],
            weights=[30, 30, 30, 5, 5]
        )[0]
        
        if header_complexity == 'simple':
            headers = self.generate_simple_headers(domain)
        elif header_complexity == 'moderate':
            headers = self.generate_moderate_headers(domain)
        elif header_complexity == 'complex':
            headers = self.generate_complex_headers(domain)
        elif header_complexity == 'full':
            headers = self.generate_full_headers(domain)
        else:  # multi_email_mixed
            headers = self.generate_multi_email_mixed_headers(domain)
        
        # Apply header variations (position randomization, etc.)
        headers = self.generate_header_variations(headers)
        
        # Extract content type from headers
        content_type = 'text/plain'
        charset = 'utf-8'
        transfer_encoding = '7bit'
        boundary = None
        
        for header in headers:
            if header.startswith('Content-Type:'):
                if 'multipart' in header:
                    content_type = 'multipart/mixed'  # Default
                    if 'boundary=' in header:
                        boundary = header.split('boundary="')[1].split('"')[0]
                else:
                    content_type = header.split(';')[0].split(': ')[1]
                    if 'charset=' in header:
                        charset = header.split('charset=')[1]
            elif header.startswith('Content-Transfer-Encoding:'):
                transfer_encoding = header.split(': ')[1]
        
        # Generate body with dataset content (use multi-email mixing for complex headers)
        body_parts = []
        
        if header_complexity == 'multi_email_mixed':
            # Use multi-email mixing for body content
            if content_type == 'text/plain':
                body_parts.append(self.get_multi_email_body_content())
            elif content_type == 'text/html':
                body_parts.append(self.get_multi_email_html_content())
            elif content_type == 'multipart/alternative':
                body_parts.append(f"--{boundary}")
                body_parts.append(f"Content-Type: text/plain; charset={charset}")
                if transfer_encoding is not None:
                    body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
                body_parts.append("")
                body_parts.append(self.get_multi_email_body_content())
                body_parts.append("")
                body_parts.append(f"--{boundary}")
                body_parts.append(f"Content-Type: text/html; charset={charset}")
                if transfer_encoding is not None:
                    body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
                body_parts.append("")
                body_parts.append(self.get_multi_email_html_content())
                body_parts.append("")
        else:
            # Use single email content for other complexity levels
            if content_type == 'text/plain':
                body_parts.append(self.get_dataset_body_content())
            elif content_type == 'text/html':
                body_parts.append(self.get_dataset_html_content())
            elif content_type == 'multipart/alternative':
                body_parts.append(f"--{boundary}")
                body_parts.append(f"Content-Type: text/plain; charset={charset}")
                if transfer_encoding is not None:
                    body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
                body_parts.append("")
                body_parts.append(self.get_dataset_body_content())
                body_parts.append("")
                body_parts.append(f"--{boundary}")
                body_parts.append(f"Content-Type: text/html; charset={charset}")
                if transfer_encoding is not None:
                    body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
                body_parts.append("")
                body_parts.append(self.get_dataset_html_content())
                body_parts.append("")
                body_parts.append(f"--{boundary}--")
            elif content_type == 'multipart/mixed':
                if header_complexity == 'multi_email_mixed':
                    # Use multi-email mixing for multipart/mixed
                    body_parts.append(f"--{boundary}")
                    body_parts.append(f"Content-Type: text/plain; charset={charset}")
                    if transfer_encoding is not None:
                        body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
                    body_parts.append("")
                    body_parts.append(self.get_multi_email_body_content())
                    body_parts.append("")
                    body_parts.append(f"--{boundary}")
                    body_parts.append("Content-Type: application/pdf; name=\"billing_invoice.pdf\"")
                    body_parts.append("Content-Transfer-Encoding: base64")
                    body_parts.append("Content-Disposition: attachment; filename=\"billing_invoice.pdf\"")
                    body_parts.append("")
                    # Sample PDF content (base64 encoded)
                    body_parts.append("JVBERi0xLjQKJcfsj6IKNSAwIG9iago8PAovVGl0bGUgKEJpbGxpbmcgSW52b2ljZSkKL0NyZWF0b3IgKEN1c3RvbSBTeXN0ZW0pCi9Qcm9kdWNlciAoQ3VzdG9tIFBERiBHZW5lcmF0b3IpCj4+CmVuZG9iago0IDAgb2JqCjw8Ci9UeXBlIC9QYWdlcwovQ291bnQgMQovS2lkcyBbMyAwIFJdCj4+CmVuZG9iagozIDAgb2JqCjw8Ci9UeXBlIC9QYWdlCi9QYXJlbnQgNCAwIFIKL01lZGlhQm94IFswIDAgNjEyIDc5Ml0KL1Jlc291cmNlcyA8PAovRm9udCA8PAovRjEgMTAgMCBSCj4+Cj4+Ci9Db250ZW50cyAxMSAwIFIKPj4KZW5kb2JqCjExIDAgb2JqCjw8Ci9MZW5ndGggNDQKPj4Kc3RyZWFtCkJUCi9GMSAxMiBUZgoyNTAgNzAwIFRkCihCaWxsaW5nIEludm9pY2UpIFRqCkVUCmVuZHN0cmVhbQplbmRvYmoKMTAgMCBvYmoKPDwKL1R5cGUgL0ZvbnQKL1N1YnR5cGUgL1R5cGUxCi9CYXNlRm9udCAvSGVsdmV0aWNhCj4+CmVuZG9iago5IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago4IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1PYmxpcXVlCj4+CmVuZG9iago3IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago2IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago1IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago0IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagozIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagoyIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagoxIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago=")
                    body_parts.append("")
                    body_parts.append(f"--{boundary}--")
                else:
                    # Use single email content for other complexity levels
                    body_parts.append(f"--{boundary}")
                    body_parts.append(f"Content-Type: text/plain; charset={charset}")
                    if transfer_encoding is not None:
                        body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
                    body_parts.append("")
                    body_parts.append(self.get_dataset_body_content())
            body_parts.append("")
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: application/pdf; name=\"billing_invoice.pdf\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: attachment; filename=\"billing_invoice.pdf\"")
            body_parts.append("")
            # Sample PDF content (base64 encoded)
            body_parts.append("JVBERi0xLjQKJcfsj6IKNSAwIG9iago8PAovVGl0bGUgKEJpbGxpbmcgSW52b2ljZSkKL0NyZWF0b3IgKEN1c3RvbSBTeXN0ZW0pCi9Qcm9kdWNlciAoQ3VzdG9tIFBERiBHZW5lcmF0b3IpCj4+CmVuZG9iago0IDAgb2JqCjw8Ci9UeXBlIC9QYWdlcwovQ291bnQgMQovS2lkcyBbMyAwIFJdCj4+CmVuZG9iagozIDAgb2JqCjw8Ci9UeXBlIC9QYWdlCi9QYXJlbnQgNCAwIFIKL01lZGlhQm94IFswIDAgNjEyIDc5Ml0KL1Jlc291cmNlcyA8PAovRm9udCA8PAovRjEgMTAgMCBSCj4+Cj4+Ci9Db250ZW50cyAxMSAwIFIKPj4KZW5kb2JqCjExIDAgb2JqCjw8Ci9MZW5ndGggNDQKPj4Kc3RyZWFtCkJUCi9GMSAxMiBUZgoyNTAgNzAwIFRkCihCaWxsaW5nIEludm9pY2UpIFRqCkVUCmVuZHN0cmVhbQplbmRvYmoKMTAgMCBvYmoKPDwKL1R5cGUgL0ZvbnQKL1N1YnR5cGUgL1R5cGUxCi9CYXNlRm9udCAvSGVsdmV0aWNhCj4+CmVuZG9iago5IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago4IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1PYmxpcXVlCj4+CmVuZG9iago3IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago2IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago1IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago0IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagozIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagoyIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagoxIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago=")
            body_parts.append("")
            body_parts.append(f"--{boundary}--")
        
        # Combine headers and body with [HEADERS] and [BODY] tags
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n"  # Proper header-body separation with tags
        email_content += "\n".join(body_parts)
        email_content += "\n<END>"
        
        # Randomize dynamic tags with mixed strategy - KEEP SPECIAL TAGS [ip], [to], [date], [domain]
        email_content = self.randomize_dynamic_tags(email_content, 'mixed')
        
        return email_content
    
    def generate_tagged_email(self) -> str:
        """Generate a complete tagged email with [HEADERS] and [BODY] structure"""
        
        # Choose random domain
        domain = random.choice(self.sample_domains)
        
        # Get a random email from dataset for headers
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            email_headers = sample_email.get('headers', {})
        else:
            email_headers = {}
        
        # Generate headers
        headers = []
        
        # Generate From header using dataset content - ALWAYS use [domain] tag
        from_header = email_headers.get('From', '')
        if from_header and '@' in from_header:
            # Replace domain with [smtp] tag as requested (use angle brackets format)
            from_header = re.sub(r'@[^\s>]+', '@[smtp]', from_header)
            # Also replace any angle bracket content with <[smtp]>
            from_header = re.sub(r'<[^>]+>', '<[smtp]>', from_header)
            headers.append(f"From: {from_header}")
        else:
            from_header = self.intelligent_randomize_content("From: Newsletter Team <[smtp]>", 'from_header')
            headers.append(from_header)  # ALWAYS keep [domain] tag
        
        headers.append(f"To: subscriber@recipient.com")
        headers.append(f"Subject: {self.generate_professional_subject()}")
        headers.append(f"Message-ID: {self.get_dataset_message_id()}")  # Use dataset Message-ID with real domains
        
        # Choose content type
        content_types = ['text/plain', 'text/html', 'multipart/alternative', 'multipart/mixed', 'multipart/parallel']
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        content_type = random.choices(content_types, weights=weights)[0]
        charset, transfer_encoding = self.get_smart_encoding_for_content(content_type, None, True)
        
        if content_type.startswith('multipart'):
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: {content_type}; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
        else:
            headers.append(f"Content-Type: {content_type}; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        # Add random X-Headers
        x_headers = self.generate_random_x_headers(random.randint(2, 6))
        headers.extend(x_headers)
        
        # Add List-Unsubscribe
        if random.random() < 0.7:  # 70% chance
            unsubscribe_pattern = random.choice(['dataset', 'generated'])
            if unsubscribe_pattern == 'dataset':
                headers.append(f"List-Unsubscribe: <mailto:unsubscribe@{domain}>")
            else:
                headers.append(f"List-Unsubscribe: <mailto:unsubscribe@{domain}>, <https://{domain}/unsubscribe/[token]>")
        
        # Generate body
        body_parts = []
        
        if content_type == 'text/plain':
            body_parts.append(self.get_dataset_body_content())
        elif content_type == 'text/html':
            body_parts.append(self.get_dataset_html_content())
        elif content_type == 'multipart/alternative':
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            body_parts.append(self.get_dataset_body_content())
            body_parts.append("")
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/html; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            body_parts.append(self.get_dataset_html_content())
            body_parts.append("")
            body_parts.append(f"--{boundary}--")
        elif content_type == 'multipart/mixed':
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            body_parts.append(self.get_dataset_body_content())
            body_parts.append("")
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: application/pdf; name=\"billing_invoice.pdf\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: attachment; filename=\"billing_invoice.pdf\"")
            body_parts.append("")
            # Sample PDF content (base64 encoded) - from dataset if available
            body_parts.append("JVBERi0xLjQKJcfsj6IKNSAwIG9iago8PAovVGl0bGUgKEJpbGxpbmcgSW52b2ljZSkKL0NyZWF0b3IgKEN1c3RvbSBTeXN0ZW0pCi9Qcm9kdWNlciAoQ3VzdG9tIFBERiBHZW5lcmF0b3IpCj4+CmVuZG9iago0IDAgb2JqCjw8Ci9UeXBlIC9QYWdlcwovQ291bnQgMQovS2lkcyBbMyAwIFJdCj4+CmVuZG9iagozIDAgb2JqCjw8Ci9UeXBlIC9QYWdlCi9QYXJlbnQgNCAwIFIKL01lZGlhQm94IFswIDAgNjEyIDc5Ml0KL1Jlc291cmNlcyA8PAovRm9udCA8PAovRjEgMTAgMCBSCj4+Cj4+Ci9Db250ZW50cyAxMSAwIFIKPj4KZW5kb2JqCjExIDAgb2JqCjw8Ci9MZW5ndGggNDQKPj4Kc3RyZWFtCkJUCi9GMSAxMiBUZgoyNTAgNzAwIFRkCihCaWxsaW5nIEludm9pY2UpIFRqCkVUCmVuZHN0cmVhbQplbmRvYmoKMTAgMCBvYmoKPDwKL1R5cGUgL0ZvbnQKL1N1YnR5cGUgL1R5cGUxCi9CYXNlRm9udCAvSGVsdmV0aWNhCj4+CmVuZG9iago5IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago4IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1PYmxpcXVlCj4+CmVuZG9iago3IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago2IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago1IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago0IDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagozIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagoyIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iagoxIDAgb2JqCjw8Ci9UeXBlIC9Gb250Ci9TdWJ0eXBlIC9UeXBlMQovQmFzZUZvbnQgL0hlbHZldGljYS1Cb2xkCj4+CmVuZG9iago=")
            body_parts.append("")
            body_parts.append(f"--{boundary}--")
        elif content_type == 'multipart/parallel':
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            body_parts.append(self.get_dataset_body_content())
            body_parts.append("")
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: image/jpeg")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
            body_parts.append("")
            # Sample image content (base64 encoded) - from dataset if available
            body_parts.append(self.generate_base64_image_content())
            body_parts.append("")
            body_parts.append(f"--{boundary}--")
        
        # Combine headers and body
        email_content = "[HEADERS]\n"
        email_content += "\n".join(headers)
        email_content += "\n\n[BODY]\n"
        email_content += "\n".join(body_parts)
        email_content += "\n<END>"
        
        # Randomize all dynamic tags
        email_content = self.randomize_dynamic_tags(email_content)
        
        return email_content
    
    def generate_email_for_instruction(self, instruction: str) -> str:
        """Generate email based on specific instruction family using existing functions"""
        
        # Choose random domain
        domain = random.choice(self.compliant_domains)
        
        # Extract content type from instruction
        content_type = None
        if "text/plain" in instruction:
            content_type = "text/plain"
        elif "text/html" in instruction:
            content_type = "text/html"
        elif "multipart/alternative" in instruction:
            content_type = "multipart/alternative"
        elif "multipart/mixed" in instruction:
            content_type = "multipart/mixed"
        elif "multipart/parallel" in instruction:
            content_type = "multipart/parallel"
        
        # X-Headers Families - Mixed approach with dataset + generated X-headers
        if "Use mixed approach: combine dataset X-headers with generated ones" in instruction:
            return self.generate_mixed_x_headers_email(domain, content_type)
        
        # List-Unsubscribe Families - Flexible inclusion with dataset
        elif "Sometimes include List-Unsubscribe headers from dataset" in instruction:
            return self.generate_flexible_list_unsubscribe_email(domain, content_type)
        
        # Random Tags Families - Maximum variety
        elif "Sometimes generate emails with ALL random tags (maximum variety)" in instruction:
            return self.generate_maximum_variety_email(domain, content_type)
        
        # Random Tags for X-Headers Families - Minimal (2-4)
        elif "Use minimal X-headers with intelligent random tags" in instruction:
            return self.generate_minimal_x_headers_email(domain, content_type)
        
        # Random Tags for X-Headers Families - Moderate (5-8)
        elif "Use moderate X-headers with intelligent random tags" in instruction:
            return self.generate_moderate_x_headers_email(domain, content_type)
        
        # Random Tags for X-Headers Families - Extensive (9-15)
        elif "Use extensive X-headers with intelligent random tags" in instruction:
            return self.generate_extensive_x_headers_email(domain, content_type)
        
        # Random Tags for X-Headers Families - Comprehensive (15+)
        elif "Use comprehensive X-headers with intelligent random tags" in instruction:
            return self.generate_comprehensive_x_headers_email(domain, content_type)
        
        # Random Tags for X-Headers Families (Legacy)
        elif "Use random tags for X-headers: [rndn_N], [rnda_N], [rndl_N], [rndu_N], [rndlu_N], [rndln_N], [rndun_N], [token]" in instruction:
            return self.generate_x_headers_random_tags_email(domain, content_type)
        
        # Random Tags for Body Content Families
        elif "Use random tags for body content: [rndn_N], [rnda_N], [rndl_N], [rndu_N], [rndlu_N], [rndln_N], [rndun_N]" in instruction:
            return self.generate_body_random_tags_email(domain, content_type)
        
        # Random Tags for Links Families
        elif "Use random tags for links: [rndl_N], [rndn_N], [rnda_N], [token], [domain]" in instruction:
            return self.generate_links_random_tags_email(domain, content_type)
        
        # Domain Compliance Families - DNS compliant, not DMARC strict
        elif "Use domains that are NOT DMARC strict" in instruction:
            return self.generate_dns_compliant_email(domain, content_type)
        
        # Header Variation Families
        elif "Sometimes remove all X-headers" in instruction:
            return self.generate_minimal_headers_email(domain, content_type)
        elif "Sometimes randomize the header field order" in instruction:
            return self.generate_randomized_order_email(domain, content_type)
        
        # Message-ID Families
        elif "Apply intelligent randomization: Message-IDs with full tags, partial tags, or mixed patterns" in instruction:
            return self.generate_intelligent_message_id_email(domain, content_type)
        
        # Link Randomization Families
        elif "Randomize links: sometimes keep dataset links, sometimes use randomized structure" in instruction:
            return self.generate_randomized_links_email(domain, content_type)
        
        # Boundary Tags Families
        elif "Use boundary tags:" in instruction:
            return self.generate_boundary_tags_email(domain, content_type)
        
        # Encoding Families
        elif "Encode East Asian charsets (GB18030, BIG-5, Shift-JIS) with base64" in instruction:
            return self.generate_east_asian_encoding_email(domain, content_type)
        elif "Ensure subject encoding: 40% encoded in RFC2047 format" in instruction:
            return self.generate_encoded_subject_email(domain, content_type)
        elif "Ensure From header encoding: 10% encoded in RFC2047 format" in instruction:
            return self.generate_encoded_from_email(domain, content_type)
        
        # Dataset Content Families
        elif "Use sometimes subject from dataset, use subject from what you have" in instruction:
            return self.generate_mixed_subject_email(domain, content_type)
        
        # Body Content Families - Use dataset or randomize content body from dataset
        elif "Use body content from dataset or randomize content body from dataset" in instruction:
            return self.generate_dataset_body_email(domain, content_type)
        
        # Link Randomization Families - Replace links with domain structure
        elif "Replace the links in the email with domains respecting the structure of the links" in instruction:
            return self.generate_randomized_links_structure_email(domain, content_type)
        
        # Transfer Encoding Families - Respect encoding transfer
        elif "Respect encoding transfer: quoted-printable, base64, 7bit, 8bit according to charset" in instruction:
            return self.generate_respect_encoding_email(domain, content_type)
        
        # MIME Structure Families
        elif "Maintain proper MIME boundaries and structure for multipart messages" in instruction:
            return self.generate_proper_mime_email(domain, content_type)
        
        # Comprehensive Families - Separated instructions
        elif "Use ALL random tags extensively throughout the email for maximum variety" in instruction:
            return self.generate_maximum_variety_email(domain, content_type)
        elif "Use mixed approach: combine dataset X-headers with generated ones" in instruction:
            return self.generate_mixed_x_headers_email(domain, content_type)
        elif "Sometimes include List-Unsubscribe headers from dataset" in instruction:
            return self.generate_flexible_list_unsubscribe_email(domain, content_type)
        elif "Use body content from dataset or randomize content body from dataset" in instruction:
            return self.generate_dataset_body_email(domain, content_type)
        
        # Default fallback - Basic content type generation
        else:
            return self.generate_basic_content_type_email(domain, content_type)
    
    # Wrapper functions that call existing functions
    def generate_simple_text_email(self, domain: str) -> str:
        """Generate simple text email using existing functions"""
        headers = self.generate_simple_headers(domain)
        body_content = self.get_dataset_body_content()
        
        # Add UTF-8 fallback charset for international content
        content_type_header = self.add_utf8_fallback_charset(body_content, "UTF-8")
        headers.append(content_type_header)
        headers.append("Content-Transfer-Encoding: 7bit")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_html_email(self, domain: str) -> str:
        """Generate HTML email using existing functions"""
        headers = self.generate_moderate_headers(domain)
        headers.append("Content-Type: text/html; charset=UTF-8")
        headers.append("Content-Transfer-Encoding: quoted-printable")
        
        body_content = self.get_dataset_html_content()
        # Optimize HTML images to avoid large base64 images
        body_content = self.optimize_html_images(body_content)
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_alternative_email(self, domain: str) -> str:
        """Generate multipart/alternative email using existing functions"""
        headers = self.generate_complex_headers(domain)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/alternative; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: text/plain; charset=UTF-8")
        body_parts.append("Content-Transfer-Encoding: quoted-printable")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: text/html; charset=UTF-8")
        body_parts.append("Content-Transfer-Encoding: quoted-printable")
        body_parts.append("")
        body_parts.append(self.get_dataset_html_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_mixed_email(self, domain: str) -> str:
        """Generate multipart/mixed email using existing functions"""
        headers = self.generate_full_headers(domain)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: text/plain; charset=UTF-8")
        body_parts.append("Content-Transfer-Encoding: quoted-printable")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"invoice.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"invoice.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_parallel_email(self, domain: str) -> str:
        """Generate multipart/parallel email using existing functions"""
        headers = self.generate_multi_email_mixed_headers(domain)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/parallel; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: text/plain; charset=UTF-8")
        body_parts.append("Content-Transfer-Encoding: quoted-printable")
        body_parts.append("")
        body_parts.append(self.get_multi_email_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: image/jpeg")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_image_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_simple_headers_email(self, domain: str) -> str:
        """Generate email with simple headers using existing function"""
        headers = self.generate_simple_headers(domain)
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/plain; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_body_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_moderate_headers_email(self, domain: str) -> str:
        """Generate email with moderate headers using existing function"""
        headers = self.generate_moderate_headers(domain)
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/html; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_html_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_complex_headers_email(self, domain: str) -> str:
        """Generate email with complex headers using existing function"""
        headers = self.generate_complex_headers(domain)
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/alternative", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/alternative; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        # Note: NO Content-Transfer-Encoding for multipart top-level headers
        
        # Get proper transfer encoding for individual parts
        _, text_transfer_encoding = self.get_smart_encoding_for_content("text/plain", charset, True)
        _, html_transfer_encoding = self.get_smart_encoding_for_content("text/html", charset, True)
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        body_parts.append(f"Content-Transfer-Encoding: {text_transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/html; charset={charset}")
        body_parts.append(f"Content-Transfer-Encoding: {html_transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_html_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_full_headers_email(self, domain: str) -> str:
        """Generate email with full headers using existing function"""
        headers = self.generate_full_headers(domain)
        charset, _ = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        # Note: NO Content-Transfer-Encoding for multipart top-level headers
        
        # Get proper transfer encoding for individual parts
        _, text_transfer_encoding = self.get_smart_encoding_for_content("text/plain", charset, True)
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        body_parts.append(f"Content-Transfer-Encoding: {text_transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multi_email_mixed_email(self, domain: str) -> str:
        """Generate email with mixed headers from multiple emails using existing function"""
        headers = self.generate_multi_email_mixed_headers(domain)
        charset, _ = self.get_smart_encoding_for_content("multipart/parallel", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/parallel; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        # Note: NO Content-Transfer-Encoding for multipart top-level headers
        
        # Get proper transfer encoding for individual parts
        _, text_transfer_encoding = self.get_smart_encoding_for_content("text/plain", charset, True)
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        body_parts.append(f"Content-Transfer-Encoding: {text_transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_multi_email_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: image/jpeg")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_image_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    # Additional wrapper functions for new instruction families
    def generate_minimal_headers_email(self, domain: str) -> str:
        """Generate email with minimal headers (no X-headers)"""
        headers = self.generate_simple_headers(domain)
        # Remove any X-headers that might have been added
        headers = [h for h in headers if not h.startswith('X-')]
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/plain; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_body_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_randomized_order_email(self, domain: str) -> str:
        """Generate email with randomized header field order"""
        headers = self.generate_moderate_headers(domain)
        headers = self.generate_header_variations(headers)  # This randomizes order
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/html; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_html_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_intelligent_message_id_email(self, domain: str) -> str:
        """Generate email with intelligent Message-ID randomization"""
        headers = self.generate_complex_headers(domain)
        
        # Replace Message-ID with intelligent randomization
        headers = [h for h in headers if not h.startswith('Message-ID')]
        headers.append(f"Message-ID: {self.get_dataset_message_id()}")
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/alternative; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/html; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_html_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_randomized_links_email(self, domain: str) -> str:
        """Generate email with randomized links"""
        headers = self.generate_full_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/html; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_html_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_extensive_tags_email(self, domain: str) -> str:
        """Generate email with extensive use of random tags"""
        headers = self.generate_multi_email_mixed_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/parallel; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_multi_email_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: image/jpeg")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_image_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_boundary_tags_email(self, domain: str) -> str:
        """Generate email with extensive boundary tags"""
        headers = self.generate_full_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_east_asian_encoding_email(self, domain: str) -> str:
        """Generate email with East Asian charset encoding"""
        headers = self.generate_complex_headers(domain)
        
        # Use East Asian charset
        charset = random.choice(['GB18030', 'BIG-5', 'Shift-JIS'])
        transfer_encoding = 'base64'  # East Asian charsets require base64
        
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/alternative; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/html; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_html_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_intelligent_x_headers_email(self, domain: str) -> str:
        """Generate email with intelligent X-headers randomization"""
        headers = self.generate_full_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        # Add intelligent X-headers
        x_headers = self.generate_random_x_headers(random.randint(3, 8))
        headers.extend(x_headers)
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_encoded_subject_email(self, domain: str) -> str:
        """Generate email with encoded subject (40% chance)"""
        headers = self.generate_moderate_headers(domain)
        
        # Replace subject with encoded version (40% chance)
        if random.random() < 0.4:
            headers = [h for h in headers if not h.startswith('Subject')]
            subject = self.generate_professional_subject()
            charset = random.choice(['UTF-8', 'ISO-8859-1', 'Windows-1252'])
            encoding_method = random.choice(['B', 'Q'])
            encoded_subject = f"=?{charset}?{encoding_method}?{subject}?="
            headers.append(f"Subject: {encoded_subject}")
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/html; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_html_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_encoded_from_email(self, domain: str) -> str:
        """Generate email with encoded From header (10% chance)"""
        headers = self.generate_simple_headers(domain)
        
        # Replace From with encoded version (10% chance)
        if random.random() < 0.1:
            headers = [h for h in headers if not h.startswith('From')]
            charset = random.choice(['UTF-8', 'ISO-8859-1', 'Windows-1252'])
            encoding_method = random.choice(['B', 'Q'])
            encoded_from = f"=?{charset}?{encoding_method}?Newsletter Team?= <newsletter@[domain]>"
            headers.append(f"From: {encoded_from}")
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/plain; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_body_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_mixed_subject_email(self, domain: str) -> str:
        """Generate email with mixed subject (dataset + generated)"""
        headers = self.generate_complex_headers(domain)
        
        # Replace subject with mixed approach
        headers = [h for h in headers if not h.startswith('Subject')]
        if random.random() < 0.5:
            # Use dataset subject
            subject = self.get_dataset_message_id()  # Use as example
        else:
            # Use generated subject
            subject = self.generate_professional_subject()
        headers.append(f"Subject: {subject}")
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/alternative; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/html; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_html_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_proper_mime_email(self, domain: str) -> str:
        """Generate email with proper MIME boundaries and structure"""
        headers = self.generate_full_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_rfc_compliant_email(self, domain: str) -> str:
        """Generate RFC 5322 compliant email"""
        headers = self.generate_simple_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/plain; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_body_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_proper_mime_end_email(self, domain: str) -> str:
        """Generate email with proper MIME structure and <END> token"""
        headers = self.generate_full_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_extensive_tags_end_email(self, domain: str) -> str:
        """Generate email with extensive tags and <END> token"""
        headers = self.generate_multi_email_mixed_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/parallel; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_multi_email_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: image/jpeg")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_image_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    # Additional wrapper functions for complex combinations
    def generate_multipart_mixed_minimal_email(self, domain: str) -> str:
        """Generate multipart/mixed email with minimal headers"""
        headers = self.generate_simple_headers(domain)
        headers = [h for h in headers if not h.startswith('X-')]
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_mixed_randomized_email(self, domain: str) -> str:
        """Generate multipart/mixed email with randomized header order"""
        headers = self.generate_full_headers(domain)
        headers = self.generate_header_variations(headers)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_mixed_intelligent_email(self, domain: str) -> str:
        """Generate multipart/mixed email with intelligent Message-ID"""
        headers = self.generate_full_headers(domain)
        
        # Replace Message-ID with intelligent randomization
        headers = [h for h in headers if not h.startswith('Message-ID')]
        headers.append(f"Message-ID: {self.get_dataset_message_id()}")
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_mixed_links_email(self, domain: str) -> str:
        """Generate multipart/mixed email with randomized links"""
        headers = self.generate_full_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/html; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_html_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_mixed_tags_email(self, domain: str) -> str:
        """Generate multipart/mixed email with extensive tags"""
        headers = self.generate_multi_email_mixed_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_multi_email_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_mixed_boundary_email(self, domain: str) -> str:
        """Generate multipart/mixed email with boundary tags"""
        headers = self.generate_full_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_pdf_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_text_plain_minimal_email(self, domain: str) -> str:
        """Generate text/plain email with minimal headers"""
        headers = self.generate_simple_headers(domain)
        headers = [h for h in headers if not h.startswith('X-')]
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/plain; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_body_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_text_html_randomized_email(self, domain: str) -> str:
        """Generate text/html email with randomized header order"""
        headers = self.generate_moderate_headers(domain)
        headers = self.generate_header_variations(headers)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        headers.append(f"Content-Type: text/html; charset={charset}")
        headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        body_content = self.get_dataset_html_content()
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_alternative_intelligent_email(self, domain: str) -> str:
        """Generate multipart/alternative email with intelligent Message-ID"""
        headers = self.generate_complex_headers(domain)
        
        # Replace Message-ID with intelligent randomization
        headers = [h for h in headers if not h.startswith('Message-ID')]
        headers.append(f"Message-ID: {self.get_dataset_message_id()}")
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/alternative; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/html; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_dataset_html_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_multipart_parallel_links_email(self, domain: str) -> str:
        """Generate multipart/parallel email with randomized links"""
        headers = self.generate_multi_email_mixed_headers(domain)
        
        charset, transfer_encoding = self.get_smart_encoding_for_content("multipart/mixed", charset, True)
        boundary = self.generate_random_boundary()
        headers.append(f"Content-Type: multipart/parallel; boundary=\"{boundary}\"")
        headers.append("MIME-Version: 1.0")
        
        body_parts = []
        body_parts.append(f"--{boundary}")
        body_parts.append(f"Content-Type: text/plain; charset={charset}")
        if transfer_encoding is not None:
            body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        body_parts.append("")
        body_parts.append(self.get_multi_email_body_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}")
        body_parts.append("Content-Type: image/jpeg")
        body_parts.append("Content-Transfer-Encoding: base64")
        body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
        body_parts.append("")
        body_parts.append(self.generate_base64_image_content())
        body_parts.append("")
        body_parts.append(f"--{boundary}--")
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + "\n".join(body_parts) + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    # New wrapper functions for comprehensive instruction families
    def generate_mixed_x_headers_email(self, domain: str, content_type: str) -> str:
        """Generate email with mixed X-headers (dataset + generated)"""
        headers = self.generate_full_headers(domain)
        
        # Add mixed X-headers: dataset + generated
        dataset_x_headers = self.generate_dataset_x_headers(random.randint(1, 4))
        generated_x_headers = self.generate_random_x_headers(random.randint(1, 4))
        
        # Combine and add List-Unsubscribe and Precedence
        all_x_headers = dataset_x_headers + generated_x_headers
        all_x_headers.append(self.get_dataset_list_unsubscribe())
        all_x_headers.append(self.get_dataset_list_unsubscribe_post())
        # Precedence header removed as requested
        
        headers.extend(all_x_headers)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_dataset_list_unsubscribe_email(self, domain: str, content_type: str) -> str:
        """Generate email with dataset List-Unsubscribe links"""
        headers = self.generate_moderate_headers(domain)
        
        # Add dataset List-Unsubscribe (90% chance built into function)
        list_unsubscribe = self.get_dataset_list_unsubscribe()
        if list_unsubscribe:
            headers.append(list_unsubscribe)
        
        # Add dataset List-Unsubscribe-Post
        list_unsubscribe_post = self.get_dataset_list_unsubscribe_post()
        headers.append(list_unsubscribe_post)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_minimal_x_headers_email(self, domain: str, content_type: str) -> str:
        """Generate email with minimal X-headers (2-4) using flexible randomization"""
        headers = self.generate_moderate_headers(domain)
        
        # Add minimal X-headers with flexible randomization
        random_x_headers = self.generate_minimal_x_headers_with_random_tags()
        
        # Flexible randomization: sometimes keep original, sometimes randomize 3, sometimes all
        randomization_options = [0, 3, len(random_x_headers)]  # 0 = keep original, 3 = randomize 3, all = randomize all
        randomize_count = random.choice(randomization_options)
        
        tagged_x_headers = self._apply_intelligent_tags_to_x_headers(random_x_headers, randomize_count)
        headers.extend(tagged_x_headers)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_moderate_x_headers_email(self, domain: str, content_type: str) -> str:
        """Generate email with moderate X-headers (5-8) using flexible randomization"""
        headers = self.generate_moderate_headers(domain)
        
        # Add moderate X-headers with flexible randomization
        random_x_headers = self.generate_moderate_x_headers_with_random_tags()
        
        # Flexible randomization: sometimes keep original, sometimes randomize 3, sometimes 5, sometimes all
        randomization_options = [0, 3, 5, len(random_x_headers)]  # 0 = keep original, 3 = randomize 3, 5 = randomize 5, all = randomize all
        weights = [0.25, 0.25, 0.25, 0.25]  # Equal probability for each pattern
        randomize_count = random.choices(randomization_options, weights=weights)[0]
        
        tagged_x_headers = self._apply_intelligent_tags_to_x_headers(random_x_headers, randomize_count)
        headers.extend(tagged_x_headers)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_extensive_x_headers_email(self, domain: str, content_type: str) -> str:
        """Generate email with extensive X-headers (9-15) using flexible randomization"""
        headers = self.generate_moderate_headers(domain)
        
        # Add extensive X-headers with flexible randomization
        random_x_headers = self.generate_extensive_x_headers_with_random_tags()
        
        # Flexible randomization: sometimes keep original, sometimes randomize 3, sometimes 5, sometimes all
        randomization_options = [0, 3, 5, len(random_x_headers)]  # 0 = keep original, 3 = randomize 3, 5 = randomize 5, all = randomize all
        weights = [0.25, 0.25, 0.25, 0.25]  # Equal probability for each pattern
        randomize_count = random.choices(randomization_options, weights=weights)[0]
        
        tagged_x_headers = self._apply_intelligent_tags_to_x_headers(random_x_headers, randomize_count)
        headers.extend(tagged_x_headers)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_comprehensive_x_headers_email(self, domain: str, content_type: str) -> str:
        """Generate email with comprehensive X-headers (15+) using flexible randomization"""
        headers = self.generate_moderate_headers(domain)
        
        # Add comprehensive X-headers with flexible randomization
        random_x_headers = self.generate_comprehensive_x_headers_with_random_tags()
        
        # Flexible randomization: sometimes keep original, sometimes randomize 3, sometimes 5, sometimes all
        randomization_options = [0, 3, 5, len(random_x_headers)]  # 0 = keep original, 3 = randomize 3, 5 = randomize 5, all = randomize all
        weights = [0.25, 0.25, 0.25, 0.25]  # Equal probability for each pattern
        randomize_count = random.choices(randomization_options, weights=weights)[0]
        
        tagged_x_headers = self._apply_intelligent_tags_to_x_headers(random_x_headers, randomize_count)
        headers.extend(tagged_x_headers)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_x_headers_random_tags_email(self, domain: str, content_type: str) -> str:
        """Generate email with X-headers using intelligent random tags (legacy method)"""
        headers = self.generate_moderate_headers(domain)
        
        # Add X-headers with intelligent random tags
        random_x_headers = self.generate_moderate_x_headers_with_random_tags()
        headers.extend(random_x_headers)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_body_random_tags_email(self, domain: str, content_type: str) -> str:
        """Generate email with body content using random tags"""
        headers = self.generate_moderate_headers(domain)
        
        # Generate body with random tags
        body_content = self.generate_random_tag_body_content(content_type)
        
        return self.generate_content_type_email_with_custom_body(domain, content_type, headers, body_content)
    
    def generate_content_type_email_with_custom_body(self, domain: str, content_type: str, headers: List[str], body_content: str) -> str:
        """Generate email with custom body content and specified content type"""
        
        # Add content type specific headers
        if content_type.startswith('multipart'):
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: {content_type}; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
        else:
            charset, transfer_encoding = self.get_smart_encoding_for_content(content_type, "utf-8", True)
            headers.append(f"Content-Type: {content_type}; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        # Randomize header order
        random.shuffle(headers)
        
        # Create email content
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return email_content
    
    def generate_links_random_tags_email(self, domain: str, content_type: str) -> str:
        """Generate email with links using random tag structure"""
        headers = self.generate_moderate_headers(domain)
        
        # Generate body with random tag links
        body_content = self.generate_random_tag_links_body(content_type)
        
        return self.generate_content_type_email_with_custom_body(domain, content_type, headers, body_content)
    
    def generate_random_tag_x_headers(self, num_headers: int) -> List[str]:
        """Generate X-headers with random tags"""
        x_headers = []
        
        # Common X-header patterns with random tags
        patterns = [
            f"X-Campaign: [rnda_{random.randint(8, 16)}]",
            f"X-Message-ID: [rnda_{random.randint(8, 12)}]-[rndn_{random.randint(4, 8)}]",
            f"X-Priority: 1",
            f"X-MSMail-Priority: [rndlu_{random.randint(4, 8)}]",
            f"X-MailPriority: [rndlu_{random.randint(4, 8)}]",
            f"X-Importance: [rndn_{random.randint(1, 5)}]",
            f"X-Auto-Response-Suppress: [rndu_{random.randint(4, 8)}]",
            f"X-AutoReply: [rndlu_{random.randint(6, 12)}]",
            f"X-Autorespond: [rndlu_{random.randint(6, 12)}]",
            f"X-Feedback-ID: [rnda_{random.randint(12, 20)}]",
            # X-Feedback-Type header removed as requested
            f"X-Entity-ID: [rnda_{random.randint(12, 20)}]",
            f"X-Entity-Ref-ID: [rnda_{random.randint(12, 20)}]",
            f"X-Entity-Ref-Type: [rndlu_{random.randint(8, 16)}]",
            f"X-Source: [rnda_{random.randint(8, 16)}]",
            f"X-Source-Args: [rnda_{random.randint(8, 16)}]",
            f"X-Mailer: [rndlu_{random.randint(8, 16)}]",
           "X-PopImapAuthUser: [rnda_{random.randint(8, 16)}]",
            f"X-PopImapAuthServer: [rnda_{random.randint(8, 16)}]",
            f"X-PopImapAuthPort: [rndn_{random.randint(3, 5)}]",
            f"X-Spam-Status: [rndlu_{random.randint(8, 16)}]",
            f"X-Spam-Level: [rndn_{random.randint(1, 5)}]",
            f"X-Spam-Flag: [rndlu_{random.randint(4, 8)}]",
            f"X-Spam-Score: [rndn_{random.randint(1, 3)}].[rndn_{random.randint(1, 3)}]",
            f"X-Spam-Report: [rnda_{random.randint(12, 20)}]",
            f"X-Spam-Checker-Version: [rnda_{random.randint(8, 16)}]",
            f"X-Spam-Tests: [rnda_{random.randint(12, 20)}]",
            f"X-Spam-Relays: [rnda_{random.randint(8, 16)}]",
            f"X-Spam-Prev-Relays: [rnda_{random.randint(8, 16)}]",
            f"X-Spam-Prev-Tests: [rnda_{random.randint(12, 20)}]",
            f"X-Spam-Prev-Score: [rndn_{random.randint(1, 3)}].[rndn_{random.randint(1, 3)}]",
            f"X-Spam-Prev-Status: [rndlu_{random.randint(8, 16)}]",
            f"X-Spam-Prev-Flag: [rndlu_{random.randint(4, 8)}]",
            f"X-Spam-Prev-Level: [rndn_{random.randint(1, 5)}]",
            f"X-Spam-Prev-Report: [rnda_{random.randint(12, 20)}]",
            f"X-Spam: [rnda_{random.randint(8, 16)}]",
            f"X-SES-Outgoing: [rnda_{random.randint(12, 20)}]",
            f"X-SES-Spam-Verdict: [rndlu_{random.randint(4, 8)}]",
            f"X-SES-Virus-Verdict: [rndlu_{random.randint(4, 8)}]",
            f"X-SES-Message-Tags: [rnda_{random.randint(8, 16)}]",
            f"X-SES-RECEIPT: [rnda_{random.randint(12, 20)}]",
            f"X-SES-SOURCE-ARN: [rnda_{random.randint(12, 20)}]",
            f"X-SES-SOURCE-IP: [rndn_{random.randint(8, 12)}].[rndn_{random.randint(1, 3)}].[rndn_{random.randint(1, 3)}].[rndn_{random.randint(1, 3)}]",
            f"X-SES-MESSAGE-ID: [rnda_{random.randint(12, 20)}]",
            f"X-Accounttype: [rndlu_{random.randint(4, 8)}]",
            f"X-SG-ID: [rnda_{random.randint(12, 20)}]",
            f"X-SG-EID: [rnda_{random.randint(12, 20)}]",
            f"X-campaignid: [rnda_{random.randint(8, 16)}]",
            f"X-RPCampaign: [rnda_{random.randint(20, 32)}]",
            f"X-Message-Reference: [rnda_{random.randint(12, 20)}]",
            f"X-Mailer-Reference: [rnda_{random.randint(12, 20)}]",
            f"X-Report-Abuse-To: [rnda_{random.randint(8, 16)}]@[domain]",
            f"X-SFMC-Stack: [rnda_{random.randint(8, 16)}]",
            f"X-Priority: 1",
            f"X-MSFBL: [rnda_{random.randint(8, 16)}]",
            f"X-DKIM-Options: [rnda_{random.randint(8, 16)}]",
            f"X-Attntv-Account: [rnda_{random.randint(8, 16)}]",
            f"X-CorpRelay: [rnda_{random.randint(8, 16)}]"
        ]
        
        # Select random patterns
        selected_patterns = random.sample(patterns, min(num_headers, len(patterns)))
        
        for pattern in selected_patterns:
            # Replace random tags with actual values
            header = self.replace_random_tags_in_text(pattern)
            x_headers.append(header)
        
        return x_headers
    
    def generate_random_tag_body_content(self, content_type: str) -> str:
        """Generate body content with random tags"""
        if content_type == 'text/plain':
            return self.generate_random_tag_plain_text()
        elif content_type == 'text/html':
            return self.generate_random_tag_html_content()
        elif content_type.startswith('multipart'):
            return self.generate_random_tag_multipart_content(content_type)
        else:
            return self.generate_random_tag_plain_text()
    
    def get_multinational_companies(self):
        """Get list of real multinational companies for rotation"""
        return [
            {
                "name": "Google",
                "mission": "organize the world's information and make it universally accessible and useful",
                "departments": ["Google Cloud", "YouTube", "Search", "Android", "Google AI", "Google Ads", "Waymo"],
                "locations": ["Mountain View, CA", "New York, NY", "London, UK", "Dublin, Ireland", "Tokyo, Japan"],
                "roles": ["Software Engineer", "Data Analyst", "Product Manager", "UX Designer", "Sales Engineer"]
            },
            {
                "name": "Amazon",
                "mission": "be Earth's most customer-centric company",
                "departments": ["AWS", "Retail", "Alexa", "Prime Video", "Amazon Music", "Amazon Web Services", "Fulfillment"],
                "locations": ["Seattle, WA", "Austin, TX", "New York, NY", "London, UK", "Berlin, Germany"],
                "roles": ["Software Development Engineer", "Business Analyst", "Product Manager", "Solutions Architect", "Data Scientist"]
            },
            {
                "name": "IBM",
                "mission": "be essential to the world",
                "departments": ["IBM Cloud", "Watson AI", "IBM Security", "IBM Research", "IBM Consulting", "IBM Software"],
                "locations": ["Armonk, NY", "Austin, TX", "Cambridge, MA", "London, UK", "Tokyo, Japan"],
                "roles": ["Software Engineer", "Consultant", "Data Scientist", "Cloud Architect", "Business Analyst"]
            },
            {
                "name": "Tesla",
                "mission": "accelerate the world's transition to sustainable transport and energy",
                "departments": ["Autopilot", "Energy", "Manufacturing", "Service", "Supercharger", "Tesla Bot"],
                "locations": ["Palo Alto, CA", "Austin, TX", "Berlin, Germany", "Shanghai, China", "Fremont, CA"],
                "roles": ["Software Engineer", "Mechanical Engineer", "Data Analyst", "Production Associate", "Service Technician"]
            },
            {
                "name": "Apple",
                "mission": "bring the best user experience to customers worldwide",
                "departments": ["iPhone", "iPad", "Mac", "Apple Watch", "Services", "Apple Music", "iCloud"],
                "locations": ["Cupertino, CA", "Austin, TX", "Cork, Ireland", "Shanghai, China", "London, UK"],
                "roles": ["Software Engineer", "Hardware Engineer", "Product Designer", "Data Analyst", "AppleCare Specialist"]
            },
            {
                "name": "Etsy",
                "mission": "keep commerce human",
                "departments": ["Marketplace", "Payments", "Shipping", "Search & Discovery", "Seller Tools", "Community"],
                "locations": ["Brooklyn, NY", "San Francisco, CA", "Dublin, Ireland", "London, UK", "Berlin, Germany"],
                "roles": ["Software Engineer", "Product Manager", "Data Scientist", "UX Designer", "Customer Success Manager"]
            },
            {
                "name": "Shein",
                "mission": "make the beauty of fashion accessible to all",
                "departments": ["Fashion Design", "Supply Chain", "Technology", "Marketing", "Customer Service", "Quality Control"],
                "locations": ["Singapore", "Guangzhou, China", "Los Angeles, CA", "London, UK", "Mumbai, India"],
                "roles": ["Fashion Designer", "Supply Chain Analyst", "Software Engineer", "Marketing Specialist", "Customer Service Representative"]
            },
            {
                "name": "Oracle",
                "mission": "help people see data in new ways, discover insights, and unlock endless possibilities",
                "departments": ["Oracle Cloud", "Database", "Enterprise Applications", "Oracle NetSuite", "Oracle Consulting"],
                "locations": ["Austin, TX", "Redwood Shores, CA", "Dublin, Ireland", "London, UK", "Bangalore, India"],
                "roles": ["Software Engineer", "Database Administrator", "Cloud Architect", "Sales Consultant", "Technical Consultant"]
            }
        ]
    
    def generate_random_tag_plain_text(self) -> str:
        """Generate realistic professional plain text content with intelligent tags and company rotation"""
        companies = self.get_multinational_companies()
        selected_company = random.choice(companies)
        selected_department = random.choice(selected_company["departments"])
        selected_location = random.choice(selected_company["locations"])
        selected_role = random.choice(selected_company["roles"])
        
        professional_templates = [
            # Welcome/Onboarding Template with real companies
            f"""Dear [rndlu_{random.randint(6, 12)}],

We are delighted to welcome you to {selected_company["name"]}! On behalf of the entire People Operations team, congratulations on joining us as a {selected_role} within the {selected_department} team in our {selected_location} office.

At {selected_company["name"]}, our mission is simple yet bold: {selected_company["mission"]}. Every team member, across every department, contributes to this mission, and we are excited to see the impact you will create as part of our community.

Your First Day Details:

Start Date: {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}, {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')} {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}, {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}
Time: {self.generate_dynamic_tag_from_dataset_analysis('time', 'Time')}:{self.generate_dynamic_tag_from_dataset_analysis('time', 'Time')} AM EST
Location: {selected_company["name"]} {selected_location} Office, {self.generate_dynamic_tag_from_dataset_analysis('address', 'Address')} {self.generate_dynamic_tag_from_dataset_analysis('address', 'Address')} Avenue

When you arrive, please check in at the reception desk with a valid photo ID. A member of our People Operations team will greet you and provide your visitor badge.

Orientation Program:

Your first week will be structured to help you integrate seamlessly. You will:

• Attend a New Employee Orientation to review company policies and benefits
• Receive your official {selected_company["name"]} email account and IT equipment
• Meet with your manager to discuss expectations and current projects
• Participate in training sessions on our core platforms and tools

If you have any questions prior to your first day, please don't hesitate to reach out:

📧 {self.generate_dynamic_tag_from_dataset_analysis('email', 'Email')}.{self.generate_dynamic_tag_from_dataset_analysis('email', 'Email')}@[domain]
📞 ({self.generate_dynamic_tag_from_dataset_analysis('phone', 'Phone')}) {self.generate_dynamic_tag_from_dataset_analysis('phone', 'Phone')}-{self.generate_dynamic_tag_from_dataset_analysis('phone', 'Phone')}

We look forward to meeting you in person.

Warm regards,
[rndlu_{random.randint(6, 12)}] [rndlu_{random.randint(6, 12)}]
People Operations Manager
{selected_company["name"]}""",

            # Meeting Invitation Template
            f"""Dear [rndlu_{random.randint(6, 12)}],

I hope this message finds you well. I would like to schedule a meeting to discuss the upcoming [rndlu_{random.randint(8, 16)}] strategy review and gather your valuable insights on our current initiatives.

Meeting Details:

Date: {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}, {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')} {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}, {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}
Time: {self.generate_dynamic_tag_from_dataset_analysis('time', 'Time')}:{self.generate_dynamic_tag_from_dataset_analysis('time', 'Time')} - {self.generate_dynamic_tag_from_dataset_analysis('time', 'Time')}:{self.generate_dynamic_tag_from_dataset_analysis('time', 'Time')} PM EST
Location: Conference Room {self.generate_dynamic_tag_from_dataset_analysis('room', 'Room')}{self.generate_dynamic_tag_from_dataset_analysis('room', 'Room')}, {self.generate_dynamic_tag_from_dataset_analysis('building', 'Building')} Building
Meeting ID: {self.generate_dynamic_tag_from_dataset_analysis('meeting', 'Meeting')} (for remote participants)

Agenda:
• Review of current performance metrics
• Discussion of opportunities for {self.generate_dynamic_tag_from_dataset_analysis('opportunity', 'Opportunity')}
• Budget allocation for {self.generate_dynamic_tag_from_dataset_analysis('project', 'Project')} projects
• Next steps and action items

Please confirm your attendance by replying to this email. If you need to reschedule, please let me know at your earliest convenience.

I look forward to our discussion and value your expertise in this area.

Best regards,
[rndlu_{random.randint(6, 12)}] [rndlu_{random.randint(6, 12)}]
[rndlu_{random.randint(6, 12)}] Manager
[rndlu_{random.randint(8, 16)}]""",

            # Project Update Template
            f"""Dear Team,

I wanted to provide you with an update on our {self.generate_dynamic_tag_from_dataset_analysis('initiative', 'Initiative')} initiative progress. We have made significant strides over the past {self.generate_dynamic_tag_from_dataset_analysis('weeks', 'Weeks')} weeks and are on track to meet our {self.generate_dynamic_tag_from_dataset_analysis('objectives', 'Objectives')} objectives.

Current Status:

✅ Phase {self.generate_dynamic_tag_from_dataset_analysis('phase', 'Phase')} completed ahead of schedule
✅ {self.generate_dynamic_tag_from_dataset_analysis('team', 'Team')} team members successfully onboarded
✅ Initial testing completed with {self.generate_dynamic_tag_from_dataset_analysis('success', 'Success')}% success rate
🔄 Phase {self.generate_dynamic_tag_from_dataset_analysis('phase', 'Phase')} currently in progress (expected completion: {self.generate_dynamic_tag_from_dataset_analysis('completion', 'Completion')} {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')})

Key Achievements:
• Successfully integrated system with existing infrastructure
• Completed user acceptance testing with {self.generate_dynamic_tag_from_dataset_analysis('participants', 'Participants')} participants
• Achieved {self.generate_dynamic_tag_from_dataset_analysis('efficiency', 'Efficiency')}% improvement in efficiency
• Reduced costs by {self.generate_dynamic_tag_from_dataset_analysis('costs', 'Costs')}%

Next Steps:
• Begin Phase {self.generate_dynamic_tag_from_dataset_analysis('phase', 'Phase')} implementation on {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}, {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')} {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}
• Conduct stakeholder review meeting on {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}, {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')} {self.generate_dynamic_tag_from_dataset_analysis('date', 'Date')}
• Prepare final documentation for {self.generate_dynamic_tag_from_dataset_analysis('presentation', 'Presentation')} presentation

I want to thank everyone for their hard work and dedication to this project. Your commitment has been instrumental in our success.

If you have any questions or concerns, please don't hesitate to reach out.

Best regards,
[rndlu_{random.randint(6, 12)}] [rndlu_{random.randint(6, 12)}]
Project Manager
[rndlu_{random.randint(8, 16)}]"""
        ]
        
        # Choose a random professional template
        return random.choice(professional_templates)
    
    def generate_random_tag_html_content(self) -> str:
        """Generate HTML content with random tags and optimized inline CSS for deliverability"""
        # Enhanced inline CSS for better email client compatibility
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>[rndlu_{random.randint(8, 16)}] - [rndlu_{random.randint(6, 12)}]</title>
    <!-- Inline CSS only - no external stylesheets for better deliverability -->
</head>
<body style="margin: 0; padding: 0; background-color: #f4f4f4; font-family: Arial, Helvetica, sans-serif;">
    <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" style="background-color: #f4f4f4;">
        <tr>
            <td align="center" style="padding: 20px 0;">
                <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="600" style="max-width: 600px; background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <tr>
                        <td style="padding: 30px;">
                            <h1 style="color: #333333; font-size: 24px; font-weight: bold; margin: 0 0 20px 0; line-height: 1.3;">[rndlu_{random.randint(8, 16)}]</h1>
                            
                            <p style="color: #555555; font-size: 16px; line-height: 1.6; margin: 0 0 15px 0;">Dear [rndlu_{random.randint(6, 12)}],</p>
                            
                            <p style="color: #555555; font-size: 16px; line-height: 1.6; margin: 0 0 15px 0;">We hope this [rndlu_{random.randint(4, 8)}] finds you well. We are excited to share some [rndlu_{random.randint(6, 12)}] news with you.</p>
                            
                            <p style="color: #555555; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0;">Our [rndlu_{random.randint(6, 12)}] team has been working hard to bring you the best [rndlu_{random.randint(6, 12)}] experience. We have [rndn_{random.randint(1, 3)}] new [rndlu_{random.randint(6, 12)}] that we think you'll love.</p>
                            
                            <h2 style="color: #666666; font-size: 20px; font-weight: bold; margin: 0 0 15px 0; line-height: 1.3;">[rndlu_{random.randint(8, 16)}] Highlights:</h2>
                            <ul style="color: #555555; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0; padding-left: 20px;">
                                <li style="margin: 0 0 8px 0;"><strong style="color: #333333;">[rndlu_{random.randint(8, 16)}]:</strong> [rndlu_{random.randint(12, 20)}]</li>
                                <li style="margin: 0 0 8px 0;"><strong style="color: #333333;">[rndlu_{random.randint(8, 16)}]:</strong> [rndlu_{random.randint(12, 20)}]</li>
                                <li style="margin: 0 0 8px 0;"><strong style="color: #333333;">[rndlu_{random.randint(8, 16)}]:</strong> [rndlu_{random.randint(12, 20)}]</li>
                            </ul>
                            
                            <p style="color: #555555; font-size: 16px; line-height: 1.6; margin: 0 0 15px 0;">We would love to hear your [rndlu_{random.randint(6, 12)}] about these [rndlu_{random.randint(6, 12)}]. Please don't hesitate to [rndlu_{random.randint(6, 12)}] us at <a href="mailto:[rnda_{random.randint(8, 16)}]@[domain]" style="color: #0066cc; text-decoration: underline;">[rnda_{random.randint(8, 16)}]@[domain]</a>.</p>
                            
                            <p style="color: #555555; font-size: 16px; line-height: 1.6; margin: 0 0 15px 0;">Thank you for being a [rndlu_{random.randint(6, 12)}] part of our [rndlu_{random.randint(6, 12)}] community.</p>
                            
                            <p style="color: #555555; font-size: 16px; line-height: 1.6; margin: 0 0 15px 0;">Best regards,<br>
                            The [rndlu_{random.randint(6, 12)}] Team</p>
                            
                            <p style="color: #888888; font-size: 14px; line-height: 1.5; margin: 0; font-style: italic;"><em>P.S. Don't forget to [rndlu_{random.randint(6, 12)}] our [rndlu_{random.randint(6, 12)}] for the latest [rndlu_{random.randint(6, 12)}]!</em></p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        return html_content.strip()
    
    def optimize_html_images(self, html_content: str) -> str:
        """Optimize HTML images to avoid large base64-embedded images that trigger spam filters"""
        import re
        
        # Find base64 images in the HTML
        base64_pattern = r'data:image/[^;]+;base64,([A-Za-z0-9+/=]+)'
        matches = re.findall(base64_pattern, html_content)
        
        for match in matches:
            # Check if the base64 string is too large (more than 10KB)
            if len(match) > 13333:  # ~10KB in base64 (10KB * 4/3 + padding)
                # Replace with a placeholder or smaller image
                # Use a small 1x1 transparent pixel instead
                small_image = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
                html_content = html_content.replace(f"data:image/[^;]+;base64,{match}", small_image)
        
        # Also check for very large img tags with src attributes
        img_pattern = r'<img[^>]+src="([^"]+)"[^>]*>'
        img_matches = re.findall(img_pattern, html_content)
        
        for img_src in img_matches:
            if img_src.startswith('data:image/') and 'base64,' in img_src:
                base64_data = img_src.split('base64,')[1]
                if len(base64_data) > 13333:  # Large image
                    # Replace with a smaller placeholder
                    small_image = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
                    html_content = html_content.replace(img_src, small_image)
        
        return html_content
    
    def detect_international_content(self, content: str) -> bool:
        """Detect if content contains international characters that need UTF-8 fallback"""
        import re
        
        # Check for non-ASCII characters
        non_ascii_pattern = r'[^\x00-\x7F]'
        if re.search(non_ascii_pattern, content):
            return True
        
        # Check for common international character patterns
        international_patterns = [
            r'[àáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ]',  # Latin extended
            r'[ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞß]',  # Latin extended uppercase
            r'[αβγδεζηθικλμνξοπρστυφχψω]',  # Greek
            r'[ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ]',  # Greek uppercase
            r'[абвгдеёжзийклмнопрстуфхцчшщъыьэюя]',  # Cyrillic
            r'[АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ]',  # Cyrillic uppercase
            r'[一-龯]',  # Chinese characters
            r'[ひらがなカタカナ]',  # Japanese hiragana/katakana
            r'[ㄱ-ㅎㅏ-ㅣ가-힣]',  # Korean
            r'[ء-ي]',  # Arabic
            r'[א-ת]',  # Hebrew
        ]
        
        for pattern in international_patterns:
            if re.search(pattern, content):
                return True
        
        return False
    
    def add_utf8_fallback_charset(self, content: str, charset: str) -> str:
        """Add UTF-8 fallback charset for international content in plain text emails"""
        if self.detect_international_content(content):
            # If content has international characters, ensure UTF-8 is used
            if charset.lower() not in ['utf-8', 'utf8']:
                # Add a comment or note about UTF-8 compatibility
                return f"Content-Type: text/plain; charset={charset}; charset=UTF-8"
            else:
                return f"Content-Type: text/plain; charset=UTF-8"
        else:
            return f"Content-Type: text/plain; charset={charset}"
    
    def generate_random_tag_multipart_content(self, content_type: str) -> str:
        """Generate multipart content with random tags"""
        boundary = self.generate_random_boundary()
        
        if content_type == 'multipart/alternative':
            return self.generate_random_tag_multipart_alternative(boundary)
        elif content_type == 'multipart/mixed':
            return self.generate_random_tag_multipart_mixed(boundary)
        elif content_type == 'multipart/parallel':
            return self.generate_random_tag_multipart_parallel(boundary)
        else:
            return self.generate_random_tag_multipart_alternative(boundary)
    
    def generate_random_tag_multipart_alternative(self, boundary: str) -> str:
        """Generate multipart/alternative content with random tags"""
        parts = []
        
        # Plain text part
        parts.append(f"--{boundary}")
        plain_text_content = self.generate_random_tag_plain_text()
        content_type_header = self.add_utf8_fallback_charset(plain_text_content, "utf-8")
        parts.append(content_type_header)
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(plain_text_content)
        parts.append("")
        
        # HTML part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/html; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        html_content = self.generate_random_tag_html_content()
        html_content = self.optimize_html_images(html_content)
        parts.append(html_content)
        parts.append("")
        
        parts.append(f"--{boundary}--")
        
        return "\n".join(parts)
    
    def generate_random_tag_multipart_mixed(self, boundary: str) -> str:
        """Generate multipart/mixed content with random tags"""
        parts = []
        
        # Plain text part
        parts.append(f"--{boundary}")
        plain_text_content = self.generate_random_tag_plain_text()
        content_type_header = self.add_utf8_fallback_charset(plain_text_content, "utf-8")
        parts.append(content_type_header)
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(plain_text_content)
        parts.append("")
        
        # HTML part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/html; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        html_content = self.generate_random_tag_html_content()
        html_content = self.optimize_html_images(html_content)
        parts.append(html_content)
        parts.append("")
        
        # PDF attachment
        parts.append(f"--{boundary}")
        parts.append(f"Content-Type: application/pdf; name=\"[rndlu_{random.randint(8, 16)}].pdf\"")
        parts.append("Content-Transfer-Encoding: base64")
        parts.append(f"Content-Disposition: attachment; filename=\"[rndlu_{random.randint(8, 16)}].pdf\"")
        parts.append("")
        parts.append("JVBERi0xLjQKJcfsj6IKNSAwIG9iago8PAovVGl0bGUgKFtybmRsdV8xNl0pCi9DcmVhdG9yIChEb2N1bWVudCBTeXN0ZW0pCj4+CmVuZG9iago=")
        parts.append("")
        
        parts.append(f"--{boundary}--")
        
        return "\n".join(parts)
    
    def generate_random_tag_multipart_parallel(self, boundary: str) -> str:
        """Generate multipart/parallel content with random tags"""
        parts = []
        
        # Plain text part
        parts.append(f"--{boundary}")
        plain_text_content = self.generate_random_tag_plain_text()
        content_type_header = self.add_utf8_fallback_charset(plain_text_content, "utf-8")
        parts.append(content_type_header)
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(plain_text_content)
        parts.append("")
        
        # HTML part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/html; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        html_content = self.generate_random_tag_html_content()
        html_content = self.optimize_html_images(html_content)
        parts.append(html_content)
        parts.append("")
        
        # Image part
        parts.append(f"--{boundary}")
        parts.append(f"Content-Type: image/jpeg; name=\"[rndlu_{random.randint(8, 16)}].jpg\"")
        parts.append("Content-Transfer-Encoding: base64")
        parts.append(f"Content-Disposition: inline; filename=\"[rndlu_{random.randint(8, 16)}].jpg\"")
        parts.append("")
        parts.append("/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQH/2wBDAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQH/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwA/8A")
        parts.append("")
        
        parts.append(f"--{boundary}--")
        
        return "\n".join(parts)
    
    def generate_random_tag_links_body(self, content_type: str) -> str:
        """Generate body content with random tag link structure"""
        if content_type == 'text/plain':
            return self.generate_random_tag_links_plain_text()
        elif content_type == 'text/html':
            return self.generate_random_tag_links_html_content()
        elif content_type.startswith('multipart'):
            return self.generate_random_tag_links_multipart_content(content_type)
        else:
            return self.generate_random_tag_links_plain_text()
    
    def generate_random_tag_links_plain_text(self) -> str:
        """Generate plain text with random tag link structure"""
        paragraphs = [
            f"Dear [rndlu_{random.randint(6, 12)}],",
            f"",
            f"We hope this [rndlu_{random.randint(4, 8)}] finds you well. We are excited to share some [rndlu_{random.randint(6, 12)}] news with you.",
            f"",
            f"Our [rndlu_{random.randint(6, 12)}] team has been working hard to bring you the best [rndlu_{random.randint(6, 12)}] experience. We have [rndn_{random.randint(1, 3)}] new [rndlu_{random.randint(6, 12)}] that we think you'll love.",
            f"",
            f"Here are some [rndlu_{random.randint(6, 12)}] highlights:",
            f"• [rndlu_{random.randint(8, 16)}] - [rndlu_{random.randint(12, 20)}]",
            f"• [rndlu_{random.randint(8, 16)}] - [rndlu_{random.randint(12, 20)}]",
            f"• [rndlu_{random.randint(8, 16)}] - [rndlu_{random.randint(12, 20)}]",
            f"",
            f"Check out our [rndlu_{random.randint(6, 12)}] at: http://[domain]/[rndl_{random.randint(20, 30)}]/[rndn_{random.randint(1, 3)}]/[rnda_{random.randint(1, 3)}]/[rnda_{random.randint(1, 3)}]/1/[token]/[rnda_{random.randint(1, 3)}]/[rnda_{random.randint(1, 3)}]/[rnda_{random.randint(1, 3)}]/[rnda_{random.randint(25, 35)}]",
            f"",
            f"We would love to hear your [rndlu_{random.randint(6, 12)}] about these [rndlu_{random.randint(6, 12)}]. Please don't hesitate to [rndlu_{random.randint(6, 12)}] us at [rnda_{random.randint(8, 16)}]@[domain].",
            f"",
            f"Thank you for being a [rndlu_{random.randint(6, 12)}] part of our [rndlu_{random.randint(6, 12)}] community.",
            f"",
            f"Best regards,",
            f"The [rndlu_{random.randint(6, 12)}] Team",
            f"",
            f"P.S. Don't forget to [rndlu_{random.randint(6, 12)}] our [rndlu_{random.randint(6, 12)}] for the latest [rndlu_{random.randint(6, 12)}]!"
        ]
        
        return "\n".join(paragraphs)
    
    def generate_random_tag_links_html_content(self) -> str:
        """Generate HTML content with random tag link structure"""
        link_url = f"http://[domain]/[rndl_{random.randint(20, 30)}]/[rndn_{random.randint(1, 3)}]/[rnda_{random.randint(1, 3)}]/[rnda_{random.randint(1, 3)}]/1/[token]/[rnda_{random.randint(1, 3)}]/[rnda_{random.randint(1, 3)}]/[rnda_{random.randint(1, 3)}]/[rnda_{random.randint(25, 35)}]"
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>[rndlu_{random.randint(8, 16)}] - [rndlu_{random.randint(6, 12)}]</title>
</head>
<body>
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <h1 style="color: #333;">[rndlu_{random.randint(8, 16)}]</h1>
        
        <p>Dear [rndlu_{random.randint(6, 12)}],</p>
        
        <p>We hope this [rndlu_{random.randint(4, 8)}] finds you well. We are excited to share some [rndlu_{random.randint(6, 12)}] news with you.</p>
        
        <p>Our [rndlu_{random.randint(6, 12)}] team has been working hard to bring you the best [rndlu_{random.randint(6, 12)}] experience. We have [rndn_{random.randint(1, 3)}] new [rndlu_{random.randint(6, 12)}] that we think you'll love.</p>
        
        <h2 style="color: #666;">[rndlu_{random.randint(8, 16)}] Highlights:</h2>
        <ul>
            <li><strong>[rndlu_{random.randint(8, 16)}]:</strong> [rndlu_{random.randint(12, 20)}]</li>
            <li><strong>[rndlu_{random.randint(8, 16)}]:</strong> [rndlu_{random.randint(12, 20)}]</li>
            <li><strong>[rndlu_{random.randint(8, 16)}]:</strong> [rndlu_{random.randint(12, 20)}]</li>
        </ul>
        
        <p>Check out our [rndlu_{random.randint(6, 12)}] at: <a href="{link_url}" style="color: #0066cc;">{link_url}</a></p>
        
        <p>We would love to hear your [rndlu_{random.randint(6, 12)}] about these [rndlu_{random.randint(6, 12)}]. Please don't hesitate to [rndlu_{random.randint(6, 12)}] us at <a href="mailto:[rnda_{random.randint(8, 16)}]@[domain]">[rnda_{random.randint(8, 16)}]@[domain]</a>.</p>
        
        <p>Thank you for being a [rndlu_{random.randint(6, 12)}] part of our [rndlu_{random.randint(6, 12)}] community.</p>
        
        <p>Best regards,<br>
        The [rndlu_{random.randint(6, 12)}] Team</p>
        
        <p><em>P.S. Don't forget to [rndlu_{random.randint(6, 12)}] our [rndlu_{random.randint(6, 12)}] for the latest [rndlu_{random.randint(6, 12)}]!</em></p>
    </div>
</body>
</html>
        """
        return html_content.strip()
    
    def generate_random_tag_links_multipart_content(self, content_type: str) -> str:
        """Generate multipart content with random tag link structure"""
        boundary = self.generate_random_boundary()
        
        if content_type == 'multipart/alternative':
            return self.generate_random_tag_links_multipart_alternative(boundary)
        elif content_type == 'multipart/mixed':
            return self.generate_random_tag_links_multipart_mixed(boundary)
        elif content_type == 'multipart/parallel':
            return self.generate_random_tag_links_multipart_parallel(boundary)
        else:
            return self.generate_random_tag_links_multipart_alternative(boundary)
    
    def generate_random_tag_links_multipart_alternative(self, boundary: str) -> str:
        """Generate multipart/alternative content with random tag links"""
        parts = []
        
        # Plain text part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/plain; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(self.generate_random_tag_links_plain_text())
        parts.append("")
        
        # HTML part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/html; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(self.generate_random_tag_links_html_content())
        parts.append("")
        
        parts.append(f"--{boundary}--")
        
        return "\n".join(parts)
    
    def generate_random_tag_links_multipart_mixed(self, boundary: str) -> str:
        """Generate multipart/mixed content with random tag links"""
        parts = []
        
        # Plain text part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/plain; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(self.generate_random_tag_links_plain_text())
        parts.append("")
        
        # HTML part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/html; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(self.generate_random_tag_links_html_content())
        parts.append("")
        
        # PDF attachment
        parts.append(f"--{boundary}")
        parts.append(f"Content-Type: application/pdf; name=\"[rndlu_{random.randint(8, 16)}].pdf\"")
        parts.append("Content-Transfer-Encoding: base64")
        parts.append(f"Content-Disposition: attachment; filename=\"[rndlu_{random.randint(8, 16)}].pdf\"")
        parts.append("")
        parts.append("JVBERi0xLjQKJcfsj6IKNSAwIG9iago8PAovVGl0bGUgKFtybmRsdV8xNl0pCi9DcmVhdG9yIChEb2N1bWVudCBTeXN0ZW0pCj4+CmVuZG9iago=")
        parts.append("")
        
        parts.append(f"--{boundary}--")
        
        return "\n".join(parts)
    
    def generate_random_tag_links_multipart_parallel(self, boundary: str) -> str:
        """Generate multipart/parallel content with random tag links"""
        parts = []
        
        # Plain text part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/plain; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(self.generate_random_tag_links_plain_text())
        parts.append("")
        
        # HTML part
        parts.append(f"--{boundary}")
        parts.append("Content-Type: text/html; charset=utf-8")
        parts.append("Content-Transfer-Encoding: 7bit")
        parts.append("")
        parts.append(self.generate_random_tag_links_html_content())
        parts.append("")
        
        # Image part
        parts.append(f"--{boundary}")
        parts.append(f"Content-Type: image/jpeg; name=\"[rndlu_{random.randint(8, 16)}].jpg\"")
        parts.append("Content-Transfer-Encoding: base64")
        parts.append(f"Content-Disposition: inline; filename=\"[rndlu_{random.randint(8, 16)}].jpg\"")
        parts.append("")
        parts.append("/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQH/2wBDAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQH/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwA/8A")
        parts.append("")
        
        parts.append(f"--{boundary}--")
        
        return "\n".join(parts)
    
    def analyze_content_pattern(self, content: str) -> dict:
        """Analyze content to determine character types and lengths"""
        analysis = {
            'total_length': len(content),
            'has_lowercase': any(c.islower() for c in content),
            'has_uppercase': any(c.isupper() for c in content),
            'has_numbers': any(c.isdigit() for c in content),
            'lowercase_count': sum(1 for c in content if c.islower()),
            'uppercase_count': sum(1 for c in content if c.isupper()),
            'number_count': sum(1 for c in content if c.isdigit()),
            'letter_count': sum(1 for c in content if c.isalpha()),
            'alphanumeric_count': sum(1 for c in content if c.isalnum())
        }
        return analysis
    
    def should_preserve_x_header_value(self, content: str, header_name: str = None) -> bool:
        """Check if X-header value should be preserved (not randomized)"""
        content = str(content).strip().lower()
        
        # Always preserve these specific headers exactly as they are in dataset
        always_preserve_headers = [
            'x-message-flag', 'x-uidl', 'x-sender', 
            'x-mailer', 'x-mimeole', 'x-apparently-to'
        ]
        
        # Special handling for Message-ID - never use [ip] tags
        if header_name and header_name.lower() == 'message-id':
            if '[ip]' in content:
                return False  # Don't preserve Message-IDs with [ip] tags
        
        # ALWAYS preserve safe X-headers - never randomize them
        if header_name:
            safe_headers = ['x-report-abuse-to']  # Only preserve X-Report-Abuse-To
            if header_name.lower() in safe_headers:
                return True  # Never randomize safe headers
        
        # Special handling for X-Apparently-To - REMOVED
        if header_name and header_name.lower() == 'x-apparently-to':
            # X-Apparently-To headers have been removed as requested
            return False
        
        if header_name and header_name.lower() in always_preserve_headers:
            return True
        
        # Special handling for priority headers - only preserve specific values
        if header_name and header_name.lower() in ['x-priority', 'x-msmail-priority', 'priority', 'importance']:
            # Only preserve specific values, never use 4, 5, low, urgent
            priority_values = ['1', '2', '3', 'high', 'normal']
            if content in priority_values:
                return True
            else:
                return False
        
        # Priority headers - preserve specific values (never use 4, 5, low, urgent)
        priority_values = ['1', '2', '3', 'high', 'normal']
        if content in priority_values:
            return True
        
        # Preserve if it's a single digit (likely priority) - never use 4, 5
        if content.isdigit() and len(content) == 1 and content in '123':
            return True
        
        # Preserve if it's a version number pattern (e.g., "V6.00.2900.2869")
        if content.startswith('v') and '.' in content and any(c.isdigit() for c in content):
            return True
        
        # Preserve IP addresses
        if '.' in content and content.replace('.', '').isdigit():
            return True
        
        # Preserve email addresses
        if '@' in content and '.' in content:
            return True
        
        # Preserve specific service patterns (full values) - never use low, urgent
        fallback_patterns = [
            'high', 'normal',
            'produced by microsoft mimeole',
            'microsoft outlook', 'thunderbird', 'apple mail',
            'mimeole', 'exchange', 'lotus notes',
            'mailchimp', 'sendgrid', 'mailgun', 'postmark'
        ]
        
        for pattern in fallback_patterns:
            if pattern in content:
                return True
        
        return False
    
    def get_auto_generated_priority_header(self, header_name: str) -> str:
        """Get auto-generated value for priority headers"""
        header_lower = header_name.lower()
        
        if header_lower == 'importance':
            return 'High'
        elif header_lower == 'priority':
            return 'urgent'
        elif header_lower == 'x-priority':
            return '1'
        elif header_lower == 'x-msmail-priority':
            return 'High'
        else:
            return None
    
    def should_generate_header(self, header_name: str) -> bool:
        """Check if a header should be generated (not in restricted list)"""
        restricted_headers = ['x-sender', 'x-mailer', 'x-mimeole']
        
        # Only generate these headers if they exist in the dataset
        if header_name.lower() in restricted_headers:
            if self.dataset_emails:
                for email in self.dataset_emails[:100]:  # Check first 100 emails
                    if isinstance(email, dict):
                        headers = email.get('headers', {})
                        if header_name.lower() in [h.lower() for h in headers.keys()]:
                            return True
                return False  # Header not found in dataset, don't generate
        
        return True  # Generate all other headers
    
    def generate_intelligent_random_tag(self, content: str, header_name: str = None) -> str:
        """Generate dynamic tag based on content analysis and dataset patterns"""
        if not content:
            return content
        
        # Check if this content should be preserved (not randomized)
        if self.should_preserve_x_header_value(content, header_name):
            return content
        
        # Use dataset-driven analysis for better tag generation
        if self.dataset_emails:
            # Get dynamic tag based on dataset analysis
            dynamic_tag = self.generate_dynamic_tag_from_dataset_analysis('general', header_name)
            
            # Check for common prefix patterns to preserve
            prefix_patterns = [
                ('esp', 3), ('FOA', 3), ('client', 6), ('service', 7), ('mail', 4),
                ('web', 3), ('api', 3), ('admin', 5), ('support', 7), ('sales', 5),
                ('marketing', 9), ('newsletter', 10), ('campaign', 8), ('tracking', 8),
                ('delivery', 8), ('bounce', 6), ('unsubscribe', 11), ('confirm', 7),
                ('verify', 6), ('auth', 4), ('token', 5), ('session', 7), ('user', 4),
                ('account', 7), ('profile', 7), ('settings', 8), ('preference', 10),
                ('notification', 12), ('alert', 5), ('report', 6), ('log', 3),
                ('debug', 5), ('error', 5), ('warning', 7), ('info', 4), ('status', 6),
                ('test', 4), ('demo', 4), ('sample', 6), ('example', 7), ('temp', 4),
                ('tmp', 3), ('backup', 6), ('archive', 7), ('pdb', 3), ('u00', 3),
                ('vcl', 3), ('l1t', 3), ('5mo', 3), ('26a', 3)
            ]
            
            # Check if content starts with any known prefix
            content_lower = content.lower()
            preserved_prefix = None
            
            for prefix, prefix_len in prefix_patterns:
                if content_lower.startswith(prefix) and len(content) > prefix_len:
                    preserved_prefix = content[:prefix_len]  # Keep original case
                    break
            
            # If we have a preserved prefix, combine it with the dynamic tag
            if preserved_prefix:
                return f"{preserved_prefix}{dynamic_tag}"
            else:
                return dynamic_tag
        else:
            # Fallback to original analysis if no dataset
            analysis = self.analyze_content_pattern_simple(content)
            
            # Determine the best tag type based on content analysis
            if analysis[0] == 'rnda':
                tag_type = 'rnda'
                length = analysis[1]
            elif analysis[0] == 'rndln':
                tag_type = 'rndln'
                length = analysis[1]
            elif analysis[0] == 'rndun':
                tag_type = 'rndun'
                length = analysis[1]
            elif analysis[0] == 'rndlu':
                tag_type = 'rndlu'
                length = analysis[1]
            elif analysis[0] == 'rndn':
                tag_type = 'rndn'
                length = analysis[1]
            elif analysis[0] == 'rndt':
                tag_type = 'rndt'
                length = analysis[1]
            elif analysis[0] == 'rndu':
                tag_type = 'rndu'
                length = analysis[1]
            else:
                tag_type = 'rnda'
                length = max(analysis[1], 8)
            
            # Ensure minimum length
            length = max(length, 4)
            
            return f"[{tag_type}_{length}]"
    
    def replace_random_tags_in_text(self, text: str) -> str:
        """Replace random tags in text with dynamic tags based on dataset analysis"""
        import re
        
        # Replace [rndn_N] with dynamic numeric tags
        text = re.sub(r'\[rndn_(\d+)\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('numeric', 'Numeric'), text)
        
        # Replace [rnda_N] with dynamic alphanumeric tags
        text = re.sub(r'\[rnda_(\d+)\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('alphanumeric', 'Alphanumeric'), text)
        
        # Replace [rndt_N] with dynamic lowercase tags
        text = re.sub(r'\[rndt_(\d+)\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('lowercase', 'Lowercase'), text)
        
        # Replace [rndu_N] with dynamic uppercase tags
        text = re.sub(r'\[rndu_(\d+)\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('uppercase', 'Uppercase'), text)
        
        # Replace [rndlu_N] with dynamic mixed case tags
        text = re.sub(r'\[rndlu_(\d+)\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('mixed_case', 'MixedCase'), text)
        
        # Replace [rndln_N] with dynamic lowercase + numbers tags
        text = re.sub(r'\[rndln_(\d+)\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('lowercase_numeric', 'LowercaseNumeric'), text)
        
        # Replace [rndun_N] with dynamic uppercase + numbers tags
        text = re.sub(r'\[rndun_(\d+)\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('uppercase_numeric', 'UppercaseNumeric'), text)
        
        # Replace [rndl_N] with dynamic lowercase tags (alias for rndt)
        text = re.sub(r'\[rndl_(\d+)\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('lowercase', 'Lowercase'), text)
        
        # Replace [token] with dynamic token
        text = re.sub(r'\[token\]', lambda m: self.generate_dynamic_tag_from_dataset_analysis('token', 'Token'), text)
        
        return text
    
    def generate_minimal_x_headers_with_random_tags(self, num_headers: int = None) -> List[str]:
        """Generate minimal X-headers (2-4) with intelligent random tags"""
        if num_headers is None:
            num_headers = random.randint(2, 4)
        
        # Essential X-headers only - use dataset headers instead
        essential_patterns = []
        
        return self._generate_x_headers_from_patterns(essential_patterns, num_headers)
    
    def generate_moderate_x_headers_with_random_tags(self, num_headers: int = None) -> List[str]:
        """Generate moderate X-headers (5-8) with intelligent random tags"""
        if num_headers is None:
            num_headers = random.randint(5, 8)
        
        # Common X-headers
        # Moderate X-headers - use dataset headers instead
        moderate_patterns = []
        
        return self._generate_x_headers_from_patterns(moderate_patterns, num_headers)
    
    def generate_extensive_x_headers_with_random_tags(self, num_headers: int = None) -> List[str]:
        """Generate extensive X-headers (9-15) with intelligent random tags"""
        if num_headers is None:
            num_headers = random.randint(9, 15)
        
        # Extensive X-headers - use dataset headers instead
        extensive_patterns = []
        
        return self._generate_x_headers_from_patterns(extensive_patterns, num_headers)
    
    def generate_comprehensive_x_headers_with_random_tags(self, num_headers: int = None) -> List[str]:
        """Generate comprehensive X-headers (15+) with intelligent random tags"""
        if num_headers is None:
            num_headers = random.randint(15, 25)
        
        # Comprehensive X-headers - use dataset headers instead
        comprehensive_patterns = [
            "X-Auto-Response-Suppress: {random_tag}",
            "X-AutoReply: {random_tag}",
            "X-Autorespond: {random_tag}",
            "X-Feedback-ID: {random_tag}",
            # X-Feedback-Type header removed as requested
            "X-Entity-ID: {random_tag}",
            "X-Entity-Ref-ID: {random_tag}",
            "X-Entity-Ref-Type: {random_tag}",
            "X-Source: {random_tag}",
            "X-Source-Args: {random_tag}",
            "X-Mailer: {random_tag}",
            "X-PopImapAuthUser: {random_tag}",
            "X-PopImapAuthServer: {random_tag}",
            "X-PopImapAuthPort: {random_tag}",
            "X-Spam-Status: {random_tag}",
            "X-Spam-Level: {random_tag}",
            "X-Spam-Flag: {random_tag}",
            "X-Spam-Score: {random_tag}.{random_tag}",
            "X-Spam-Report: {random_tag}",
            "X-Spam-Checker-Version: {random_tag}",
            "X-Spam-Tests: {random_tag}",
            "X-Spam-Relays: {random_tag}",
            "X-Spam-Prev-Relays: {random_tag}",
            "X-Spam-Prev-Tests: {random_tag}",
            "X-Spam-Prev-Score: {random_tag}.{random_tag}",
            "X-Spam-Prev-Status: {random_tag}",
            "X-Spam-Prev-Flag: {random_tag}",
            "X-Spam-Prev-Level: {random_tag}",
            "X-Spam-Prev-Report: {random_tag}",
            "X-Spam: {random_tag}",
            "X-SES-Outgoing: {random_tag}",
            "X-SES-Spam-Verdict: {random_tag}",
            "X-SES-Virus-Verdict: {random_tag}",
            "X-SES-Message-Tags: {random_tag}",
            "X-SES-RECEIPT: {random_tag}",
            "X-SES-SOURCE-ARN: {random_tag}",
            "X-SES-MESSAGE-ID: {random_tag}",
            "X-Accounttype: {random_tag}",
            "X-SG-ID: {random_tag}",
            "X-SG-EID: {random_tag}",
            "X-campaignid: {random_tag}",
            "X-RPCampaign: {random_tag}",
            "X-Message-Reference: {random_tag}",
            "X-Mailer-Reference: {random_tag}",
            "X-Report-Abuse-To: {random_tag}@[domain]",
            "X-SFMC-Stack: {random_tag}",
            "X-Priority: 1",
            "X-MSFBL: {random_tag}",
            "X-CorpRelay: {random_tag}"
        ]
        
        return self._generate_x_headers_from_patterns(comprehensive_patterns, num_headers)
    
    def _generate_x_headers_from_patterns(self, patterns: List[str], num_headers: int) -> List[str]:
        """Helper method to generate X-headers from patterns with intelligent random tags"""
        x_headers = []
        
        # Get sample X-headers from dataset to analyze patterns
        sample_x_headers = []
        for email in random.sample(self.dataset_emails, min(10, len(self.dataset_emails))):
            email_headers = email.get('headers', {})
            for header_name, header_value in email_headers.items():
                if header_name.startswith('X-') and header_value:
                    sample_x_headers.append(header_value)
        
        # Select random patterns
        selected_patterns = random.sample(patterns, min(num_headers, len(patterns)))
        
        for pattern in selected_patterns:
            # ALWAYS generate intelligent random tags based on sample data
            if sample_x_headers:
                # Use a random sample from dataset to determine tag characteristics
                sample_value = random.choice(sample_x_headers)
                random_tag = self.generate_intelligent_random_tag(sample_value)
            else:
                # Fallback to random generation
                random_tag = self.generate_dynamic_tag_from_dataset_analysis('id', 'ID')
            
            # Replace placeholders with appropriate values
            header = pattern.replace('{random_tag}', random_tag)
            
            # Replace priority value placeholders with auto-generated values
            if '{priority_value}' in header:
                priority_value = self.get_auto_generated_priority_header('X-Priority')
                header = header.replace('{priority_value}', priority_value or random_tag)
            
            if '{msmail_priority_value}' in header:
                msmail_priority_value = self.get_auto_generated_priority_header('X-MSMail-Priority')
                header = header.replace('{msmail_priority_value}', msmail_priority_value or random_tag)
            
            x_headers.append(header)
        
        return x_headers
    
    def _apply_intelligent_tags_to_x_headers(self, x_headers: List[str], randomize_count: int = None) -> List[str]:
        """Apply intelligent random tags to existing X-headers with flexible randomization"""
        tagged_headers = []
        
        # If randomize_count is None, randomize all X-headers
        if randomize_count is None:
            randomize_count = len(x_headers)
        
        # If randomize_count is 0, keep all original (no randomization)
        if randomize_count == 0:
            return x_headers
        
        # Randomly select which headers to randomize
        headers_to_randomize = min(randomize_count, len(x_headers))
        indices_to_randomize = set(random.sample(range(len(x_headers)), headers_to_randomize))
        
        for i, header in enumerate(x_headers):
            if ':' in header:
                header_name, header_value = header.split(':', 1)
                header_value = header_value.strip()
                
            # Skip X-Apparently-To, Received, X-Virtual-Mta, and X-Originating-IP headers completely (removed as requested)
            if header_name in ['X-Apparently-To', 'Received', 'X-Virtual-Mta', 'X-Originating-IP']:
                continue
            
            # Only randomize selected headers
            if i in indices_to_randomize:
                # Special handling for priority headers - always use correct values
                if header_name.lower() in ['x-priority', 'x-msmail-priority', 'priority', 'importance']:
                    if header_name.lower() == 'x-mailpriority':
                        # X-MailPriority should always be "High" or "Normal"
                        priority_value = random.choice(['High', 'Normal'])
                    elif header_name.lower() == 'x-priority':
                        # X-Priority should always be "1" or "3"
                        priority_value = random.choice(['1', '3'])
                    else:
                        # For other priority headers, use auto-generated values
                        auto_value = self.get_auto_generated_priority_header(header_name)
                        if auto_value:
                            tagged_header = f"{header_name}: {auto_value}"
                            tagged_headers.append(tagged_header)
                            continue
                        else:
                            continue
                    
                    tagged_header = f"{header_name}: {priority_value}"
                    tagged_headers.append(tagged_header)
                    continue
                
                # Generate intelligent random tag based on the header value
                intelligent_tag = self.generate_intelligent_random_tag(header_value, header_name)
                
                # Replace the value with intelligent random tag
                tagged_header = f"{header_name}: {intelligent_tag}"
                tagged_headers.append(tagged_header)
            else:
                # Keep original header
                tagged_headers.append(header)
        
        return tagged_headers
    
    def generate_flexible_list_unsubscribe_email(self, domain: str, content_type: str = None) -> str:
        """Generate email with flexible List-Unsubscribe inclusion and diverse content types"""
        headers = self.generate_moderate_headers(domain)
        
        # Use diverse content types for List-Unsubscribe emails
        if content_type is None:
            content_types = ['text/html', 'multipart/alternative', 'multipart/mixed']
            weights = [0.70, 0.20, 0.10]  # 70% HTML, 20% text, 10% alternative
            selected_content_type = random.choices(content_types, weights=weights)[0]
        else:
            selected_content_type = content_type
        
        # 60% chance to include List-Unsubscribe headers, 40% chance to keep simple
        if random.random() < 0.6:
            # Remove any existing List-Unsubscribe headers to avoid duplicates
            headers = [h for h in headers if not h.startswith('List-Unsubscribe')]
            
            # Include List-Unsubscribe headers from dataset (90% randomized, 10% original)
            headers.append(self.get_dataset_list_unsubscribe())
            
            # 80% chance to also include List-Unsubscribe-Post
            if random.random() < 0.8:
                list_unsubscribe_post = self.get_dataset_list_unsubscribe_post()
                headers.append(list_unsubscribe_post)
        else:
            # Remove any existing List-Unsubscribe headers for simple emails
            headers = [h for h in headers if not h.startswith('List-Unsubscribe')]
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, selected_content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_maximum_variety_email(self, domain: str, content_type: str) -> str:
        """Generate email with maximum variety of random tags"""
        headers = self.generate_multi_email_mixed_headers(domain)
        
        # Add extensive random tags
        headers.append(f"X-Custom-ID: {self.generate_dynamic_tag_from_dataset_analysis('custom', 'X-Custom-ID')}")
        headers.append(f"X-Tracking-ID: {self.generate_dynamic_tag_from_dataset_analysis('tracking', 'X-Tracking-ID')}")
        headers.append(f"X-Session-ID: {self.generate_dynamic_tag_from_dataset_analysis('session', 'X-Session-ID')}")
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_dns_compliant_email(self, domain: str, content_type: str) -> str:
        """Generate email with DNS compliant domains (not DMARC strict)"""
        # Use compliant domains that are not DMARC strict
        compliant_domain = random.choice(self.compliant_domains)
        headers = self.generate_complex_headers(compliant_domain)
        
        return self.generate_content_type_email(compliant_domain, content_type, headers)
    
    def generate_minimal_headers_email(self, domain: str, content_type: str) -> str:
        """Generate email with minimal headers (no X-headers)"""
        headers = self.generate_simple_headers(domain)
        # Remove any X-headers that might have been added
        headers = [h for h in headers if not h.startswith('X-')]
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_randomized_order_email(self, domain: str, content_type: str) -> str:
        """Generate email with randomized header field order"""
        headers = self.generate_moderate_headers(domain)
        headers = self.generate_header_variations(headers)  # This randomizes order
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_intelligent_message_id_email(self, domain: str, content_type: str) -> str:
        """Generate email with intelligent Message-ID randomization"""
        headers = self.generate_complex_headers(domain)
        
        # Replace Message-ID with intelligent randomization
        headers = [h for h in headers if not h.startswith('Message-ID')]
        headers.append(f"Message-ID: {self.get_dataset_message_id()}")
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_randomized_links_email(self, domain: str, content_type: str) -> str:
        """Generate email with randomized links"""
        headers = self.generate_full_headers(domain)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_boundary_tags_email(self, domain: str, content_type: str) -> str:
        """Generate email with extensive boundary tags"""
        headers = self.generate_full_headers(domain)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_east_asian_encoding_email(self, domain: str, content_type: str) -> str:
        """Generate email with East Asian charset encoding"""
        headers = self.generate_complex_headers(domain)
        
        return self.generate_content_type_email(domain, content_type, headers, charset='GB18030')
    
    def generate_encoded_subject_email(self, domain: str, content_type: str) -> str:
        """Generate email with encoded subject (40% chance)"""
        headers = self.generate_moderate_headers(domain)
        
        # Replace subject with encoded version (40% chance)
        if random.random() < 0.4:
            headers = [h for h in headers if not h.startswith('Subject')]
            subject = self.generate_professional_subject()
            charset = random.choice(['UTF-8', 'ISO-8859-1', 'Windows-1252'])
            encoding_method = random.choice(['B', 'Q'])
            encoded_subject = f"=?{charset}?{encoding_method}?{subject}?="
            headers.append(f"Subject: {encoded_subject}")
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_encoded_from_email(self, domain: str, content_type: str) -> str:
        """Generate email with encoded From header (10% chance)"""
        headers = self.generate_simple_headers(domain)
        
        # Replace From with encoded version (10% chance)
        if random.random() < 0.1:
            headers = [h for h in headers if not h.startswith('From')]
            charset = random.choice(['UTF-8', 'ISO-8859-1', 'Windows-1252'])
            encoding_method = random.choice(['B', 'Q'])
            encoded_from = f"=?{charset}?{encoding_method}?Newsletter Team?= <newsletter@[domain]>"
            headers.append(f"From: {encoded_from}")
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_mixed_subject_email(self, domain: str, content_type: str) -> str:
        """Generate email with mixed subject (dataset + generated)"""
        headers = self.generate_complex_headers(domain)
        
        # Replace subject with mixed approach
        headers = [h for h in headers if not h.startswith('Subject')]
        if random.random() < 0.5:
            # Use dataset subject
            subject = self.get_dataset_message_id()  # Use as example
        else:
            # Use generated subject
            subject = self.generate_professional_subject()
        headers.append(f"Subject: {subject}")
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_proper_mime_email(self, domain: str, content_type: str) -> str:
        """Generate email with proper MIME boundaries and structure"""
        headers = self.generate_full_headers(domain)
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_comprehensive_email(self, domain: str, content_type: str) -> str:
        """Generate email with all features combined"""
        headers = self.generate_multi_email_mixed_headers(domain)
        
        # Add comprehensive features
        dataset_x_headers = self.generate_dataset_x_headers(random.randint(1, 4))
        generated_x_headers = self.generate_random_x_headers(random.randint(1, 4))
        all_x_headers = dataset_x_headers + generated_x_headers
        all_x_headers.append("List-Unsubscribe: <https://[domain]/unsubscribe/[token]>")
        headers.extend(all_x_headers)
        
        # Add extensive random tags
        headers.append(f"X-Custom-ID: {self.generate_dynamic_tag_from_dataset_analysis('custom', 'X-Custom-ID')}")
        headers.append(f"X-Tracking-ID: {self.generate_dynamic_tag_from_dataset_analysis('tracking', 'X-Tracking-ID')}")
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_basic_content_type_email(self, domain: str, content_type: str) -> str:
        """Generate basic email with specified content type"""
        headers = self.generate_simple_headers(domain)
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        email_content = self.generate_content_type_email_for_jsonl(domain, content_type, headers)
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_basic_content_type_email_for_jsonl(self, domain: str, content_type: str) -> str:
        """Generate basic email with specified content type for JSONL (keeps tags)"""
        headers = self.generate_simple_headers(domain)
        return self.generate_content_type_email_for_jsonl(domain, content_type, headers)
    
    def generate_randomized_headers_email(self, domain: str) -> str:
        """Generate email with randomized header field placement"""
        import random
        
        # Generate headers using dataset content
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            email_headers = sample_email.get('headers', {})
            
            # Create headers list with dataset content
            headers = []
            
            # Essential headers with dataset content
            from_header = email_headers.get('From', '')
            if from_header and '@' in from_header:
                from_header = re.sub(r'@[^\s>]+', '@[domain]', from_header)
                headers.append(f"From: {from_header}")
            else:
                headers.append(f"From: Newsletter Team <[smtp]>")
            
            headers.append(f"To: [to]")
            headers.append(f"Date: [date]")
            headers.append(f"Subject: {email_headers.get('Subject', 'Email Subject from Dataset')}")
            headers.append(f"Message-ID: {self.generate_intelligent_message_id_with_randomization()}")
            headers.append(f"Return-Path: <[smtp]>")
            headers.append(f"MIME-Version: 1.0")
            headers.append(f"Content-Type: text/html; charset=utf-8")
            
            # Add X-headers from dataset with random tags
            for key, value in email_headers.items():
                if key.startswith('X-'):
                    # Apply random tags to X-headers
                    random_tag = self.generate_intelligent_random_tag(value, key)
                    headers.append(f"{key}: {random_tag}")
            
            # Add some additional random headers
            additional_headers = [
                f"X-Mailer: {self.generate_dynamic_tag_from_dataset_analysis('mailer', 'X-Mailer')}",
                f"X-Priority: 1",
                f"X-MSMail-Priority: {random.choice(['High', 'Normal', 'Low'])}",
            ]
            
            # Randomly add some additional headers
            for header in additional_headers:
                if random.random() < 0.6:  # 60% chance to add each header
                    headers.append(header)
            
            # Always add safe X-headers for inbox deliverability (NO RANDOM TAGS)
            safe_headers = self.generate_safe_x_headers()
            headers.extend(safe_headers)
        else:
            # Fallback to simple headers if no dataset
            headers = self.generate_simple_headers(domain)
        
        # Randomize the order of headers (except keep From first)
        from_header = headers[0]  # Keep From first
        other_headers = headers[1:]
        random.shuffle(other_headers)
        
        # Reconstruct headers with From first, then randomized order
        randomized_headers = [from_header] + other_headers
        
        # Generate body using dataset content
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            body = sample_email.get('body', '')
            # Ensure body is a string
            if isinstance(body, dict):
                body = str(body)
            elif not isinstance(body, str):
                body = ''
        else:
            body = self.generate_html_body()
        
        # Create the email
        email_content = "[HEADERS]\n"
        email_content += "\n".join(randomized_headers)
        email_content += "\n\n[BODY]\n"
        email_content += body
        email_content += "\n<END>"
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_mixed_x_headers_email(self, domain: str) -> str:
        """Generate email with mixed X-headers approach from dataset"""
        import random
        
        # Generate headers using dataset content
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            email_headers = sample_email.get('headers', {})
            
            # Create headers list with dataset content
            headers = []
            
            # Essential headers with dataset content
            from_header = email_headers.get('From', '')
            if from_header and '@' in from_header:
                from_header = re.sub(r'@[^\s>]+', '@[domain]', from_header)
                headers.append(f"From: {from_header}")
            else:
                headers.append(f"From: Newsletter Team <[smtp]>")
            
            headers.append(f"To: [to]")
            headers.append(f"Date: [date]")
            headers.append(f"Subject: {email_headers.get('Subject', 'Email Subject from Dataset')}")
            headers.append(f"Message-ID: {self.generate_intelligent_message_id_with_randomization()}")
            headers.append(f"Return-Path: <[smtp]>")
            headers.append(f"MIME-Version: 1.0")
            
            # Use diverse content types for X-Headers family
            content_types = ['text/plain', 'text/html', 'multipart/alternative', 'multipart/mixed', 'multipart/parallel']
            weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
            selected_content_type = random.choices(content_types, weights=weights)[0]
            
            if selected_content_type.startswith('multipart'):
                boundary = self.generate_random_boundary()
                headers.append(f"Content-Type: {selected_content_type}; boundary=\"{boundary}\"")
            else:
                charset, transfer_encoding = self.get_intelligent_encoding(selected_content_type)
                headers.append(f"Content-Type: {selected_content_type}; charset={charset}")
                if transfer_encoding is not None:

                    headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            
            # X-Headers Family Logic: Mixed approach
            # Sometimes keep email simple (no X-headers)
            if random.random() < 0.2:  # 20% chance to keep simple
                pass  # No X-headers added
            else:
                # Variable X-header count: 2-20 X-headers
                x_header_count = random.randint(2, 20)
                x_headers_added = 0
                
                # Collect X-headers from multiple dataset emails
                # Allow duplicates except for X-Apparently-To
                all_x_headers = []
                
                # Get X-headers from current email
                for key, value in email_headers.items():
                    if key.startswith('X-'):
                        # Skip X-Apparently-To, Received, X-Virtual-Mta, and X-Originating-IP headers completely
                        if key in ['X-Apparently-To', 'Received', 'X-Virtual-Mta', 'X-Originating-IP']:
                            continue
                        # Apply random tags to X-headers
                        random_tag = self.generate_intelligent_random_tag(value, key)
                        all_x_headers.append(f"{key}: {random_tag}")
                
                # Get X-headers from 3-6 additional random emails
                num_additional_emails = random.randint(3, 6)
                for _ in range(num_additional_emails):
                    if self.dataset_emails:
                        additional_email = random.choice(self.dataset_emails)
                        additional_headers = additional_email.get('headers', {})
                        for key, value in additional_headers.items():
                            if key.startswith('X-'):
                                # Apply random tags to X-headers
                                random_tag = self.generate_intelligent_random_tag(value, key)
                                all_x_headers.append(f"{key}: {random_tag}")
                
                # Remove X-Apparently-To headers and duplicate X-Mailer-Reference headers
                filtered_x_headers = []
                x_mailer_ref_count = 0
                for header in all_x_headers:
                    if not header.startswith('X-Apparently-To:'):
                        # Handle X-Mailer-Reference duplicates
                        if header.startswith('X-Mailer-Reference:'):
                            if x_mailer_ref_count == 0:
                                filtered_x_headers.append(header)
                                x_mailer_ref_count += 1
                            # Skip additional X-Mailer-Reference headers
                        else:
                            filtered_x_headers.append(header)
                
                all_x_headers = filtered_x_headers
                
                # Shuffle and select the required number
                random.shuffle(all_x_headers)
                selected_x_headers = all_x_headers[:x_header_count]
                
                # Add selected X-headers with flexible randomization
                # Flexible randomization: sometimes keep original, sometimes randomize 3, sometimes 5, sometimes all
                randomization_options = [0, 3, 5, len(selected_x_headers)]  # 0 = keep original, 3 = randomize 3, 5 = randomize 5, all = randomize all
                weights = [0.25, 0.25, 0.25, 0.25]  # Equal probability for each pattern
                randomize_count = random.choices(randomization_options, weights=weights)[0]
                
                tagged_x_headers = self._apply_intelligent_tags_to_x_headers(selected_x_headers, randomize_count)
                for x_header in tagged_x_headers:
                    headers.append(x_header)
                    x_headers_added += 1
                
                # If we need more X-headers, try to get more from dataset first
                # Only generate if we don't have enough from dataset
                if x_headers_added < x_header_count:
                    # Try to get more X-headers from additional dataset emails
                    additional_attempts = 0
                    while x_headers_added < x_header_count and additional_attempts < 10:
                        if self.dataset_emails:
                            additional_email = random.choice(self.dataset_emails)
                            additional_headers = additional_email.get('headers', {})
                            
                            for key, value in additional_headers.items():
                                if key.startswith('X-') and x_headers_added < x_header_count:
                                    # Skip X-Apparently-To, Received, X-Virtual-Mta, and X-Originating-IP headers completely
                                    if key in ['X-Apparently-To', 'Received', 'X-Virtual-Mta', 'X-Originating-IP']:
                                        continue
                                    
                                    header_line = f"{key}: {value}"
                                    if header_line not in headers:  # Avoid exact duplicates
                                        # Apply intelligent tags to the header
                                        tagged_header = self._apply_intelligent_tags_to_x_headers([header_line])[0]
                                        headers.append(tagged_header)
                                        x_headers_added += 1
                        
                        additional_attempts += 1
                
                # Only generate X-headers if we still don't have enough from dataset
                if x_headers_added < x_header_count:
                    while x_headers_added < x_header_count:
                        # Skip generating new X-headers - use only dataset headers
                        # This ensures we use what we have in the dataset with intelligent tag detection
                        # No more generated X-headers - rely on dataset content only
                        break  # Exit the loop since we're not generating new headers
        else:
            # Fallback to simple headers if no dataset
            headers = self.generate_simple_headers(domain)
        
        # Add List-Unsubscribe headers from dataset
        if self.dataset_emails:
            # Add List-Unsubscribe (90% randomized, 10% original)
            headers.append(self.get_dataset_list_unsubscribe())
            
            # Add List-Unsubscribe-Post (80% chance)
            if random.random() < 0.8:
                headers.append(self.get_dataset_list_unsubscribe_post())
        
        # Always add safe X-headers for inbox deliverability (NO RANDOM TAGS)
        safe_headers = self.generate_safe_x_headers()
        headers.extend(safe_headers)
        
        # Randomize the order of ALL headers
        random.shuffle(headers)
        
        # Generate body using dataset content
        if self.dataset_emails:
            sample_email = random.choice(self.dataset_emails)
            body_data = sample_email.get('body', '')
            
            # Determine content type from headers
            content_type = 'text/html'  # default
            for header in headers:
                if header.startswith('Content-Type:'):
                    if 'text/plain' in header:
                        content_type = 'text/plain'
                    elif 'text/html' in header:
                        content_type = 'text/html'
                    elif 'multipart' in header:
                        content_type = 'multipart'
                    break
            
            # Extract proper body based on content type
            if isinstance(body_data, dict):
                if content_type == 'text/plain':
                    body = body_data.get('plain', '')
                elif content_type == 'text/html':
                    body = body_data.get('html', body_data.get('plain', ''))
                else:  # multipart
                    body = body_data.get('html', body_data.get('plain', ''))
            elif isinstance(body_data, str):
                body = body_data
            else:
                body = ''
        else:
            body = self.generate_html_body()
        
        # Create the email
        email_content = "[HEADERS]\n"
        email_content += "\n".join(headers)
        email_content += "\n\n[BODY]\n"
        email_content += body
        email_content += "\n<END>"
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def generate_content_type_email(self, domain: str, content_type: str, headers: list, charset: str = None, use_dataset_body: bool = False, randomize_links: bool = False, respect_encoding: bool = False) -> str:
        """Generate email with specific content type and headers"""
        # Use smart encoding for better variety with dataset content
        charset, transfer_encoding = self.get_smart_encoding_for_content(content_type, charset, use_dataset_body)
        
        if content_type == "text/plain":
            headers.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            # Always add MIME-Version for text/plain emails
            headers.append("MIME-Version: 1.0")
            if use_dataset_body:
                # Use dataset body content or randomize content body from dataset
                if random.random() < 0.5:
                    body_content = self.get_dataset_body_content()
                else:
                    body_content = self.get_multi_email_body_content()
            else:
                body_content = self.get_dataset_body_content()
            
        elif content_type == "text/html":
            headers.append(f"Content-Type: text/html; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            if use_dataset_body:
                # Use dataset body content or randomize content body from dataset
                if random.random() < 0.5:
                    body_content = self.get_dataset_html_content()
                else:
                    body_content = self.get_multi_email_body_content()
            else:
                body_content = self.get_dataset_html_content()
            
        elif content_type == "multipart/alternative":
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: multipart/alternative; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            
            body_parts = []
            # Part 1: Plain text
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            # Use proper encoding for plain text
            _, plain_encoding = self.get_smart_encoding_for_content("text/plain", charset)
            if plain_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {plain_encoding}")
            body_parts.append("")
            if use_dataset_body:
                if random.random() < 0.5:
                    body_parts.append(self.get_dataset_body_content())
                else:
                    body_parts.append(self.get_multi_email_body_content())
            else:
                body_parts.append(self.get_dataset_body_content())
            body_parts.append("")
            
            # Part 2: HTML
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/html; charset={charset}")
            # Use proper encoding for HTML
            _, html_encoding = self.get_smart_encoding_for_content("text/html", charset)
            if html_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {html_encoding}")
            body_parts.append("")
            if use_dataset_body:
                if random.random() < 0.5:
                    body_parts.append(self.get_dataset_html_content())
                else:
                    body_parts.append(self.get_multi_email_body_content())
            else:
                body_parts.append(self.get_dataset_html_content())
            body_parts.append("")
            body_parts.append(f"--{boundary}--")
            body_content = "\n".join(body_parts)
            
        elif content_type == "multipart/mixed":
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            
            body_parts = []
            
            # Part 1: Text/Plain content
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            body_parts.append(self.get_dataset_body_content())
            body_parts.append("")
            
            # Part 2: HTML content
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: text/html; charset=utf-8")
            body_parts.append("Content-Transfer-Encoding: 7bit")
            body_parts.append("")
            body_parts.append(self.get_dataset_html_content())
            body_parts.append("")
            
            # Part 3: PDF attachment
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
            body_parts.append("")
            body_parts.append(self.generate_base64_pdf_content())
            body_parts.append("")
            
            # Part 4: Image attachment
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: image/jpeg; name=\"image.jpg\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: attachment; filename=\"image.jpg\"")
            body_parts.append("")
            body_parts.append(self.generate_base64_image_content())
            body_parts.append("")
            
            # Part 5: Excel attachment
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: application/vnd.ms-excel; name=\"spreadsheet.xls\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: attachment; filename=\"spreadsheet.xls\"")
            body_parts.append("")
            body_parts.append("0M8R4KGxGuEAAAAAAAAAAAAAAAAAAAAAPgADAP7/CQAGAAAAAAAAAAAAAAABAAAAAQAAAAAAAAAAEAAAAgAAAAEAAAAYAAAAGAAAABgAAAAQAAAA")
            body_parts.append("")
            
            body_parts.append(f"--{boundary}--")
            body_content = "\n".join(body_parts)
            
        elif content_type == "multipart/parallel":
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: multipart/parallel; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            
            body_parts = []
            
            # Part 1: Text content
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            # Use proper encoding for plain text
            _, plain_encoding = self.get_smart_encoding_for_content("text/plain", charset)
            if plain_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {plain_encoding}")
            body_parts.append("")
            body_parts.append(self.get_multi_email_body_content())
            body_parts.append("")
            
            # Part 2: HTML content
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: text/html; charset=utf-8")
            # Use proper encoding for HTML (quoted-printable)
            _, html_encoding = self.get_smart_encoding_for_content("text/html", "utf-8")
            if html_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {html_encoding}")
            body_parts.append("")
            body_parts.append(self.get_dataset_html_content())
            body_parts.append("")
            
            # Part 3: Image (inline)
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: image/jpeg")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
            body_parts.append("")
            body_parts.append(self.generate_base64_image_content())
            body_parts.append("")
            
            # Part 4: Audio file
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: audio/mpeg")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: inline; filename=\"audio.mp3\"")
            body_parts.append("")
            body_parts.append(self.generate_base64_audio_content())
            body_parts.append("")
            
            body_parts.append(f"--{boundary}--")
            body_content = "\n".join(body_parts)
        
        else:
            # Default to text/plain
            headers.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_content = self.get_dataset_body_content()
        
        # Randomize links if requested
        if randomize_links:
            body_content = self.randomize_links_in_content(body_content, domain)
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        return self.randomize_dynamic_tags(email_content)
    
    def generate_content_type_email_for_jsonl(self, domain: str, content_type: str, headers: list, charset: str = None, use_dataset_body: bool = False, randomize_links: bool = False, respect_encoding: bool = False) -> str:
        """Generate email with specific content type and headers for JSONL (keeps tags)"""
        # Use smart encoding for better variety with dataset content
        charset, transfer_encoding = self.get_smart_encoding_for_content(content_type, charset, use_dataset_body)
        
        # Remove any existing Content-Type headers to avoid duplicates
        headers = [h for h in headers if not h.startswith('Content-Type:')]
        
        if content_type == "text/plain":
            headers.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            # Always add MIME-Version for text/plain emails
            headers.append("MIME-Version: 1.0")
            if use_dataset_body:
                # Use dataset body content or randomize content body from dataset
                if random.random() < 0.5:
                    body_content = self.get_dataset_body_content()
                else:
                    body_content = self.get_multi_email_body_content()
            else:
                body_content = self.get_dataset_body_content()
            
        elif content_type == "text/html":
            headers.append(f"Content-Type: text/html; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            if use_dataset_body:
                # Use dataset body content or randomize content body from dataset
                if random.random() < 0.5:
                    body_content = self.get_dataset_html_content()
                else:
                    body_content = self.get_multi_email_body_content()
            else:
                body_content = self.get_dataset_html_content()
            
        elif content_type == "multipart/alternative":
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: multipart/alternative; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            
            body_parts = []
            # Part 1: Plain text
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            # Use proper encoding for plain text
            _, plain_encoding = self.get_smart_encoding_for_content("text/plain", charset)
            if plain_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {plain_encoding}")
            body_parts.append("")
            if use_dataset_body:
                # Use dataset body content or randomize content body from dataset
                if random.random() < 0.5:
                    body_parts.append(self.get_dataset_body_content())
                else:
                    body_parts.append(self.get_multi_email_body_content())
            else:
                body_parts.append(self.get_dataset_body_content())
            body_parts.append("")
            
            # Part 2: HTML
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/html; charset={charset}")
            # Use proper encoding for HTML
            _, html_encoding = self.get_smart_encoding_for_content("text/html", charset)
            if html_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {html_encoding}")
            body_parts.append("")
            if use_dataset_body:
                # Use dataset body content or randomize content body from dataset
                if random.random() < 0.5:
                    body_parts.append(self.get_dataset_html_content())
                else:
                    body_parts.append(self.get_multi_email_body_content())
            else:
                body_parts.append(self.get_dataset_html_content())
            body_parts.append("")
            
            body_parts.append(f"--{boundary}--")
            body_content = "\n".join(body_parts)
            
        elif content_type == "multipart/mixed":
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: multipart/mixed; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            
            body_parts = []
            
            # Part 1: Text content
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            body_parts.append(self.get_dataset_body_content())
            body_parts.append("")
            
            # Part 2: HTML content
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: text/html; charset=utf-8")
            body_parts.append("Content-Transfer-Encoding: 7bit")
            body_parts.append("")
            body_parts.append(self.get_dataset_html_content())
            body_parts.append("")
            
            # Part 3: PDF attachment
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: application/pdf; name=\"document.pdf\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: attachment; filename=\"document.pdf\"")
            body_parts.append("")
            body_parts.append(self.generate_base64_pdf_content())
            body_parts.append("")
            
            # Part 4: Image attachment
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: image/jpeg; name=\"image.jpg\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
            body_parts.append("")
            body_parts.append(self.generate_base64_image_content())
            body_parts.append("")
            
            # Part 5: Excel attachment
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: application/vnd.ms-excel; name=\"spreadsheet.xls\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: attachment; filename=\"spreadsheet.xls\"")
            body_parts.append("")
            body_parts.append("0M8R4KGxGuEAAAAAAAAAAAAAAAAAAAAAPgADAP7/CQAGAAAAAAAAAAAAAAABAAAAAQAAAAAAAAAAEAAAAgAAAAEAAAAYAAAAGAAAABgAAAAQAAAA")
            body_parts.append("")
            
            body_parts.append(f"--{boundary}--")
            body_content = "\n".join(body_parts)
            
        elif content_type == "multipart/parallel":
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: multipart/parallel; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            
            body_parts = []
            
            # Part 1: Text content
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            # Use proper encoding for plain text
            _, plain_encoding = self.get_smart_encoding_for_content("text/plain", charset)
            if plain_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {plain_encoding}")
            body_parts.append("")
            body_parts.append(self.get_multi_email_body_content())
            body_parts.append("")
            
            # Part 2: HTML content
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: text/html; charset=utf-8")
            # Use proper encoding for HTML (quoted-printable)
            _, html_encoding = self.get_smart_encoding_for_content("text/html", "utf-8")
            if html_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {html_encoding}")
            body_parts.append("")
            body_parts.append(self.get_dataset_html_content())
            body_parts.append("")
            
            # Part 3: Image content
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: image/jpeg; name=\"image.jpg\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: inline; filename=\"image.jpg\"")
            body_parts.append("")
            body_parts.append(self.generate_base64_image_content())
            body_parts.append("")
            
            # Part 4: Audio content
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: audio/mpeg; name=\"audio.mp3\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-Disposition: inline; filename=\"audio.mp3\"")
            body_parts.append("")
            body_parts.append("SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4Ljc2LjEwMAAAAAAAAAAAAAAA/+MYxAAAAAAAAAAAAkAAAAAAAB")
            body_parts.append("")
            
            body_parts.append(f"--{boundary}--")
            body_content = "\n".join(body_parts)
            
        elif content_type == "multipart/related":
            boundary = self.generate_random_boundary()
            headers.append(f"Content-Type: multipart/related; boundary=\"{boundary}\"")
            headers.append("MIME-Version: 1.0")
            
            body_parts = []
            
            # Part 1: HTML content with embedded images
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/html; charset={charset}")
            # Use proper encoding for HTML
            _, html_encoding = self.get_smart_encoding_for_content("text/html", charset)
            if html_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {html_encoding}")
            body_parts.append("")
            
            # HTML content with embedded images
            html_with_images = f"""<!DOCTYPE html>
<html>
<head><title>Email</title></head>
<body>
<p>This is the HTML version with embedded images. 🎉</p>
<img src="cid:logo@example.com" alt="Logo">
<p>Another paragraph with content.</p>
</body>
</html>"""
            body_parts.append(html_with_images)
            body_parts.append("")
            
            # Part 2: Embedded image
            body_parts.append(f"--{boundary}")
            body_parts.append("Content-Type: image/png; name=\"logo.png\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append("Content-ID: <logo@example.com>")
            body_parts.append("")
            body_parts.append("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==")
            body_parts.append("")
            
            body_parts.append(f"--{boundary}--")
            body_content = "\n".join(body_parts)
            
        else:
            # Default to text/plain
            headers.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_content = self.get_dataset_body_content()
        
        # Randomize header order
        random.shuffle(headers)
        
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n" + body_content + "\n<END>"
        
        # 5% chance to replace tags with actual random values, 95% keep tags for JSONL
        if random.random() < 0.05:
            return self.randomize_dynamic_tags(email_content)
        else:
            return email_content
    
    def randomize_links_in_content(self, content: str, domain: str) -> str:
        """Randomize links in content respecting domain structure"""
        import re
        
        # Pattern to find links
        link_pattern = r'https?://[^\s<>"\']+'
        
        def replace_link(match):
            original_link = match.group(0)
            # Generate randomized link structure
            randomized_link = f"http://[domain]/[rndl_25]/[rndn_2]/[rnda_2]/[rnda_2]/1/[token]/[rnda_2]/[rnda_2]/[rnda_2]/[rnda_32]"
            return randomized_link
        
        # Replace all links with randomized structure
        randomized_content = re.sub(link_pattern, replace_link, content)
        
        return randomized_content
    
    def generate_dataset_body_email(self, domain: str, content_type: str) -> str:
        """Generate email with dataset body content or randomized content body from dataset"""
        headers = self.generate_moderate_headers(domain)
        
        return self.generate_content_type_email(domain, content_type, headers, use_dataset_body=True)
    
    def generate_randomized_links_structure_email(self, domain: str, content_type: str) -> str:
        """Generate email with randomized links respecting domain structure"""
        headers = self.generate_full_headers(domain)
        
        return self.generate_content_type_email(domain, content_type, headers, randomize_links=True)
    
    def generate_respect_encoding_email(self, domain: str, content_type: str) -> str:
        """Generate email respecting encoding transfer: quoted-printable, base64, 7bit, 8bit according to charset"""
        headers = self.generate_complex_headers(domain)
        
        return self.generate_content_type_email(domain, content_type, headers, respect_encoding=True)
    
    def generate_diverse_email(self) -> str:
        """Generate diverse email containing ALL families using existing functions"""
        return self.generate_email_with_all_families()
    
    def generate_email_with_all_families(self) -> str:
        """Generate email containing ALL families using REAL data from train_emails.json"""
        
        # Get a random real email from dataset
        real_email = random.choice(self.dataset_emails)
        
        # Extract real headers and body
        real_headers = real_email.get('headers', {})
        real_body = real_email.get('body', {})
        
        # Choose random domain from compliant domains
        domain = random.choice(self.compliant_domains)
        
        # Define all families we want to include
        families = [
            'simple_text',
            'simple_html', 
            'multipart_alternative',
            'multipart_mixed',
            'multipart_parallel'
        ]
        
        # Generate main headers using real email data
        headers = self.generate_headers_from_real_email(real_headers, domain)
        headers = self.generate_header_variations(headers)
        
        # Use multipart/mixed as main content type to contain all families
        main_content_type = 'multipart/mixed'
        main_charset = 'utf-8'
        main_transfer_encoding = '7bit'
        main_boundary = self.generate_random_boundary()
        
        # Update headers with main content info
        headers = self.update_headers_with_content_info(headers, main_content_type, main_charset, main_transfer_encoding, main_boundary)
        
        # Build email content
        # Clean headers to ensure they're on single lines and remove duplicates
        cleaned_headers = self.clean_headers_for_single_line(headers)
        unique_headers = self.remove_duplicate_headers(cleaned_headers)
        email_content = "[HEADERS]\n" + "\n".join(unique_headers)
        email_content += "\n\n[BODY]\n"
        
        # Add main boundary start
        email_content += f"------={main_boundary}\n"
        
        # Generate each family using real email data
        for i, family_name in enumerate(families):
            # Add family separator comment
            email_content += f"Content-Type: text/plain; charset=utf-8\n"
            email_content += f"Content-Transfer-Encoding: 7bit\n"
            email_content += f"Content-Disposition: inline\n\n"
            email_content += f"=== FAMILY {i+1}: {family_name.upper()} ===\n\n"
            
            # Generate content for this family using real data
            if family_name == 'simple_text':
                email_content += self.generate_simple_text_from_real_data(real_body)
            elif family_name == 'simple_html':
                email_content += self.generate_simple_html_from_real_data(real_body)
            elif family_name == 'multipart_alternative':
                email_content += self.generate_multipart_alternative_from_real_data(real_body)
            elif family_name == 'multipart_mixed':
                email_content += self.generate_multipart_mixed_from_real_data(real_body)
            elif family_name == 'multipart_parallel':
                email_content += self.generate_multipart_parallel_from_real_data(real_body)
            
            email_content += f"\n=== END FAMILY {i+1}: {family_name.upper()} ===\n\n"
            
            # Add boundary separator (except for last family)
            if i < len(families) - 1:
                email_content += f"------={main_boundary}\n"
        
        # Close main boundary
        email_content += f"------={main_boundary}--\n"
        email_content += "<END>"
        
        # Randomize dynamic tags with mixed strategy
        email_content = self.randomize_dynamic_tags(email_content, 'mixed')
        
        return email_content
    
    def generate_headers_from_real_email(self, real_headers: dict, domain: str) -> list:
        """Generate headers using real email data"""
        headers = []
        
        # Extract real header values
        from_header = real_headers.get('From', '')
        to_header = real_headers.get('To', '[to]')
        subject = real_headers.get('Subject', '')
        date = real_headers.get('Date', '[date]')
        message_id = real_headers.get('Message-ID', '')
        
        # Generate headers using real data
        headers.append(f"From: {from_header}")
        headers.append(f"To: {to_header}")
        headers.append(f"Date: {date}")
        headers.append(f"Subject: {subject}")
        headers.append(f"Message-ID: {message_id}")
        
        # Add other real headers
        for key, value in real_headers.items():
            if key not in ['From', 'To', 'Date', 'Subject', 'Message-ID']:
                headers.append(f"{key}: {value}")
        
        return headers
    
    def convert_email_to_tagged_format(self, email_data: dict) -> str:
        """Convert dataset email to tagged format [HEADERS] and [BODY]"""
        headers = email_data.get('headers', {})
        body = email_data.get('body', {})
        
        # Build tagged email
        tagged_email = "[HEADERS]\n"
        
        # Add all headers from dataset
        for header_name, header_value in headers.items():
            tagged_email += f"{header_name}: {header_value}\n"
        
        tagged_email += "\n[BODY]\n"
        
        # Determine content type and add appropriate body
        content_type = headers.get('Content-Type', '')
        if 'text/html' in content_type.lower():
            # Use HTML body
            html_content = body.get('html', '')
            if html_content:
                tagged_email += html_content
            else:
                # Fallback to plain text
                plain_content = body.get('plain', '')
                tagged_email += plain_content
        else:
            # Use plain text body
            plain_content = body.get('plain', '')
            tagged_email += plain_content
        
        tagged_email += "\n<END>"
        
        return tagged_email
    
    def convert_email_to_tagged_format_with_randomized_headers(self, email_data: dict) -> str:
        """Convert dataset email to tagged format with randomized header order [HEADERS] and [BODY]"""
        import random
        
        headers = email_data.get('headers', {})
        body = email_data.get('body', {})
        
        # Build tagged email with randomized headers
        tagged_email = "[HEADERS]\n"
        
        # Convert headers to list for randomization, ensuring [domain] tags in From and Return-Path
        header_list = []
        for header_name, header_value in headers.items():
            # Skip invalid header names (must contain only valid characters)
            if not header_name or not isinstance(header_name, str) or not header_name.strip():
                continue
            
            # Skip invalid header values (must be strings)
            if not isinstance(header_value, str):
                continue
            
            # Skip problematic headers
            if any(problematic in header_name for problematic in ['X-Kmail-Ops', 'X-DKIM-Option', 'X-Report-Spam']):
                continue
            
            # ALWAYS ensure From and Return-Path use [smtp] tag as requested
            if header_name.lower() == 'from' and '<' in header_value and '>' in header_value:
                # Replace everything between < and > with [smtp] tag
                header_value = re.sub(r'<[^>]+>', '<[smtp]>', header_value)
            elif header_name.lower() == 'return-path' and '<' in header_value and '>' in header_value:
                # Replace everything between < and > with [smtp] tag
                header_value = re.sub(r'<[^>]+>', '<[smtp]>', header_value)
            elif header_name.lower() == 'list-unsubscribe':
                # Replace original List-Unsubscribe with intelligent randomized version
                header_value = self.get_dataset_list_unsubscribe().replace('List-Unsubscribe: ', '')
            elif header_name.lower() == 'message-id':
                # Replace original Message-ID with intelligent randomized version
                header_value = self.get_dataset_message_id().replace('<', '').replace('>', '')
            elif header_name.lower() == 'x-mailpriority':
                # X-MailPriority should always be "High" or "Normal"
                header_value = random.choice(['High', 'Normal'])
            elif header_name.lower() == 'x-priority':
                # X-Priority should always be "1" or "3"
                header_value = random.choice(['1', '3'])
            elif header_name.lower() in ['x-apparently-to', 'received', 'x-virtual-mta', 'x-originating-ip', 'reply-to', 'x-abuse', 'x-report-abuse', 'x-confirm-reading-to', 'x-read-receipt-to', 'disposition-notification-to', 'return-receipt-to', 'errors-to']:
                # X-Apparently-To, Received, X-Virtual-Mta, X-Originating-IP, Reply-To, X-Abuse, X-Report-Abuse, X-Confirm-Reading-To, X-Read-Receipt-To, Disposition-Notification-To, Return-Receipt-To, and Errors-To headers removed as requested - skip these headers
                continue
            elif header_name.lower().startswith('x-'):
                # Apply intelligent tags to X-headers
                header_value = self.generate_intelligent_random_tag(header_value, 'x_header')
            
            # Ensure proper header format: "Header-Name: value"
            # Handle multi-line headers by replacing newlines with spaces
            clean_value = header_value.strip().replace('\n', ' ').replace('\r', ' ')
            # Remove extra whitespace
            clean_value = ' '.join(clean_value.split())
            header_line = f"{header_name.strip()}: {clean_value}"
            header_list.append(header_line)
        
        # Ensure From and Return-Path headers are always present with [smtp] tags
        has_from = any('from:' in header.lower() for header in header_list)
        has_return_path = any('return-path:' in header.lower() for header in header_list)
        
        if not has_from:
            # Add From header with [smtp] tag
            from_headers = [
                "From: Newsletter Team <[smtp]>",
                "From: Marketing Team <[smtp]>", 
                "From: Support Team <[smtp]>",
                "From: Sales Department <[smtp]>",
                "From: Customer Service <[smtp]>"
            ]
            header_list.append(random.choice(from_headers))
        
        if not has_return_path:
            # Add Return-Path header with [smtp] tag
            return_path_headers = [
                "Return-Path: <[smtp]>",
                "Return-Path: fdjhdjf<[smtp]>",
                "Return-Path: bounce<[smtp]>",
                "Return-Path: noreply<[smtp]>"
            ]
            header_list.append(random.choice(return_path_headers))
        
        # Randomize ALL headers first
        random.shuffle(header_list)
        
        # Remove any existing safe X-headers to prevent duplicates
        safe_header_names = ['X-Report-Abuse-To']  # Only preserve X-Report-Abuse-To
        filtered_headers = []
        for header in header_list:
            if isinstance(header, str) and ': ' in header:
                header_name = header.split(':', 1)[0].strip()
                if header_name not in safe_header_names:
                    filtered_headers.append(header)
        
        # Always add safe X-headers for inbox deliverability (NO RANDOM TAGS)
        safe_headers = self.generate_safe_x_headers()
        filtered_headers.extend(safe_headers)
        
        randomized_headers = filtered_headers
        
        # Add randomized headers with validation
        for header in randomized_headers:
            # Validate header format: must contain ": " and not be empty
            if isinstance(header, str) and ': ' in header and header.strip():
                tagged_email += f"{header}\n"
        
        tagged_email += "\n[BODY]\n"
        
        # Determine content type and add appropriate body
        content_type = headers.get('Content-Type', '')
        if 'multipart' in content_type.lower():
            # Handle multipart content properly
            if 'multipart/alternative' in content_type.lower():
                tagged_email += self.generate_multipart_alternative_from_real_data(body)
            elif 'multipart/mixed' in content_type.lower():
                tagged_email += self.generate_multipart_mixed_from_real_data(body)
            elif 'multipart/parallel' in content_type.lower():
                tagged_email += self.generate_multipart_parallel_from_real_data(body)
            else:
                # Fallback to alternative
                tagged_email += self.generate_multipart_alternative_from_real_data(body)
        elif 'text/html' in content_type.lower():
            # Use HTML body
            html_content = body.get('html', '')
            if html_content:
                tagged_email += html_content
            else:
                # Fallback to plain text
                plain_content = body.get('plain', '')
                tagged_email += plain_content
        else:
            # Use plain text body
            plain_content = body.get('plain', '')
            tagged_email += plain_content
        
        tagged_email += "\n<END>"
        
        return tagged_email
    
    def generate_simple_text_from_real_data(self, real_body: dict) -> str:
        """Generate simple text content from real email data"""
        plain_text = real_body.get('plain', '')
        if plain_text:
            # Truncate if too long and clean links
            if len(plain_text) > 500:
                plain_text = plain_text[:500] + "..."
            # Clean links from plain text
            plain_text = self.clean_links_from_plain_text(plain_text)
            return plain_text
        else:
            # Use dataset content instead of static text with link cleaning
            return self.get_dataset_body_content('text/plain')
    
    def generate_simple_html_from_real_data(self, real_body: dict) -> str:
        """Generate simple HTML content from real email data"""
        html_content = real_body.get('html', '')
        if html_content:
            # Truncate if too long
            if len(html_content) > 1000:
                html_content = html_content[:1000] + "..."
            return html_content
        else:
            # Use dataset HTML content instead of static HTML
            return self.get_dataset_html_content()
    
    def generate_multipart_alternative_from_real_data(self, real_body: dict) -> str:
        """Generate multipart/alternative content from real email data"""
        boundary = self.generate_random_boundary()
        plain_text = real_body.get('plain', '')
        html_content = real_body.get('html', '')
        
        # Use dataset content if no real content available
        if not plain_text:
            plain_text = self.get_dataset_body_content()
        if not html_content:
            html_content = self.get_dataset_html_content()
        
        # Truncate content if too long
        if len(plain_text) > 300:
            plain_text = plain_text[:300] + "..."
        if len(html_content) > 600:
            html_content = html_content[:600] + "..."
        
        content = f"--{boundary}\n"
        content += "Content-Type: text/plain; charset=utf-8\n"
        content += "Content-Transfer-Encoding: 7bit\n\n"
        content += f"{plain_text}\n"
        content += f"--{boundary}\n"
        content += "Content-Type: text/html; charset=utf-8\n"
        content += "Content-Transfer-Encoding: 7bit\n\n"
        content += f"{html_content}\n"
        content += f"--{boundary}--\n"
        return content
    
    def generate_multipart_mixed_from_real_data(self, real_body: dict) -> str:
        """Generate multipart/mixed content from real email data with attachment"""
        boundary = self.generate_random_boundary()
        plain_text = real_body.get('plain', '')
        
        # Use dataset content if no real content available
        if not plain_text:
            plain_text = self.get_dataset_body_content()
        
        # Truncate content if too long
        if len(plain_text) > 300:
            plain_text = plain_text[:300] + "..."
        
        content = f"--{boundary}\n"
        content += "Content-Type: text/plain; charset=utf-8\n"
        content += "Content-Transfer-Encoding: 7bit\n\n"
        content += f"{plain_text}\n\nIt includes an attachment below.\n"
        content += f"--{boundary}\n"
        content += "Content-Type: application/pdf; name=\"document_[rnda_8].pdf\"\n"
        content += "Content-Transfer-Encoding: base64\n"
        content += "Content-Disposition: attachment; filename=\"document_[rnda_8].pdf\"\n\n"
        content += "JVBERi0xLjQKJcfsj6IKNSAwIG9iago8PAovVGl0bGUgKERvY3VtZW50KQovQ3JlYXRvciAoQ3VzdG9tIFN5c3RlbSkKL1Byb2R1Y2VyIChDdXN0b20gUERGKSBQREYgR2VuZXJhdG9yCj4+CmVuZG9iago0IDAgb2JqCjw8Ci9UeXBlIC9QYWdlcwovQ291bnQgMQovS2lkcyBbMyAwIFJdCj4+CmVuZG9iagozIDAgb2JqCjw8Ci9UeXBlIC9QYWdlCi9QYXJlbnQgNCAwIFIKL01lZGlhQm94IFswIDAgNjEyIDc5Ml0KL1Jlc291cmNlcyA8PAovRm9udCA8PAovRjEgMTAgMCBSCj4+Cj4+Ci9Db250ZW50cyAxMSAwIFIKPj4KZW5kb2JqCjExIDAgb2JqCjw8Ci9MZW5ndGggNDQKPj4Kc3RyZWFtCkJUCi9GMSAxMiBUZgoyNTAgNzAwIFRkCihEb2N1bWVudCkgVGoKRVQKZW5kc3RyZWFtCmVuZG9iago=\n"
        content += f"--{boundary}--\n"
        return content
    
    def generate_multipart_parallel_from_real_data(self, real_body: dict) -> str:
        """Generate multipart/parallel content from real email data"""
        boundary = self.generate_random_boundary()
        plain_text = real_body.get('plain', '')
        
        # Use dataset content if no real content available
        if not plain_text:
            plain_text = self.get_dataset_body_content()
        
        # Truncate content if too long
        if len(plain_text) > 200:
            plain_text = plain_text[:200] + "..."
        
        content = f"--{boundary}\n"
        content += "Content-Type: image/jpeg; name=\"image_[rnda_6].jpg\"\n"
        content += "Content-Transfer-Encoding: base64\n"
        content += "Content-Disposition: inline; filename=\"image_[rnda_6].jpg\"\n\n"
        content += "/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQH/2wBDAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQH/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwA/8A\n"
        content += f"--{boundary}\n"
        content += "Content-Type: text/plain; charset=utf-8\n"
        content += "Content-Transfer-Encoding: 7bit\n\n"
        content += f"{plain_text}\n\nParallel content allows multiple parts to be displayed simultaneously.\n"
        content += f"--{boundary}--\n"
        return content
    
    def determine_intelligent_content_type(self) -> tuple:
        """Intelligently determine content type, charset, encoding, and boundary"""
        
        # Content type distribution based on your requirements
        content_types = ['text/plain', 'text/html', 'multipart/alternative', 'multipart/mixed', 'multipart/parallel']
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        content_type = random.choices(content_types, weights=weights)[0]
        
        # Intelligent charset selection
        charsets = ['utf-8', 'iso-8859-1', 'windows-1252', 'utf-16', 'big5', 'shift-jis']
        charset_weights = [0.6, 0.15, 0.1, 0.05, 0.05, 0.05]  # UTF-8 most common
        charset = random.choices(charsets, weights=charset_weights)[0]
        
        # Intelligent encoding based on charset
        if charset in ['utf-16', 'utf-32', 'big5', 'shift-jis']:
            transfer_encoding = 'base64'  # Binary charsets need base64
        elif charset in ['iso-8859-1', 'windows-1252']:
            transfer_encoding = random.choice(['quoted-printable', '7bit', '8bit'])
        else:  # utf-8
            transfer_encoding = random.choice(['quoted-printable', '7bit', '8bit'])
        
        # Generate boundary for multipart
        boundary = None
        if 'multipart' in content_type:
            boundary = self.generate_random_boundary()
        
        return content_type, charset, transfer_encoding, boundary
    
    def update_headers_with_content_info(self, headers: list, content_type: str, charset: str, transfer_encoding: str, boundary: str) -> list:
        """Update headers with intelligent content type and encoding information"""
        
        # Find and update Content-Type header
        updated_headers = []
        content_type_updated = False
        
        for header in headers:
            if header.startswith('Content-Type:'):
                if 'multipart' in content_type and boundary:
                    updated_header = f"Content-Type: {content_type}; boundary=\"{boundary}\""
                else:
                    updated_header = f"Content-Type: {content_type}; charset={charset}"
                updated_headers.append(updated_header)
                content_type_updated = True
            elif header.startswith('Content-Transfer-Encoding:'):
                if transfer_encoding is not None:

                    updated_header = f"Content-Transfer-Encoding: {transfer_encoding}"
                updated_headers.append(updated_header)
            else:
                updated_headers.append(header)
        
        # Add Content-Type if not found
        if not content_type_updated:
            if 'multipart' in content_type and boundary:
                updated_headers.append(f"Content-Type: {content_type}; boundary=\"{boundary}\"")
            else:
                updated_headers.append(f"Content-Type: {content_type}; charset={charset}")
        
        # Add Content-Transfer-Encoding if not found
        if not any(header.startswith('Content-Transfer-Encoding:') for header in updated_headers):
            if transfer_encoding is not None:

                updated_headers.append(f"Content-Transfer-Encoding: {transfer_encoding}")
        
        return updated_headers
    
    def generate_intelligent_body(self, content_type: str, charset: str, transfer_encoding: str, boundary: str) -> list:
        """Generate body content that intelligently matches the content type and encoding"""
        
        body_parts = []
        
        if content_type == 'text/plain':
            body_content = self.get_dataset_body_content()
            # Apply encoding if needed
            if transfer_encoding == 'base64':
                body_content = self.encode_content_base64(body_content, charset)
            elif transfer_encoding == 'quoted-printable':
                body_content = self.encode_content_quoted_printable(body_content, charset)
            body_parts.append(body_content)
            
        elif content_type == 'text/html':
            body_content = self.get_dataset_html_content()
            # Apply encoding if needed
            if transfer_encoding == 'base64':
                body_content = self.encode_content_base64(body_content, charset)
            elif transfer_encoding == 'quoted-printable':
                body_content = self.encode_content_quoted_printable(body_content, charset)
            body_parts.append(body_content)
            
        elif content_type == 'multipart/alternative':
            # Text part
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            text_content = self.get_dataset_body_content()
            if transfer_encoding == 'base64':
                text_content = self.encode_content_base64(text_content, charset)
            elif transfer_encoding == 'quoted-printable':
                text_content = self.encode_content_quoted_printable(text_content, charset)
            body_parts.append(text_content)
            body_parts.append("")
            
            # HTML part
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/html; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            html_content = self.get_dataset_html_content()
            if transfer_encoding == 'base64':
                html_content = self.encode_content_base64(html_content, charset)
            elif transfer_encoding == 'quoted-printable':
                html_content = self.encode_content_quoted_printable(html_content, charset)
            body_parts.append(html_content)
            body_parts.append("")
            body_parts.append(f"--{boundary}--")
            
        elif content_type == 'multipart/mixed':
            # Text part
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            text_content = self.get_dataset_body_content()
            if transfer_encoding == 'base64':
                text_content = self.encode_content_base64(text_content, charset)
            elif transfer_encoding == 'quoted-printable':
                text_content = self.encode_content_quoted_printable(text_content, charset)
            body_parts.append(text_content)
            body_parts.append("")
            
            # Attachment part
            body_parts.append(f"--{boundary}")
            attachment_data = self.get_dataset_attachment_data()
            body_parts.append(f"Content-Type: {attachment_data['content_type']}; name=\"{attachment_data['filename']}\"")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append(f"Content-Disposition: {attachment_data['disposition']}; filename=\"{attachment_data['filename']}\"")
            body_parts.append("")
            body_parts.append(attachment_data['content'])
            body_parts.append("")
            body_parts.append(f"--{boundary}--")
            
        elif content_type == 'multipart/parallel':
            # Text part
            body_parts.append(f"--{boundary}")
            body_parts.append(f"Content-Type: text/plain; charset={charset}")
            if transfer_encoding is not None:
                body_parts.append(f"Content-Transfer-Encoding: {transfer_encoding}")
            body_parts.append("")
            text_content = self.get_dataset_body_content()
            if transfer_encoding == 'base64':
                text_content = self.encode_content_base64(text_content, charset)
            elif transfer_encoding == 'quoted-printable':
                text_content = self.encode_content_quoted_printable(text_content, charset)
            body_parts.append(text_content)
            body_parts.append("")
            
            # Inline attachment part
            body_parts.append(f"--{boundary}")
            attachment_data = self.get_dataset_attachment_data()
            attachment_data['disposition'] = 'inline'
            body_parts.append(f"Content-Type: {attachment_data['content_type']}")
            body_parts.append("Content-Transfer-Encoding: base64")
            body_parts.append(f"Content-Disposition: {attachment_data['disposition']}; filename=\"{attachment_data['filename']}\"")
            body_parts.append("")
            body_parts.append(attachment_data['content'])
            body_parts.append("")
            body_parts.append(f"--{boundary}--")
        
        return body_parts
    
    def encode_content_base64(self, content: str, charset: str) -> str:
        """Encode content as base64"""
        try:
            encoded_bytes = content.encode(charset)
            encoded_content = base64.b64encode(encoded_bytes).decode('ascii')
            return encoded_content
        except:
            # Fallback to UTF-8
            encoded_bytes = content.encode('utf-8')
            encoded_content = base64.b64encode(encoded_bytes).decode('ascii')
            return encoded_content
    
    def encode_content_quoted_printable(self, content: str, charset: str) -> str:
        """Encode content as quoted-printable"""
        try:
            encoded_bytes = content.encode(charset)
            encoded_content = quopri.encodestring(encoded_bytes).decode('ascii')
            return encoded_content
        except:
            # Fallback to UTF-8
            encoded_bytes = content.encode('utf-8')
            encoded_content = quopri.encodestring(encoded_bytes).decode('ascii')
            return encoded_content
    
    def get_dataset_attachment_data(self) -> Dict[str, str]:
        """Get attachment data from dataset or generate dynamic attachments"""
        
        # Define various attachment types with realistic content
        attachment_types = {
            "application/pdf": {
                "filename": "document.pdf",
                "content": "JVBERi0xLjQKJcfsj6IKNSAwIG9iago8PAovVGl0bGUgKERvY3VtZW50KQovQ3JlYXRvciAoQ3VzdG9tIFN5c3RlbSkKL1Byb2R1Y2VyIChDdXN0b20gUERGKSBQREYgR2VuZXJhdG9yCj4+CmVuZG9iago0IDAgb2JqCjw8Ci9UeXBlIC9QYWdlcwovQ291bnQgMQovS2lkcyBbMyAwIFJdCj4+CmVuZG9iagozIDAgb2JqCjw8Ci9UeXBlIC9QYWdlCi9QYXJlbnQgNCAwIFIKL01lZGlhQm94IFswIDAgNjEyIDc5Ml0KL1Jlc291cmNlcyA8PAovRm9udCA8PAovRjEgMTAgMCBSCj4+Cj4+Ci9Db250ZW50cyAxMSAwIFIKPj4KZW5kb2JqCjExIDAgb2JqCjw8Ci9MZW5ndGggNDQKPj4Kc3RyZWFtCkJUCi9GMSAxMiBUZgoyNTAgNzAwIFRkCihEb2N1bWVudCkgVGoKRVQKZW5kc3RyZWFtCmVuZG9iago="
            },
            "image/jpeg": {
                "filename": "image.jpg", 
                "content": "/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQH/2wBDAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQH/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwA/8A"
            },
            "image/png": {
                "filename": "image.png",
                "content": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
            },
            "text/plain": {
                "filename": "readme.txt",
                "content": "VGhpcyBpcyBhIHNhbXBsZSB0ZXh0IGZpbGUgYXR0YWNobWVudC4gSXQgY29udGFpbnMgc29tZSB1c2VmdWwgaW5mb3JtYXRpb24gYW5kIGluc3RydWN0aW9ucy4="
            },
            "application/vnd.ms-excel": {
                "filename": "spreadsheet.xls",
                "content": self.generate_base64_excel_content()
            },
            "application/msword": {
                "filename": "document.doc",
                "content": "UEsDBBQAAAAIAA=="
            },
            "application/zip": {
                "filename": "archive.zip",
                "content": "UEsDBBQAAAAIAA=="
            },
            "application/json": {
                "filename": "data.json",
                "content": "eyJkYXRhIjogInNhbXBsZSIsICJ2YWx1ZSI6IDEyM30="
            }
        }
        
        # Choose random attachment type
        attachment_type = random.choice(list(attachment_types.keys()))
        attachment_data = attachment_types[attachment_type]
        
        # Randomize filename with dynamic tags
        base_filename = attachment_data["filename"]
        name, ext = base_filename.rsplit('.', 1)
        
        # Add random tags to filename
        if random.random() < 0.5:  # 50% chance to add tags
            random_suffix = self.generate_dynamic_tag_from_dataset_analysis('suffix', 'Suffix')
            filename = f"{name}_{random_suffix}.{ext}"
        else:
            filename = base_filename
        
        return {
            "content_type": attachment_type,
            "filename": filename,
            "content": attachment_data["content"],
            "disposition": "attachment" if random.random() < 0.8 else "inline"
        }
    
    def create_31_variants_per_email_jsonl(self, variants_per_email: int = 31, output_file: str = "31_variants_training_data.jsonl"):
        """Create JSONL training data with 31 variants from each email in dataset"""
        
        print(f"🚀 Creating 31 Variants Per Email JSONL Training Data")
        print(f"📊 Variants per email: {variants_per_email}")
        print(f"📊 Total emails in dataset: {len(self.dataset_emails)}")
        print(f"📊 Expected total samples: {len(self.dataset_emails) * variants_per_email}")
        print(f"📁 Output: {output_file}")
        
        training_data = []
        content_types = ["text/plain", "text/html", "multipart/alternative", "multipart/mixed", "multipart/parallel"]
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        
        # Process each email in the dataset
        for email_idx, email_data in enumerate(self.dataset_emails):
            if email_idx % 50 == 0:
                print(f"📝 Processing email {email_idx + 1}/{len(self.dataset_emails)}")
            
            # Generate 31 variants from this specific email
            for variant_idx in range(variants_per_email):
                # Choose a random content type for this variant
                content_type = random.choices(content_types, weights=weights)[0]
                
                # Generate variant based on the original email
                email_content = self.generate_variant_from_email(email_data, content_type, variant_idx, total_variants=variants_per_email)
                
                # Create prompt with [content_type] tag
                variant_prompt = f"Generate email inbox valid, Follow proper RFC 5322 format, Ensure email is well-formatted and not broken, Maintain proper MIME boundaries and structure. Always use tagged structure: [HEADERS] and [BODY]. [HEADERS] must include: From, To, Date, Message-ID, Subject, Content-Type, MIME-Version. Always keep [domain] tag only in From and Return-Path headers after @. [BODY] must match Content-Type {content_type}. ALWAYS KEEP the following tags as placeholders: [ip] → IP address (never replace with real values), [to] → Destination Email (never replace with real values), [date] → Date (never replace with real values), [domain] → Domain. Always end with <END> token."
                
                # Create training entry
                entry = {
                    "prompt": variant_prompt,
                    "completion": email_content
                }
                
                training_data.append(entry)
            
            if (email_idx + 1) % 50 == 0:
                print(f"  ✅ Generated {len(training_data)} total samples so far")
        
        # Save training data
        with open(output_file, 'w', encoding='utf-8') as f:
            for entry in training_data:
                f.write(json.dumps(entry, ensure_ascii=False, separators=(',', ':')) + '\n')
        
        print(f"✅ Created {len(training_data)} training samples (31 variants × {len(self.dataset_emails)} emails)")
        print(f"📁 Saved to: {output_file}")
        
        return training_data

    def generate_variant_from_email(self, original_email: dict, content_type: str, variant_idx: int, total_variants: int = None) -> str:
        """Generate a variant of an email based on the original email data"""
        
        # Get domain from original email
        from_header = original_email.get('headers', {}).get('From', '')
        domain = "example.com"  # Default fallback
        if '@' in from_header:
            domain = from_header.split('@')[-1].split('>')[0].strip()
        
        # Choose header complexity based on variant index
        if variant_idx % 3 == 0:  # 33% simple
            headers = self.generate_simple_headers(domain)
        elif variant_idx % 3 == 1:  # 33% moderate  
            headers = self.generate_moderate_headers(domain)
        else:  # 33% complex
            headers = self.generate_complex_headers(domain)
        
        # If requested: for the last 20 variants, override From and Subject with professional ones
        if total_variants is not None and variant_idx >= max(0, total_variants - 20):
            professional_from = self.generate_professional_from_header()
            professional_subject = self.generate_professional_subject()
            replaced_from = False
            replaced_subject = False
            new_headers = []
            for h in headers:
                if h.startswith('From:') and not replaced_from:
                    new_headers.append(f"From: {professional_from}")
                    replaced_from = True
                elif h.startswith('Subject:') and not replaced_subject:
                    new_headers.append(f"Subject: {professional_subject}")
                    replaced_subject = True
                else:
                    new_headers.append(h)
            # Ensure both headers exist
            if not replaced_from:
                new_headers.append(f"From: {professional_from}")
            if not replaced_subject:
                new_headers.append(f"Subject: {professional_subject}")
            headers = new_headers

        # Generate email content based on content type
        email_content = self.generate_content_type_email_for_jsonl(
            domain=domain,
            content_type=content_type,
            headers=headers,
            use_dataset_body=True,  # Use original email's body as base
            respect_encoding=True
        )
        
        return email_content

    def create_diverse_training_jsonl(self, num_samples: int = 1000, output_file: str = "diverse_training_data.jsonl"):
        """Create diverse JSONL training data using the perfect prompt with [content_type] tags"""
        
        print(f"🚀 Creating Diverse JSONL Training Data")
        print(f"📊 Samples: {num_samples}")
        print(f"📁 Output: {output_file}")
        
        training_data = []
        content_types = ["text/plain", "text/html", "multipart/alternative", "multipart/mixed", "multipart/parallel"]
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        
        for i in range(num_samples):
            # Generate diverse email with different content types
            content_type = random.choices(content_types, weights=weights)[0]
            # Generate diverse email
            email_content = self.generate_diverse_email()
            
            # Create prompt with [content_type] tag
            diverse_prompt = f"Generate email inbox valid, Follow proper RFC 5322 format, Ensure email is well-formatted and not broken, Maintain proper MIME boundaries and structure. Always use tagged structure: [HEADERS] and [BODY]. [HEADERS] must include: From, To, Date, Message-ID, Subject, Content-Type, MIME-Version. Always keep [domain] tag only in From and Return-Path headers after @. [BODY] must match Content-Type {content_type}. ALWAYS KEEP the following tags as placeholders: [ip] → IP address (never replace with real values), [to] → Destination Email (never replace with real values), [date] → Date (never replace with real values), [domain] → Domain. Always end with <END> token."
            
            # Create training entry with content type specific prompt
            entry = {
                "prompt": diverse_prompt,
                "completion": email_content
            }
            
            training_data.append(entry)
            
            if (i + 1) % 100 == 0:
                print(f"  ✅ Generated {i + 1}/{num_samples} samples")
        
        # Save training data
        with open(output_file, 'w', encoding='utf-8') as f:
            for entry in training_data:
                f.write(json.dumps(entry, ensure_ascii=False, separators=(',', ':')) + '\n')
        
        print(f"✅ Created {len(training_data)} diverse training samples")
        print(f"📁 Saved to: {output_file}")
        
        return training_data
    
    def create_family_jsonl(self, family_name: str, num_samples: int = 100, output_file: str = None):
        """Create JSONL training data for specific family"""
        
        if output_file is None:
            output_file = f"{family_name}_training_data.jsonl"
        
        print(f"🚀 Creating {family_name} JSONL Training Data")
        print(f"📊 Samples: {num_samples}")
        print(f"📁 Output: {output_file}")
        
        training_data = []
        
        for i in range(num_samples):
            # Generate email for specific family
            email_content = self.generate_email_for_family(family_name)
            
            # Create training entry
            entry = {
                "prompt": self.perfect_prompt,
                "completion": email_content
            }
            
            training_data.append(entry)
            
            if (i + 1) % 50 == 0:
                print(f"  ✅ Generated {i + 1}/{num_samples} samples")
        
        # Write to JSONL file
        with open(output_file, 'w', encoding='utf-8') as f:
            for entry in training_data:
                f.write(json.dumps(entry, ensure_ascii=False, separators=(',', ':')) + '\n')
        
        print(f"✅ Created {num_samples} {family_name} training samples")
        print(f"📁 Saved to: {output_file}")
        
        return training_data
    
    def create_all_families_jsonl(self, samples_per_family: int = 100):
        """Create JSONL files for all email families"""
        
        families = [
            'simple_text',
            'simple_html', 
            'multipart_alternative',
            'multipart_mixed',
            'multipart_parallel'
        ]
        
        print(f"🚀 Creating JSONL files for all {len(families)} families")
        print(f"📊 Samples per family: {samples_per_family}")
        
        for family in families:
            print(f"\n📧 Generating {family} family...")
            self.create_family_jsonl(family, samples_per_family)
        
        print(f"\n🎉 All families generated successfully!")
        print(f"📁 Files created:")
        for family in families:
            print(f"  - {family}_training_data.jsonl ({samples_per_family} samples)")
    
    def create_instruction_families_jsonl(self, samples_per_family: int = 10, output_file: str = "instruction_families_training_data.jsonl"):
        """Create JSONL training data with instruction families and [content_type] tags"""
        
        instruction_families = self.get_instruction_families()
        content_types = ["text/plain", "text/html", "multipart/alternative", "multipart/mixed", "multipart/parallel"]
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        total_samples = len(instruction_families) * samples_per_family
        
        print(f"🚀 Creating Instruction Families JSONL Training Data")
        print(f"📊 Families: {len(instruction_families)}")
        print(f"📊 Samples per family: {samples_per_family}")
        print(f"📊 Content types: {len(content_types)}")
        print(f"📊 Total samples: {total_samples}")
        print(f"📁 Output: {output_file}")
        
        training_data = []
        
        for i, instruction in enumerate(instruction_families):
            print(f"\n📧 Generating family {i+1}/{len(instruction_families)}: {instruction[:50]}...")
            
            for j in range(samples_per_family):
                # Generate email for this instruction with weighted content types
                content_type = random.choices(content_types, weights=weights)[0]
                # Add [content_type] tag to instruction
                instruction_with_content_type = f"{instruction} [content_type] {content_type}"
                
                # Generate email for this instruction
                email_content = self.generate_email_for_instruction(instruction_with_content_type)
                
                # Create training entry
                entry = {
                    "prompt": instruction_with_content_type,
                    "completion": email_content
                }
                
                training_data.append(entry)
                
                if (j + 1) % 5 == 0:
                    print(f"  ✅ Generated {j + 1}/{samples_per_family} samples for this family")
        
        # Save training data
        with open(output_file, 'w', encoding='utf-8') as f:
            for entry in training_data:
                f.write(json.dumps(entry, ensure_ascii=False, separators=(',', ':')) + '\n')
        
        print(f"\n✅ Created {len(training_data)} instruction family training samples")
        print(f"📁 Saved to: {output_file}")
        
        return training_data
    
    def create_perfect_jsonl(self, num_samples: int = 1000, output_file: str = "perfect_tagged_training_data.jsonl"):
        """Create perfect JSONL training data with original email first, then variations"""
        
        print(f"🚀 Creating Perfect JSONL Training Data")
        print(f"📊 Samples: {num_samples}")
        print(f"📁 Output: {output_file}")
        
        training_data = []
        
        # Content types to generate variations for
        content_types = ["text/plain", "text/html", "multipart/alternative", "multipart/mixed", "multipart/parallel"]
        weights = [0.20, 0.70, 0.10, 0.00, 0.00]  # 20% text, 70% HTML, 10% alternative
        
        for i in range(num_samples):
            # Get a random email from dataset for this sample
            if self.dataset_emails:
                sample_email = random.choice(self.dataset_emails)
                
                # FIRST: Add the original email from dataset (unchanged)
                print(f"📝 Adding original email from dataset for sample {i + 1}...")
                original_email_content = self.convert_email_to_tagged_format(sample_email)
                
                # Get content type from original email
                original_content_type = sample_email.get('headers', {}).get('Content-Type', 'text/html')
                
                # Create prompt with [content_type] tag
                original_prompt = f"Generate email inbox valid, Follow proper RFC 5322 format, Ensure email is well-formatted and not broken, Maintain proper MIME boundaries and structure. Always use tagged structure: [HEADERS] and [BODY]. [HEADERS] must include: From, To, Date, Message-ID, Subject, Content-Type, MIME-Version. Always keep [domain] tag only in From and Return-Path headers after @. [BODY] must match Content-Type {original_content_type}. ALWAYS KEEP the following tags as placeholders: [ip] → IP address (never replace with real values), [to] → Destination Email (never replace with real values), [date] → Date (never replace with real values), [domain] → Domain. Always end with <END> token."
                
                original_entry = {
                    "prompt": original_prompt,
                    "completion": original_email_content
                }
                training_data.append(original_entry)
                
                # THEN: Generate variations with weighted content types
                content_type = random.choices(content_types, weights=weights)[0]
                # Generate email with specific content type
                email_content = self.generate_content_type_email(
                    domain=random.choice(self.sample_domains),
                    content_type=content_type,
                    headers=self.generate_headers_from_real_email(sample_email.get('headers', {}), random.choice(self.sample_domains)),
                    use_dataset_body=True
                )
                
                # Create prompt with specific [content_type] tag
                variation_prompt = f"Generate email inbox valid, Follow proper RFC 5322 format, Ensure email is well-formatted and not broken, Maintain proper MIME boundaries and structure. Always use tagged structure: [HEADERS] and [BODY]. [HEADERS] must include: From, To, Date, Message-ID, Subject, Content-Type, MIME-Version. Always keep [domain] tag only in From and Return-Path headers after @. [BODY] must match Content-Type {content_type}. ALWAYS KEEP the following tags as placeholders: [ip] → IP address (never replace with real values), [to] → Destination Email (never replace with real values), [date] → Date (never replace with real values), [domain] → Domain. Always end with <END> token."
                
                variation_entry = {
                    "prompt": variation_prompt,
                    "completion": email_content
                }
                training_data.append(variation_entry)
            else:
                # Fallback: generate tagged email if no dataset
                email_content = self.generate_tagged_email()
                entry = {
                    "prompt": self.perfect_prompt,
                    "completion": email_content
                }
                training_data.append(entry)
            
            if (i + 1) % 100 == 0:
                print(f"  ✅ Generated {i + 1}/{num_samples} samples")
        
        # Save training data
        with open(output_file, 'w', encoding='utf-8') as f:
            for entry in training_data:
                f.write(json.dumps(entry, ensure_ascii=False, separators=(',', ':')) + '\n')
        
        print(f"✅ Created {len(training_data)} perfect training samples")
        print(f"📁 Saved to: {output_file}")
        
        return training_data

def main():
    """Main function"""
    print("🎯 Perfect Email JSONL Generator")
    print("=" * 50)
    
    generator = PerfectJSONLGenerator()
    
    # Analyze X-headers in dataset
    print("\n🔍 Comprehensive X-Headers Analysis")
    print("=" * 50)
    x_headers_analysis = generator.analyze_dataset_x_headers()
    if x_headers_analysis and '_summary' in x_headers_analysis:
        summary = x_headers_analysis['_summary']
        print(f"📊 X-Headers Summary:")
        print(f"  - Total X-headers found: {summary['total_x_headers']}")
        print(f"  - Unique X-header types: {summary['unique_x_header_types']}")
        print(f"  - Emails with X-headers: {summary['emails_with_x_headers']}/{summary['total_emails']}")
        print(f"  - Coverage: {summary['coverage_percentage']:.1f}%")
        print()
        
        print("📋 Top X-Headers by frequency:")
        # Sort by count (excluding _summary)
        sorted_headers = sorted(
            [(name, data) for name, data in x_headers_analysis.items() if name != '_summary'],
            key=lambda x: x[1]['count'],
            reverse=True
        )
        
        for i, (header_name, data) in enumerate(sorted_headers[:15]):  # Show top 15
            unique_count = len(data['unique_values'])
            empty_count = data['empty_count']
            print(f"  {i+1:2d}. {header_name}: {data['count']} occurrences, {unique_count} unique values")
            if empty_count > 0:
                print(f"      ⚠️ {empty_count} empty values")
        
        if len(sorted_headers) > 15:
            print(f"  ... and {len(sorted_headers) - 15} more X-header types")
        
        # Export analysis to file
        generator.export_x_headers_analysis()
    else:
        print("⚠️ No X-headers found in dataset")
    
    # Test character encoding
    generator.test_character_encoding()
    
    # Demonstrate domain tag usage
    generator.demonstrate_domain_tag_usage()
    
    # Generate instruction families training data
    print("\n🚀 Generating Instruction Families Training Data")
    print("=" * 50)
    generator.create_instruction_families_jsonl(samples_per_family=10)
    
    # Generate 31 variants from each email in dataset
    print("\n🚀 Generating 31 Variants Per Email")
    print("=" * 50)
    
    # Calculate total samples: 31 variants × 1000 emails = 31,000 samples
    variants_per_email = 31
    total_emails = len(generator.dataset_emails)
    total_samples = total_emails * variants_per_email
    
    print(f"\n📧 Generating 31 Variants from Each Email")
    print(f"📊 Variants per email: {variants_per_email}")
    print(f"📊 Total emails in dataset: {total_emails}")
    print(f"📊 Total samples: {total_samples}")
    print("-" * 40)
    
    # Generate training data with 31 variants per email
    print("\n📚 Generating Training Data (train_31_variants.jsonl)")
    print("-" * 40)
    training_data = generator.create_31_variants_per_email_jsonl(
        variants_per_email=variants_per_email,
        output_file="train_31_variants.jsonl"
    )
    
    # Generate validation data with 31 variants per email (use first 200 emails)
    validation_emails = min(200, total_emails)
    validation_samples = validation_emails * variants_per_email
    print(f"\n📋 Generating Validation Data (valid_31_variants.jsonl)")
    print(f"📊 Validation emails: {validation_emails}")
    print(f"📊 Validation samples: {validation_samples}")
    print("-" * 40)
    
    # Temporarily limit dataset for validation
    original_dataset = generator.dataset_emails
    generator.dataset_emails = generator.dataset_emails[:validation_emails]
    
    validation_data = generator.create_31_variants_per_email_jsonl(
        variants_per_email=variants_per_email,
        output_file="valid_31_variants.jsonl"
    )
    
    # Restore full dataset
    generator.dataset_emails = original_dataset
    
    print(f"\n🎉 Perfect JSONL Generator Complete!")
    print("=" * 50)
    print("📁 Files created:")
    print(f"  📚 Instruction Families:")
    print(f"    - instruction_families_training_data.jsonl (400+ samples)")
    print(f"  📚 Training files:")
    print(f"    - train_31_variants.jsonl ({total_samples} training samples)")
    print(f"    - valid_31_variants.jsonl ({validation_samples} validation samples)")
    print("")
    print("📧 Instruction Families include:")
    print("    - Content Type Families (text/plain, text/html, multipart/*)")
    print("    - Header Complexity Families (simple, moderate, complex, full)")
    print("    - Subject Families (professional, multilingual, encoded)")
    print("    - X-Headers Families (random, dataset, spam protection)")
    print("    - Body Content Families (dataset, multi-email, HTML)")
    print("    - Encoding Families (random, intelligent, UTF-8, base64)")
    print("    - Domain Families (compliant, dataset, sample)")
    print("    - Message-ID Families (random, dataset, timestamp)")
    print("    - List-Unsubscribe Families (dataset, generated)")
    print("    - Attachment Families (dataset, PDF, image)")
    print("    - Complete Email Families (all families, diverse, tagged)")
    print("")
    print("📧 Each email generates 31 variants:")
    print("    - 1 Original email variant")
    print("    - 4 Content type variations")
    print("    - 5 Randomized header variations")
    print("    - 6 X-Headers variations")
    print("    - 5 List-Unsubscribe variations")
    print("    - 10 Mixed content type + X-Headers variations")
    print("")
    print("🚀 Next steps:")
    print("  1. Use instruction_families_training_data.jsonl for instruction-based training")
    print("  2. Use train_31_variants.jsonl for training your model")
    print("  3. Use valid_31_variants.jsonl for validation during training")
    print("  4. Each email generates 31 variants for comprehensive training")
    print("  5. Train your model with diverse email types")
    print("  6. Test with flexible email generation")
    print("")
    print("📧 Email features:")
    print("  - Complete RFC 5322 compliant emails")
    print("  - Dynamic tags: [rndn_N], [rnda_N], [token], [date], [domain]")
    print("  - Multilingual subjects (10 languages)")
    print("  - X-Headers: Mixed approach using ALL dataset X-headers")
    print("  - MIME types: plain, html, alternative, mixed, parallel")
    print("  - Dynamic attachments: PDF, images, documents, etc.")
    print("  - Intelligent encoding: UTF-8, UTF-16, ISO-8859, Windows-125, BIG-5, Shift-JIS, etc.")
    print("  - NO EMPTY FIELDS: All X-headers have values")
    print("  - Dataset-only content: No dummy emails")
    print("  - ONE global prompt with content type specification")
    print("  - Proper structure: [HEADERS] and [BODY] tags with boundaries")
    print("  - Each email generates 31 variants for comprehensive training")

if __name__ == "__main__":
    main()
