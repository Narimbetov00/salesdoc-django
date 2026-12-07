"""SalesDoc Finance, Payment & Balance DTO Models.
"""
from typing import Any, Dict, Optional
from pydantic import Field

from .common import BaseSalesDocModel


class PaymentDTO(BaseSalesDocModel):
    """Mijoz to'lovi (Kassa kirimi / Oplata)."""
    cs_id: Optional[str] = Field(default=None, alias="CS_id")
    sd_id: Optional[str] = Field(default=None, alias="SD_id")
    code_1c: Optional[str] = Field(default=None, alias="code_1C")
    doc_date: Optional[str] = None
    client_id: Optional[str] = None
    client_code_1c: Optional[str] = Field(default=None, alias="client_code_1C")
    agent_id: Optional[str] = None
    agent_code_1c: Optional[str] = Field(default=None, alias="agent_code_1C")
    payment_type_id: Optional[str] = None
    cashbox_id: Optional[str] = None
    amount: float
    comment: Optional[str] = None

    def to_api_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {"amount": self.amount}
        if self.cs_id:
            d["CS_id"] = self.cs_id
        if self.sd_id:
            d["SD_id"] = self.sd_id
        if self.code_1c or self.cs_id:
            d["code_1C"] = self.code_1c or self.cs_id
        if self.doc_date:
            d["paymentDate"] = self.doc_date
        if self.client_id or self.client_code_1c:
            client_obj: Dict[str, Any] = {}
            if self.client_id:
                client_obj["SD_id"] = self.client_id
            if self.client_code_1c:
                client_obj["code_1C"] = self.client_code_1c
            d["client"] = client_obj
        if self.agent_id or self.agent_code_1c:
            agent_obj: Dict[str, Any] = {}
            if self.agent_id:
                agent_obj["SD_id"] = self.agent_id
            if self.agent_code_1c:
                agent_obj["code_1C"] = self.agent_code_1c
            d["agent"] = agent_obj
        if self.payment_type_id:
            d["paymentType"] = {"SD_id": self.payment_type_id}
        if self.cashbox_id:
            d["cashbox"] = {"SD_id": self.cashbox_id}
        if self.comment:
            d["comment"] = self.comment
        return d


class BalanceDTO(BaseSalesDocModel):
    """Mijoz balansi va qarzdorligi."""
    client_id: Optional[str] = None
    client_code_1c: Optional[str] = Field(default=None, alias="client_code_1C")
    balance: float
    current_balance: Optional[float] = None
