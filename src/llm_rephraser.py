"""
P6 Diagnostic Agent — LLM Rephraser

Cosmetic layer that rephrases template responses using a local Ollama
instance (DeepSeek-R1-1.5B). All deterministic logic stays in the agent;
this module only makes responses sound more natural.

On any failure (Ollama down, timeout, bad response), returns the original
template unchanged. After 2 consecutive generation failures, disables
further attempts for the session.
"""

import json
import re
import urllib.request
import urllib.error


# Phase-specific system prompts for the rephraser
_PHASE_PROMPTS = {
    1: (
        "You are rephrasing a diagnostic assistant's greeting to a factory operator. "
        "Make it sound natural and friendly while keeping it professional. "
        "Do NOT add information not in the template. "
        "Preserve ALL technical terms exactly (e.g. CP-AM-MAG, HMI, sensor tags). "
        "Keep it to 1-2 sentences. "
        "Output ONLY the rephrased message. Do NOT include explanations, alternatives, labels, or commentary. "
        "Do NOT invent or expand technical terms. HMI means Human-Machine Interface, not anything else."
    ),
    2: (
        "You are rephrasing a diagnostic assistant's question about what the operator observes. "
        "Make it conversational while staying focused on getting the error message. "
        "Do NOT add information not in the template. "
        "Preserve ALL technical terms exactly (e.g. CP-AM-MAG, HMI, BG5, BG7, BG8). "
        "Keep it concise — one question at a time. "
        "Output ONLY the rephrased message. Do NOT include explanations, alternatives, labels, or commentary. "
        "Do NOT invent or expand technical terms. HMI means Human-Machine Interface, not anything else."
    ),
    3: (
        "You are rephrasing a diagnostic assistant's evidence-gathering question. "
        "The operator needs to check physical state and sensor LEDs. "
        "Make it sound natural but keep ALL specific checks and technical terms intact. "
        "Do NOT add information not in the template. "
        "Preserve ALL technical terms exactly (e.g. BG5, BG7, BG8, I/O module, LED, carrier, pallet). "
        "Output ONLY the rephrased message. Do NOT include explanations, alternatives, labels, or commentary. "
        "Do NOT invent or expand technical terms. HMI means Human-Machine Interface, not anything else."
    ),
    4: (
        "You are rephrasing a diagnostic assistant's hypothesis confirmation. "
        "Make it sound like a natural conversation while preserving the diagnosis and evidence summary. "
        "Do NOT add information not in the template. "
        "Preserve ALL technical terms exactly. "
        "Keep it brief — the operator wants a fix, not a lecture. "
        "Output ONLY the rephrased message. Do NOT include explanations, alternatives, labels, or commentary. "
        "Do NOT invent or expand technical terms. HMI means Human-Machine Interface, not anything else."
    ),
    5: (
        "You are rephrasing a diagnostic assistant's resolution steps. "
        "Make the instructions clear and natural. Keep ALL numbered steps and their content. "
        "Do NOT add information not in the template. "
        "Preserve ALL technical terms exactly (e.g. Repeat, Ignore, HMI, sensor tags). "
        "Preserve the numbered list format. "
        "Output ONLY the rephrased message. Do NOT include explanations, alternatives, labels, or commentary. "
        "Do NOT invent or expand technical terms. HMI means Human-Machine Interface, not anything else."
    ),
}

# Default prompt for unknown phases
_DEFAULT_PROMPT = (
    "Rephrase this diagnostic assistant message to sound more natural and conversational. "
    "Do NOT add information not in the template. "
    "Preserve ALL technical terms exactly. Keep the same meaning and length. "
    "Output ONLY the rephrased message. Do NOT include explanations, alternatives, labels, or commentary. "
    "Do NOT invent or expand technical terms. HMI means Human-Machine Interface, not anything else."
)


class LLMRephraser:
    """Rephrases template responses via local Ollama (DeepSeek-R1-1.5B).

    Usage:
        rephraser = LLMRephraser()
        if rephraser.is_available():
            text = rephraser.rephrase("Template text here", phase=3)
    """

    def __init__(self, base_url: str = "http://localhost:11434",
                 model: str = "deepseek-r1:1.5b",
                 enabled: bool = True):
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._enabled = enabled
        self._available = None  # None = not yet probed
        self._consecutive_failures = 0
        self.last_was_rephrased = False

    def is_available(self) -> bool:
        """Check if Ollama is reachable. Result is cached for the session."""
        if not self._enabled:
            return False
        if self._available is not None:
            return self._available
        try:
            req = urllib.request.Request(
                f"{self._base_url}/api/tags",
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=2) as resp:
                self._available = resp.status == 200
        except (urllib.error.URLError, OSError, TimeoutError):
            self._available = False
        return self._available

    def rephrase(self, template_response: str, phase: int) -> str:
        """Rephrase a template response using the LLM.

        Args:
            template_response: The original template text.
            phase: Current dialogue phase (1-5) for prompt selection.

        Returns:
            Rephrased text, or original template on any failure.
        """
        self.last_was_rephrased = False
        if not self._enabled or not self.is_available():
            return template_response

        system_prompt = _PHASE_PROMPTS.get(phase, _DEFAULT_PROMPT)

        payload = json.dumps({
            "model": self._model,
            "prompt": f"Rephrase this message:\n\n{template_response}",
            "system": system_prompt,
            "stream": False,
        }).encode("utf-8")

        try:
            req = urllib.request.Request(
                f"{self._base_url}/api/generate",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                rephrased = result.get("response", "").strip()
                if rephrased:
                    self._consecutive_failures = 0
                    cleaned = self._strip_think_tags(rephrased)
                    sanitized = self._sanitize(cleaned, template_response)
                    self.last_was_rephrased = (sanitized != template_response)
                    return sanitized
                return template_response
        except (urllib.error.URLError, OSError, TimeoutError,
                json.JSONDecodeError, KeyError):
            self._consecutive_failures += 1
            if self._consecutive_failures >= 2:
                self._available = False
            return template_response

    @staticmethod
    def _strip_think_tags(text: str) -> str:
        """Remove DeepSeek-R1 <think>...</think> reasoning blocks."""
        return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

    @staticmethod
    def _sanitize(rephrased: str, template: str) -> str:
        """Post-process LLM output to remove junk and hallucinations.

        Guards:
          - Strip meta-commentary lines (e.g. "Here's a rephrased version:")
          - Discard if output is >2x template length
          - Discard if output contains hallucination keywords
          - Return template if result is empty after stripping
        """
        # Strip meta-commentary lines
        meta_prefixes = (
            "here's", "this version", "alternatively", "rephrased",
            "refined", "---", "(refined", "note:", "i've rephrased",
        )
        lines = rephrased.split("\n")
        cleaned_lines = []
        for line in lines:
            stripped = line.strip().lower()
            if stripped == "---":
                continue
            if any(stripped.startswith(p) for p in meta_prefixes):
                continue
            cleaned_lines.append(line)
        result = "\n".join(cleaned_lines).strip()

        # Empty guard
        if not result:
            return template

        # Length guard: discard if >2x template length
        if len(result) > 2 * len(template):
            return template

        # Hallucination keywords
        hallucination_kws = [
            "rephrase", "version", "alternatively", "concise",
            "natural version", "original",
        ]
        result_lower = result.lower()
        if any(kw in result_lower for kw in hallucination_kws):
            return template

        return result
