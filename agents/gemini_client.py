import os
import re
import time
import random
import threading
import logging
import google.generativeai as genai

from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)

# configure API key
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

_lock = threading.Lock()

def _parse_retry_seconds(msg: str):
    if not msg:
        return None
    # common patterns
    m = re.search(r'retry in (\d+\.?\d*)s', msg, re.IGNORECASE)
    if m:
        return float(m.group(1))
    m = re.search(r'retry_delay.*?seconds:\s*(\d+)', msg, re.IGNORECASE | re.S)
    if m:
        return float(m.group(1))
    m = re.search(r'please retry in (\d+\.?\d*)s', msg, re.IGNORECASE)
    if m:
        return float(m.group(1))
    return None


def generate_content_with_retry(prompt: str, model_name: str = 'gemini-2.5-flash', max_retries: int = 4):
    """Call Gemini with retries on quota/429 errors. Returns the response text."""
    last_exc = None
    for attempt in range(max_retries):
        try:
            model = genai.GenerativeModel(model_name)
            resp = model.generate_content(prompt)
            # response may be an object with .text
            text = getattr(resp, 'text', None) or str(resp)
            return text
        except Exception as e:
            last_exc = e
            msg = str(e)
            logger.warning(f'Gemini call failed (attempt {attempt+1}/{max_retries}): {msg}')
            if '429' in msg or 'quota' in msg.lower():
                sec = _parse_retry_seconds(msg)
                if sec is None:
                    # exponential backoff
                    sec = min(60, (2 ** attempt) + random.random())
                logger.info(f'Quota error — sleeping {sec:.1f}s before retry')
                time.sleep(sec)
                continue
            # Non-retryable
            raise
    # exhausted
    raise last_exc
