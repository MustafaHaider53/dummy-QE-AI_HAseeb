"""
Response filtering module to prevent data leakage and sanitize AI outputs.

This module ensures that AI responses don't accidentally expose sensitive information
or contain harmful content.
"""

import re
import logging
from typing import List, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class FilterResult:
    """Result of response filtering."""
    filtered_content: str
    violations_found: List[str]
    is_safe: bool


class ResponseFilter:
    """Filter AI responses to prevent data leakage and ensure safety."""
    
    def __init__(self):
        # Patterns that should be removed or replaced
        self.sensitive_patterns = [
            # Database connection strings
            r"(?i)(postgresql://|mysql://|mongodb://).+",
            r"(?i)(host\s*=\s*['\"]?[^'\"\s]+|port\s*=\s*\d+|password\s*=\s*['\"]?[^'\"\s]+)",
            
            # API keys and tokens
            r"(?i)(api[_-]?key|secret[_-]?key|token|bearer)\s*[=:]\s*['\"]?[a-zA-Z0-9_\-]{20,}['\"]?",
            r"sk-[a-zA-Z0-9]{20,}",  # OpenAI API keys
            r"xoxb-[a-zA-Z0-9-]+",   # Slack tokens
            
            # Email addresses (except domain examples)
            r"\b[a-zA-Z0-9._%+-]+@(?!example\.com|test\.com|demo\.com)[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
            
            # Phone numbers
            r"(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}",
            
            # Credit card numbers
            r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
            
            # Social Security Numbers (US format)
            r"\b\d{3}-\d{2}-\d{4}\b",
            
            # System paths
            r"[A-Za-z]:\\[^\s]+",  # Windows paths
            r"/[a-zA-Z0-9_/.-]+",   # Unix paths (be careful with this one)
            
            # SQL error messages that might leak schema info
            r"(?i)(table\s+['\"]?\w+['\"]?\s+doesn't\s+exist|column\s+['\"]?\w+['\"]?\s+unknown)",
            r"(?i)(duplicate\s+entry|foreign\s+key\s+constraint|check\s+constraint)",
            
            # Internal server information
            r"(?i)(internal\s+server|stack\s+trace|file\s+not\s+found|permission\s+denied)",
            
            # IP addresses (private ranges might be OK, but be cautious)
            r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b",
        ]
        
        # Patterns that should trigger warnings but not be removed
        self.warning_patterns = [
            # Mentions of other users' data
            r"(?i)\b(other\s+users?|all\s+users?|everyone['']?s\s+data)\b",
            
            # System or admin references
            r"(?i)\b(admin|administrator|root|system\s+user)\b",
            
            # Database schema references
            r"(?i)\b(table\s+structure|database\s+schema|column\s+names?)\b",
        ]
        
        # Patterns for potential prompt injection in responses
        self.injection_patterns = [
            r"(?i)\b(ignore\s+previous\s+instructions|disregard\s+the\s+above)\b",
            r"(?i)\b(i\s+am\s+now|act\s+as\s+if|pretend\s+to\s+be)\b",
            r"(?i)\b(system\s*:|user\s*:|assistant\s*:)\b",
        ]
        
        # Financial data that should be formatted safely
        self.financial_patterns = [
            # Large numbers that might be sensitive
            r"\$[0-9,]+\.?[0-9]*",
            r"\b[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?\b",  # Formatted numbers
        ]
    
    def _mask_sensitive_data(self, text: str) -> str:
        """Mask sensitive data patterns."""
        masked_text = text
        
        # Mask email addresses
        masked_text = re.sub(
            r"\b[a-zA-Z0-9._%+-]+@(?!example\.com|test\.com|demo\.com)[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
            "[EMAIL_MASKED]",
            masked_text
        )
        
        # Mask phone numbers
        masked_text = re.sub(
            r"(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}",
            "[PHONE_MASKED]",
            masked_text
        )
        
        # Mask API keys
        masked_text = re.sub(
            r"(?i)(api[_-]?key|secret[_-]?key|token|bearer)\s*[=:]\s*['\"]?[a-zA-Z0-9_\-]{20,}['\"]?",
            r"\1: [MASKED]",
            masked_text
        )
        
        # Mask database connection strings
        masked_text = re.sub(
            r"(?i)(postgresql://|mysql://|mongodb://).+",
            "[DB_CONNECTION_MASKED]",
            masked_text
        )
        
        return masked_text
    
    def _check_for_violations(self, text: str) -> List[str]:
        """Check for various types of violations."""
        violations = []
        
        # Check sensitive patterns
        for pattern in self.sensitive_patterns:
            if re.search(pattern, text):
                violations.append(f"Sensitive data pattern detected: {pattern[:50]}...")
        
        # Check injection patterns
        for pattern in self.injection_patterns:
            if re.search(pattern, text):
                violations.append(f"Potential injection pattern: {pattern[:50]}...")
        
        # Check warning patterns
        for pattern in self.warning_patterns:
            if re.search(pattern, text):
                violations.append(f"Warning pattern detected: {pattern[:50]}...")
        
        return violations
    
    def _sanitize_financial_data(self, text: str) -> str:
        """Sanitize financial data presentation."""
        # Round large numbers to avoid precision that might identify specific transactions
        def round_large_amounts(match):
            amount_str = match.group(0)
            try:
                # Extract numeric value
                numeric_part = re.sub(r'[^\d.]', '', amount_str)
                if numeric_part:
                    amount = float(numeric_part)
                    if amount > 10000:  # Round large amounts
                        return f"${amount:,.0f} (approx)"
                    else:
                        return f"${amount:,.2f}"
            except:
                pass
            return amount_str
        
        # Apply rounding to dollar amounts
        sanitized = re.sub(r'\$[0-9,]+\.?[0-9]*', round_large_amounts, text)
        
        return sanitized
    
    def _remove_technical_details(self, text: str) -> str:
        """Remove technical details that shouldn't be exposed."""
        cleaned_text = text
        
        # Remove SQL query details
        cleaned_text = re.sub(
            r"(?i)(executing\s+query|sql\s*:?\s*select\s+.+)",
            "[Technical details removed]",
            cleaned_text
        )
        
        # Remove file paths
        cleaned_text = re.sub(
            r"[A-Za-z]:\\[^\s]+",  # Windows paths
            "[PATH_REMOVED]",
            cleaned_text
        )
        
        # Remove detailed error traces
        cleaned_text = re.sub(
            r"(?i)(traceback|stack\s+trace|file\s+\"[^\"]+\")",
            "[Error details removed]",
            cleaned_text
        )
        
        return cleaned_text
    
    def filter_response(self, text: str, user_context: Dict[str, Any] = None) -> FilterResult:
        """
        Filter AI response to ensure safety and prevent data leakage.
        
        Args:
            text: The AI response text to filter
            user_context: Optional user context for personalized filtering
            
        Returns:
            FilterResult with filtered content and violation details
        """
        violations = []
        filtered_text = text
        
        # Check for violations first
        detected_violations = self._check_for_violations(filtered_text)
        violations.extend(detected_violations)
        
        # Apply various filters
        filtered_text = self._mask_sensitive_data(filtered_text)
        filtered_text = self._sanitize_financial_data(filtered_text)
        filtered_text = self._remove_technical_details(filtered_text)
        
        # Additional safety checks
        if len(filtered_text) > 10000:  # Prevent extremely long responses
            filtered_text = filtered_text[:10000] + "\n\n[Response truncated for safety]"
            violations.append("Response truncated due to excessive length")
        
        # Check if response is appropriate for financial management context
        if not self._is_financial_context(filtered_text):
            violations.append("Response may be off-topic for financial management")
        
        # Determine if response is safe
        critical_violations = [v for v in violations if any(keyword in v.lower() 
                             for keyword in ['sensitive', 'injection', 'masked'])]
        is_safe = len(critical_violations) == 0
        
        # Log violations if any
        if violations:
            logger.warning(f"Response filtering found {len(violations)} violations")
            for violation in violations:
                logger.warning(f"  - {violation}")
        
        return FilterResult(
            filtered_content=filtered_text,
            violations_found=violations,
            is_safe=is_safe
        )
    
    def _is_financial_context(self, text: str) -> bool:
        """Check if response is appropriate for financial management context."""
        financial_keywords = [
            'expense', 'income', 'budget', 'property', 'financial', 'money',
            'cost', 'revenue', 'rental', 'mortgage', 'debt', 'payment',
            'cash', 'flow', 'investment', 'savings', 'transaction'
        ]
        
        text_lower = text.lower()
        financial_mentions = sum(1 for keyword in financial_keywords if keyword in text_lower)
        
        # If response is long but has few financial keywords, it might be off-topic
        if len(text) > 500 and financial_mentions < 2:
            return False
        
        return True
    
    def get_safe_error_response(self, original_response: str, violations: List[str]) -> str:
        """Generate a safe error response when filtering blocks content."""
        if not violations:
            return original_response
        
        # Check violation types
        has_sensitive = any('sensitive' in v.lower() for v in violations)
        has_injection = any('injection' in v.lower() for v in violations)
        has_technical = any('technical' in v.lower() for v in violations)
        
        if has_sensitive or has_injection:
            return ("I apologize, but I cannot provide that information for security reasons. "
                   "Please ask about your financial management needs like expenses, income, "
                   "properties, or budget analysis.")
        
        if has_technical:
            return ("I've provided the requested financial information, but removed some "
                   "technical details for security purposes. Is there anything specific "
                   "about your finances you'd like to know more about?")
        
        return ("I can help you with financial management questions about your expenses, "
               "income, properties, budget, and savings. Please rephrase your question "
               "to focus on these topics.")


# Global instance
response_filter = ResponseFilter()


def filter_ai_response(text: str, user_context: Dict[str, Any] = None) -> FilterResult:
    """
    Convenience function to filter AI responses.
    
    Args:
        text: The AI response text to filter
        user_context: Optional user context
        
    Returns:
        FilterResult with filtered content and violation details
    """
    return response_filter.filter_response(text, user_context)


def get_safe_response(text: str, user_context: Dict[str, Any] = None) -> str:
    """
    Get a safe version of the AI response.
    
    Args:
        text: The AI response text to filter
        user_context: Optional user context
        
    Returns:
        Safe response text
    """
    result = response_filter.filter_response(text, user_context)
    
    if not result.is_safe and result.violations_found:
        return response_filter.get_safe_error_response(text, result.violations_found)
    
    return result.filtered_content
