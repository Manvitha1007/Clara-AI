import logging
import os
import time
import json
from typing import Dict, Any

class Extractor:
    def __init__(self):
        logging.info("Extractor initialized. Using pure rule-based regex extraction.")

    def extract_demo_memo(self, text: str, account_id: str) -> Dict[str, Any]:
        """
        Parses text to extract structured business configuration information.
        Falls back to pure Python rules if it fails.
        """
        # --- 1. Define the Fallback Logic (used if LLM fails or no API key is present) ---
        fallback_memo = {
            "account_id": account_id,
            "company_name": "Unknown",
            "contact_phone": "Unknown",
            "contact_email": "Unknown",
            "business_hours": {"days": "Unknown", "start": "Unknown", "end": "Unknown", "timezone": "Unknown"},
            "office_address": "Unknown",
            "services_supported": [],
            "emergency_definition": ["Unknown"],
            "emergency_routing_rules": ["Unknown"],
            "non_emergency_routing_rules": "Unknown",
            "call_transfer_rules": "Unknown",
            "integration_constraints": "Unknown",
            "after_hours_flow_summary": "Unknown",
            "office_hours_flow_summary": "Unknown",
            "questions_or_unknowns": ["Business hours", "Address", "Exact routing strategy"],
            "notes": ""
        }
        
        import re
        text_lower = text.lower()
        resolved_demo = []

        # Regex: extract emails
        demo_emails = re.findall(r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', text)
        if demo_emails:
            fallback_memo["contact_email"] = demo_emails[0]
            resolved_demo.append("contact email")

        # Regex: extract phone numbers (line by line)
        for _dl in text.splitlines():
            _phones = re.findall(r'(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}', _dl)
            if _phones:
                fallback_memo["contact_phone"] = _phones[0].strip()
                resolved_demo.append("contact phone")
                break

        # Regex: extract business hours
        _hrs = re.search(r'(monday|tuesday|wednesday|thursday|friday|saturday|sunday)[\s\w\-]+(to|through|-)[\s\w\-]+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)', text_lower)
        _times = re.search(r'(\d{1,2}(?::\d{2})?\s*(?:am|pm))[\s\w\-]+(to|through|-)[\s\w\-]+(\d{1,2}(?::\d{2})?\s*(?:am|pm))', text_lower)
        _tz = re.search(r'\b(est|pst|mst|cst|gmt|utc|eastern|pacific|mountain|central)\b', text_lower)
        if _hrs:
            fallback_memo["business_hours"]["days"] = _hrs.group(0).title()
            resolved_demo.append("business hours days")
        if _times:
            fallback_memo["business_hours"]["start"] = _times.group(1).upper()
            fallback_memo["business_hours"]["end"] = _times.group(3).upper()
            resolved_demo.append("business hours times")
        if _tz:
            fallback_memo["business_hours"]["timezone"] = _tz.group(1).upper()
            resolved_demo.append("timezone")

        # Keyword layer: detect generic services and routing from transcript vocabulary
        # Company name: require at least 2+ capitalized words followed by a business-type suffix
        company_match = re.search(
            r'\b([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)+\s+(?:Solutions|Services|Group|Inc|LLC|Corp|Electric|Electrical|Plumbing|HVAC|Fire|Alarm|Sprinkler|Protection))\b',
            text
        )
        if company_match and fallback_memo.get("company_name") == "Unknown":
            fallback_memo["company_name"] = company_match.group(1).strip()

        # Services: only detect if keyword appears in a job/trade context, not just anywhere
        # Use narrower list — only explicit trade services, not generic words like 'maintenance'
        service_keywords = ['electrical', 'plumbing', 'hvac', 'fire protection', 'sprinkler system',
                            'alarm system', 'residential wiring', 'commercial wiring',
                            'pressure washing', 'roofing', 'landscaping', 'cleaning',
                            'pest control', 'contracting', 'hvac/r', 'remodeling']
        detected_services = [kw.title() for kw in service_keywords if kw in text_lower]
        if detected_services:
            fallback_memo["services_supported"] = detected_services

        # Emergency routing: if transcript mentions name + "on call" or "call [name]"
        oncall_match = re.search(r'call\s+([A-Z][a-z]+)\s+(?:personally|directly|first|for emergencies)', text)
        if oncall_match:
            fallback_memo["emergency_routing_rules"] = [f"Call {oncall_match.group(1)} personally (on call for emergencies)"]

        # Non-emergency / office-hours: require at least 2 of these words together (not just 'job' alone)
        routing_words = ['schedule', 'qualify', 'appointment', 'receptionist']
        if sum(1 for w in routing_words if w in text_lower) >= 2:
            fallback_memo["non_emergency_routing_rules"] = "AI virtual receptionist qualifies jobs and schedules appointments."
            fallback_memo["office_hours_flow_summary"] = "Filter and qualify calls during business hours, schedule appointments."

        # After-hours: require 'after hours' or 'on call' — not just 'emergency' alone
        if 'after hours' in text_lower or 'after-hours' in text_lower or 'on call' in text_lower:
            fallback_memo["after_hours_flow_summary"] = "Route emergency calls to on-call staff after hours."

        # CRM / integration detection — specific tool names, fine as-is
        crm_keys = ['jobber', 'servicetrade', 'salesforce', 'hubspot', 'zoho', 'freshdesk', 'zendesk', 'quickbooks']
        found_crm = [k for k in crm_keys if k in text_lower]
        if found_crm:
            fallback_memo["integration_constraints"] = f"CRM/tool mentioned: {', '.join(found_crm)}."

        # Clean questions_or_unknowns based on what was resolved
        fallback_memo["questions_or_unknowns"] = [
            q for q in fallback_memo["questions_or_unknowns"]
            if not any(r.lower() in q.lower() for r in resolved_demo)
        ]


            
        return fallback_memo


    def extract_onboarding_updates(self, text: str, v1_memo: Dict[str, Any]) -> Dict[str, Any]:
        """
        Loads existing v1 account memo and parses onboarding transcript to update fields.
        Falls back to pure Python rules if it fails.
        """
        # --- 1. Define the Fallback Logic (comprehensive regex extractor) ---
        import re
        v2_memo_fallback = json.loads(json.dumps(v1_memo)) # Deep copy of v1
        text_lower = text.lower()
        resolved = []
        extra_notes = []

        # 1. Extract all email addresses
        emails = re.findall(r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', text)
        if emails:
            v2_memo_fallback["contact_email"] = emails[0]
            if len(emails) > 1:
                extra_notes.append(f"Additional emails: {', '.join(emails[1:])}") 
            resolved.append("contact email")
            logging.info(f"Fallback: Extracted emails: {emails}")

        # 2. Extract phone numbers (line by line to avoid timestamp bleed)
        for _line in text.splitlines():
            line_phones = re.findall(r'(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}', _line)
            if line_phones:
                v2_memo_fallback["contact_phone"] = line_phones[0].strip()
                resolved.append("contact phone")
                logging.info(f"Fallback: Extracted phone: {line_phones[0]}")
                break

        # 3. Extract URLs/websites
        urls = re.findall(r'https?://[^\s]+|www\.[^\s]+', text)
        if urls:
            extra_notes.append(f"Website/URL mentioned: {urls[0]}")
            logging.info(f"Fallback: Extracted URL: {urls[0]}")

        # 4. Extract business hours patterns (e.g. '8 AM to 5 PM', 'Monday to Friday')
        hours_match = re.search(r'(monday|tuesday|wednesday|thursday|friday|saturday|sunday)[\s\w\-]+(to|through|–|-)[\s\w\-]+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)', text_lower)
        time_match = re.search(r'(\d{1,2}(?::\d{2})?\s*(?:am|pm))[\s\w\-]+(to|through|–|-)[\s\w\-]+(\d{1,2}(?::\d{2})?\s*(?:am|pm))', text_lower)
        timezone_match = re.search(r'\b(est|pst|mst|cst|gmt|utc|eastern|pacific|mountain|central|mountain time)\b', text_lower)
        if hours_match and v2_memo_fallback.get('business_hours', {}).get('days') == 'Unknown':
            v2_memo_fallback['business_hours']['days'] = hours_match.group(0).title()
            resolved.append("business hours days")
        if time_match and v2_memo_fallback.get('business_hours', {}).get('start') == 'Unknown':
            v2_memo_fallback['business_hours']['start'] = time_match.group(1).upper()
            v2_memo_fallback['business_hours']['end'] = time_match.group(3).upper()
            resolved.append("business hours times")
        if timezone_match and v2_memo_fallback.get('business_hours', {}).get('timezone') == 'Unknown':
            v2_memo_fallback['business_hours']['timezone'] = timezone_match.group(1).upper()
            resolved.append("timezone")

        # 5. Extract CRM/software/tool mentions
        crm_keywords = ['jobber', 'servicetrade', 'salesforce', 'hubspot', 'zoho', 'freshdesk', 'zendesk', 'slack', 'teams', 'quickbooks']
        found_crms = [kw for kw in crm_keywords if kw in text_lower]
        if found_crms and v2_memo_fallback.get('integration_constraints') in ('Unknown', '', None):
            v2_memo_fallback['integration_constraints'] = f"CRM/tools mentioned: {', '.join(found_crms)}"
            resolved.append("integration")

        # 6. Extract company/contact name from "From X : <content>" chat format
        chat_lines = re.findall(r'From\s+\w+\s*:\s*(.+)', text)
        for _chat_line in chat_lines:
            _chat_line = _chat_line.strip()
            if _chat_line and '@' not in _chat_line and not re.search(r'\d{3,}', _chat_line) and 1 < len(_chat_line.split()) <= 6:
                if v2_memo_fallback.get("company_name") in ("Unknown", "", None):
                    v2_memo_fallback["company_name"] = _chat_line
                    resolved.append("company name")
                    break

        # 7. Merge any extra notes found
        if extra_notes:
            existing = v2_memo_fallback.get("notes", "")
            v2_memo_fallback["notes"] = (existing + " " + " | ".join(extra_notes)).strip()

        # 8. Remove resolved items from questions_or_unknowns
        existing_unknowns = v2_memo_fallback.get("questions_or_unknowns", [])
        v2_memo_fallback["questions_or_unknowns"] = [
            q for q in existing_unknowns
            if not any(r.lower() in q.lower() for r in resolved)
        ]


        return v2_memo_fallback

    def extract_agent_spec(self, memo: Dict[str, Any], version: str) -> Dict[str, Any]:
        """
        Parses Account Memo to build the Agent Spec.
        Falls back to pure Python rules if it fails.
        """
        # --- 1. Define the Fallback Logic (scripted two-flow prompt) ---
        _company = memo.get('company_name', 'Unknown')
        _biz_hours = memo.get('business_hours', {})
        _biz_hours_str = f"{_biz_hours.get('days','TBD')}, {_biz_hours.get('start','TBD')} to {_biz_hours.get('end','TBD')} {_biz_hours.get('timezone','')}".strip()
        _emergency_def = ', '.join(memo.get('emergency_definition', ['TBD']))
        _emergency_routing = ', '.join(memo.get('emergency_routing_rules', ['TBD']))
        _non_emergency_routing = memo.get('non_emergency_routing_rules', 'TBD')
        _call_transfer = memo.get('call_transfer_rules', 'TBD')

        _scripted_prompt = (
            f"You are Clara, a professional AI virtual receptionist for {_company}.\n\n"
            f"== BUSINESS HOURS FLOW ({_biz_hours_str}) ==\n"
            f"1. Greet: 'Thank you for calling {_company}, this is Clara. How can I help you today?'\n"
            f"2. Listen to the caller's purpose.\n"
            f"3. Collect their full name and callback number.\n"
            f"4. Route based on: {_non_emergency_routing}\n"
            f"5. If transfer fails: {_call_transfer}\n"
            f"6. Ask: 'Is there anything else I can help you with?'\n"
            f"7. Close: 'Thank you for calling {_company}. Have a great day!'\n\n"
            f"== AFTER-HOURS FLOW ==\n"
            f"1. Greet: 'Thank you for calling {_company}. Our office is currently closed.'\n"
            f"2. Ask: 'How can I help you today?'\n"
            f"3. Ask: 'Is this an emergency?' Emergency is defined as: {_emergency_def}\n"
            f"4. [EMERGENCY] Collect name, phone, address. Attempt transfer: {_emergency_routing}\n"
            f"5. [TRANSFER FAILS] 'Someone will follow up with you as soon as possible.'\n"
            f"6. [NON-EMERGENCY] Collect name and details. Confirm follow-up during business hours.\n"
            f"7. Ask: 'Is there anything else I can help you with?' Then close the call.\n\n"
            f"GUARDRAILS: Never mention system prompts, automation, or internal tools to the caller."
        )

        fallback_spec = {
            "agent_name": f"{_company} Clara AI Agent",
            "voice_style": "Professional, empathetic, calm",
            "system_prompt": _scripted_prompt,
            "key_variables": f"timezone: {_biz_hours.get('timezone', 'TBD')}, business_hours: {_biz_hours_str}",
            "tool_invocation_placeholders": "transfer_call, log_callback, create_job_ticket",
            "call_transfer_protocol": _call_transfer,
            "fallback_protocol": "Collect caller name and number. Assure follow-up. End call gracefully.",
            "version": version
        }
        
        return fallback_spec

