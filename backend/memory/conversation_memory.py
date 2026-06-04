# memory/conversation_memory.py

from collections import deque


class ConversationMemory:
    """
    In-memory conversation history for multi-turn context.
    Keeps last N exchanges within a server session.
    """

    def __init__(self, max_history=20):
        # max_history=20 means 10 Q&A pairs
        self.history = deque(maxlen=max_history)

    def add_user_message(self, message: str):
        self.history.append(("user", message))

    def add_ai_message(self, message: str):
        self.history.append(("assistant", message))

    def get_context(self) -> str:
        """Return formatted conversation history string."""
        if not self.history:
            return ""

        lines = []
        for role, msg in self.history:
            # Trim very long messages to avoid context overflow
            trimmed = msg[:400] + "..." if len(msg) > 400 else msg
            lines.append(f"{role.capitalize()}: {trimmed}")

        return "\n".join(lines)

    def get_last_answer(self) -> str:
        """Return the most recent assistant answer."""
        for role, msg in reversed(self.history):
            if role == "assistant":
                return msg
        return ""

    def has_history(self) -> bool:
        return len(self.history) > 0

    def clear(self):
        self.history.clear()


# Global singleton — shared across all requests in the same server session
memory = ConversationMemory()