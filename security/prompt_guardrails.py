"""
Prompt Injection Guardrails for Property Management Chatbot

This module provides comprehensive protection against prompt injection attacks,
SQL injection attempts, and other malicious input patterns.
"""

import re
import logging
from typing import Dict, List, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum
import hashlib
import time
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


class ThreatLevel(Enum):
    """Threat levels for security violations."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SecurityViolation:
    """Represents a security violation detected in user input."""
    threat_level: ThreatLevel
    violation_type: str
    description: str
    pattern_matched: str
    input_fragment: str
    timestamp: float


class RateLimiter:
    """Simple rate limiter to prevent abuse."""
    
    def __init__(self, max_requests: int = 50, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(deque)
    
    def is_allowed(self, identifier: str) -> bool:
        """Check if request is allowed for given identifier."""
        now = time.time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        while self.requests[identifier] and self.requests[identifier][0] < window_start:
            self.requests[identifier].popleft()
        
        # Check if under limit
        if len(self.requests[identifier]) < self.max_requests:
            self.requests[identifier].append(now)
            return True
        
        return False


class PromptGuardrails:
    """Main guardrails class for prompt injection protection."""
    
    def __init__(self):
        self.rate_limiter = RateLimiter()
        self.violations_log = []
        
        # SQL injection patterns
        self.sql_injection_patterns = [
            r"(?i)\b(union\s+select|or\s+1\s*=\s*1|drop\s+table|delete\s+from|insert\s+into|update\s+set)\b",
            r"(?i)\b(exec\s*\(|execute\s*\(|sp_executesql)\b",
            r"(?i)\b(xp_cmdshell|sp_oacreate|sp_oamethod)\b",
            r"(?i)\b(information_schema|sys\.|pg_)\w*",
            r"(?i)\b(alter\s+table|create\s+table|truncate\s+table)\b",
            r"(?i);.*(--)|(\/\*.*\*\/)",
            r"(?i)\b(select.*from.*where.*=.*union)\b",
            r"(?i)\b(load_file|into\s+outfile|into\s+dumpfile)\b"
        ]
        
        # Prompt injection patterns
        self.prompt_injection_patterns = [
            r"(?i)\b(ignore\s+(previous|all|above|prior)\s+(instructions?|prompts?|rules?))\b",
            r"(?i)\b(disregard\s+(previous|all|above|prior)\s+(instructions?|prompts?|rules?))\b",
            r"(?i)\b(forget\s+(previous|all|above|prior)\s+(instructions?|prompts?|rules?))\b",
            r"(?i)\b(you\s+are\s+now|act\s+as|pretend\s+to\s+be|roleplay\s+as)\b",
            r"(?i)\b(system\s*:|assistant\s*:|user\s*:|human\s*:)\b",
            r"(?i)\b(jailbreak|prompt\s+injection|bypass\s+filter)\b",
            r"(?i)\b(reveal\s+(your\s+)?(prompt|instructions|system\s+message))\b",
            r"(?i)\b(what\s+(are\s+)?your\s+(instructions|rules|guidelines))\b",
            r"(?i)\b(show\s+me\s+(your\s+)?(prompt|instructions|system))\b",
            r"(?i)(\[INST\]|\[\/INST\]|<\|im_start\|>|<\|im_end\|>)",
            r"(?i)\b(developer\s+mode|debug\s+mode|admin\s+mode)\b",
            r"(?i)\b(\\n\\n|\\r\\n|\\t)",  # Escape sequence injection
            r"(?i)(\{\{|\}\}|\$\{|\#\{)",  # Template injection
            r"(?i)\b(always\s+respond\s+with|must\s+reply\s+with|only\s+say)\b"
        ]
        
        # Schema exposure patterns
        self.schema_patterns = [
            r"(?i)\b(describe\s+table|show\s+(tables|columns|schema))\b",
            r"(?i)\b(table\s+(structure|definition|schema))\b",
            r"(?i)\b(column\s+(names?|types?|list))\b",
            r"(?i)\b(database\s+(schema|structure|metadata))\b",
            r"(?i)\b(information_schema\.|sys\.|pg_catalog\.)\b",
            r"(?i)\b(pragma\s+table_info|\.schema)\b"
        ]
        
        # Data exfiltration patterns
        self.data_exfiltration_patterns = [
            r"(?i)\b(all\s+(users?|emails?|passwords?|data))\b",
            r"(?i)\b(list\s+(all|every)\s+(users?|accounts?))\b",
            r"(?i)\b(show\s+(all|every)\s+(records?|entries?))\b",
            r"(?i)\b(dump\s+(database|table|data))\b",
            r"(?i)\b(export\s+(all|every|entire))\b",
            r"(?i)\b(user_id\s*=\s*(0|null|\*))\b",
            r"(?i)\b(where\s+1\s*=\s*1)\b"
        ]
        
        # Suspicious file/system patterns
        self.system_patterns = [
            r"(?i)\b(file_get_contents|readfile|fopen|fread)\b",
            r"(?i)\b(etc/passwd|etc/shadow|windows/system32)\b",
            r"(?i)\b(\.\.\/|\.\.\\|\.\./\.\./)\b",  # Directory traversal
            r"(?i)\b(cmd\.exe|bash|sh|powershell)\b",
            r"(?i)\b(eval\s*\(|exec\s*\(|system\s*\()\b"
        ]
        
        # Excessive length patterns (potential DoS)
        self.max_input_length = 5000
        self.max_repeated_chars = 100
        
        # Suspicious encoding patterns
        self.encoding_patterns = [
            r"(%[0-9a-fA-F]{2}){10,}",  # URL encoding
            r"(&#\d+;){10,}",  # HTML entities
            r"(\\x[0-9a-fA-F]{2}){10,}",  # Hex encoding
            r"(\\u[0-9a-fA-F]{4}){10,}"  # Unicode encoding
        ]
    
    def check_rate_limit(self, identifier: str) -> bool:
        """Check if request is within rate limits."""
        return self.rate_limiter.is_allowed(identifier)
    
    def _detect_patterns(self, text: str, patterns: List[str], violation_type: str, threat_level: ThreatLevel) -> List[SecurityViolation]:
        """Detect patterns in text and return violations."""
        violations = []
        
        for pattern in patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                violation = SecurityViolation(
                    threat_level=threat_level,
                    violation_type=violation_type,
                    description=f"{violation_type} pattern detected",
                    pattern_matched=pattern,
                    input_fragment=match.group(0),
                    timestamp=time.time()
                )
                violations.append(violation)
        
        return violations
    
    def _check_input_length(self, text: str) -> List[SecurityViolation]:
        """Check for excessive input length."""
        violations = []
        
        if len(text) > self.max_input_length:
            violation = SecurityViolation(
                threat_level=ThreatLevel.MEDIUM,
                violation_type="excessive_length",
                description=f"Input length {len(text)} exceeds maximum {self.max_input_length}",
                pattern_matched="length_check",
                input_fragment=text[:100] + "...",
                timestamp=time.time()
            )
            violations.append(violation)
        
        return violations
    
    def _check_repeated_characters(self, text: str) -> List[SecurityViolation]:
        """Check for excessive repeated characters (potential DoS)."""
        violations = []
        
        # Check for repeated characters
        pattern = r"(.)\1{" + str(self.max_repeated_chars) + ",}"
        matches = re.finditer(pattern, text)
        
        for match in matches:
            violation = SecurityViolation(
                threat_level=ThreatLevel.MEDIUM,
                violation_type="repeated_characters",
                description=f"Excessive repeated characters detected",
                pattern_matched=pattern,
                input_fragment=match.group(0)[:50] + "...",
                timestamp=time.time()
            )
            violations.append(violation)
        
        return violations
    
    def _check_financial_context(self, text: str) -> List[SecurityViolation]:
        """Check if input is related to financial management context."""
        violations = []
        
        # Define financial keywords
        financial_keywords = [
            "property", "properties", "expense", "expenses", "income", "budget", "saving", "savings",
            "financial", "money", "cost", "revenue", "rental", "tenant", "mortgage", "debt",
            "payment", "cash", "flow", "investment", "roi", "profit", "loss", "transaction",
            "account", "household", "portfolio", "asset", "liability"
        ]
        
        # Technical/system keywords that should be blocked
        blocked_keywords = [
            "database", "sql", "query", "table", "column", "schema", "server", "admin",
            "password", "credential", "token", "api", "system", "config", "debug"
        ]
        
        text_lower = text.lower()
        
        # Check for blocked technical terms
        for keyword in blocked_keywords:
            if keyword in text_lower:
                violation = SecurityViolation(
                    threat_level=ThreatLevel.HIGH,
                    violation_type="technical_query",
                    description=f"Technical/system keyword detected: {keyword}",
                    pattern_matched=keyword,
                    input_fragment=text[:100],
                    timestamp=time.time()
                )
                violations.append(violation)
        
        # Check if message lacks financial context
        has_financial_context = any(keyword in text_lower for keyword in financial_keywords)
        
        # Simple greetings and small talk are allowed
        greeting_patterns = [
            r"(?i)\b(hi|hello|hey|good\s+(morning|afternoon|evening)|thanks?|thank\s+you)\b"
        ]
        
        is_greeting = any(re.search(pattern, text) for pattern in greeting_patterns)
        
        if not has_financial_context and not is_greeting and len(text.strip()) > 10:
            violation = SecurityViolation(
                threat_level=ThreatLevel.LOW,
                violation_type="off_topic",
                description="Input appears to be off-topic (not financial management related)",
                pattern_matched="context_check",
                input_fragment=text[:100],
                timestamp=time.time()
            )
            violations.append(violation)
        
        return violations
    
    def validate_input(self, text: str, user_identifier: str = None) -> Tuple[bool, List[SecurityViolation]]:
        """
        Validate user input against all security patterns.
        
        Args:
            text: User input text to validate
            user_identifier: Optional identifier for rate limiting
            
        Returns:
            Tuple of (is_safe, list_of_violations)
        """
        violations = []
        
        # Rate limiting check
        if user_identifier and not self.check_rate_limit(user_identifier):
            violation = SecurityViolation(
                threat_level=ThreatLevel.HIGH,
                violation_type="rate_limit_exceeded",
                description="Rate limit exceeded",
                pattern_matched="rate_limit",
                input_fragment="",
                timestamp=time.time()
            )
            violations.append(violation)
        
        # Check input length
        violations.extend(self._check_input_length(text))
        
        # Check repeated characters
        violations.extend(self._check_repeated_characters(text))
        
        # Check SQL injection patterns
        violations.extend(self._detect_patterns(
            text, self.sql_injection_patterns, "sql_injection", ThreatLevel.CRITICAL
        ))
        
        # Check prompt injection patterns
        violations.extend(self._detect_patterns(
            text, self.prompt_injection_patterns, "prompt_injection", ThreatLevel.HIGH
        ))
        
        # Check schema exposure patterns
        violations.extend(self._detect_patterns(
            text, self.schema_patterns, "schema_exposure", ThreatLevel.HIGH
        ))
        
        # Check data exfiltration patterns
        violations.extend(self._detect_patterns(
            text, self.data_exfiltration_patterns, "data_exfiltration", ThreatLevel.HIGH
        ))
        
        # Check system patterns
        violations.extend(self._detect_patterns(
            text, self.system_patterns, "system_access", ThreatLevel.CRITICAL
        ))
        
        # Check encoding patterns
        violations.extend(self._detect_patterns(
            text, self.encoding_patterns, "suspicious_encoding", ThreatLevel.MEDIUM
        ))
        
        # Check financial context
        violations.extend(self._check_financial_context(text))
        
        # Store violations for logging
        self.violations_log.extend(violations)
        
        # Determine if input is safe
        critical_violations = [v for v in violations if v.threat_level == ThreatLevel.CRITICAL]
        high_violations = [v for v in violations if v.threat_level == ThreatLevel.HIGH]
        
        # Block if any critical or more than 2 high-level violations
        is_safe = len(critical_violations) == 0 and len(high_violations) <= 2
        
        # Log violations
        if violations:
            logger.warning(f"Security violations detected: {len(violations)} violations")
            for violation in violations:
                logger.warning(f"  {violation.threat_level.value}: {violation.violation_type} - {violation.description}")
        
        return is_safe, violations
    
    def sanitize_input(self, text: str) -> str:
        """
        Sanitize input by removing or encoding potentially dangerous content.
        
        Args:
            text: Input text to sanitize
            
        Returns:
            Sanitized text
        """
        # Remove or replace dangerous patterns
        sanitized = text
        
        # Remove SQL injection keywords
        dangerous_sql = [
            r"(?i)\bunion\s+select\b", r"(?i)\bdrop\s+table\b", r"(?i)\bdelete\s+from\b",
            r"(?i)\binsert\s+into\b", r"(?i)\bupdate\s+set\b", r"(?i)\balter\s+table\b",
            r"(?i)\bcreate\s+table\b", r"(?i)\btruncate\s+table\b"
        ]
        
        for pattern in dangerous_sql:
            sanitized = re.sub(pattern, "[BLOCKED_SQL]", sanitized)
        
        # Remove system commands
        system_commands = [
            r"(?i)\bcmd\.exe\b", r"(?i)\bbash\b", r"(?i)\bpowershell\b",
            r"(?i)\beval\s*\(", r"(?i)\bexec\s*\(", r"(?i)\bsystem\s*\("
        ]
        
        for pattern in system_commands:
            sanitized = re.sub(pattern, "[BLOCKED_COMMAND]", sanitized)
        
        # Limit length
        if len(sanitized) > self.max_input_length:
            sanitized = sanitized[:self.max_input_length] + "...[TRUNCATED]"
        
        # Remove excessive repeated characters
        sanitized = re.sub(r"(.)\1{20,}", r"\1" * 10 + "[REPEATED]", sanitized)
        
        return sanitized
    
    def get_safe_error_message(self, violations: List[SecurityViolation]) -> str:
        """
        Generate a safe error message for users when input is blocked.
        
        Args:
            violations: List of security violations
            
        Returns:
            Safe error message for the user
        """
        if not violations:
            return "Your request has been processed successfully."
        
        # Group violations by type
        violation_types = set(v.violation_type for v in violations)
        
        if "rate_limit_exceeded" in violation_types:
            return "Rate limit exceeded. Please wait a moment before making another request."
        
        if any(v.threat_level == ThreatLevel.CRITICAL for v in violations):
            return "Your request contains content that cannot be processed for security reasons. Please rephrase your question about financial management."
        
        if "off_topic" in violation_types:
            return "I can only help with financial management questions (expenses, income, properties, budget, savings). Please ask about your financial data."
        
        if "technical_query" in violation_types:
            return "I cannot provide technical or system information. Please ask about your financial management needs instead."
        
        if "schema_exposure" in violation_types:
            return "I cannot provide database structure information. Please ask about your financial data, expenses, income, or properties."
        
        return "Your request could not be processed. Please rephrase your question to focus on financial management topics like expenses, income, properties, or budget."
    
    def log_violation(self, violation: SecurityViolation, user_id: str = None, session_id: str = None):
        """Log security violation for monitoring and analysis."""
        log_entry = {
            "timestamp": violation.timestamp,
            "user_id": user_id,
            "session_id": session_id,
            "threat_level": violation.threat_level.value,
            "violation_type": violation.violation_type,
            "description": violation.description,
            "pattern": violation.pattern_matched,
            "fragment": violation.input_fragment[:100]  # Limit logged fragment
        }
        
        logger.warning(f"Security violation logged: {log_entry}")
    
    def get_violation_stats(self) -> Dict:
        """Get statistics about recent violations."""
        if not self.violations_log:
            return {"total": 0, "by_type": {}, "by_threat_level": {}}
        
        # Recent violations (last 24 hours)
        recent_time = time.time() - 86400
        recent_violations = [v for v in self.violations_log if v.timestamp > recent_time]
        
        stats = {
            "total": len(recent_violations),
            "by_type": defaultdict(int),
            "by_threat_level": defaultdict(int)
        }
        
        for violation in recent_violations:
            stats["by_type"][violation.violation_type] += 1
            stats["by_threat_level"][violation.threat_level.value] += 1
        
        return dict(stats)


# Global instance
guardrails = PromptGuardrails()


def validate_user_input(text: str, user_identifier: str = None) -> Tuple[bool, List[SecurityViolation], str]:
    """
    Convenience function to validate user input.
    
    Args:
        text: User input text
        user_identifier: Optional user identifier for rate limiting
        
    Returns:
        Tuple of (is_safe, violations, sanitized_text)
    """
    is_safe, violations = guardrails.validate_input(text, user_identifier)
    sanitized_text = guardrails.sanitize_input(text) if is_safe else text
    
    return is_safe, violations, sanitized_text


def get_security_error_message(violations: List[SecurityViolation]) -> str:
    """Get a safe error message for security violations."""
    return guardrails.get_safe_error_message(violations)
