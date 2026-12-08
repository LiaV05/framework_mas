from collections import defaultdict
from collections.abc import Callable
from datetime import datetime

from .models import FipaAclMessage

class FipaBroker:
    """Small in-process FIPA-ACL broker for the distributed agent workflow."""

    def __init__(self) -> None:
        self.subscribers: dict[str, dict[str, Callable[[FipaAclMessage], None]]] = defaultdict(dict)
        self.history: list[FipaAclMessage] = []

    def subscribe(self, event: str, agent_id: str, callback: Callable[[FipaAclMessage], None]) -> None:
        self.subscribers[event][agent_id] = callback

    def send(self, message: FipaAclMessage) -> None:
        self.history.append(message)

    def publish(self, event: str, message: FipaAclMessage) -> None:
        self.history.append(message)
        for callback in list(self.subscribers.get(event, {}).values()):
            callback(message)

    def messages_for(self, sender: str | None = None, receiver: str | None = None) -> list[FipaAclMessage]:
        return [m for m in self.history if (sender is None or m.sender == sender) and (receiver is None or m.receiver == receiver)]
