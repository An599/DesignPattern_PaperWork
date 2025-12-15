import csv
from typing import List, Dict, Optional
from datetime import datetime
from model.transaction import Transaction, TransactionBuilder
from config import CSV_FIELD_MAPPINGS, SUPPORTED_DATE_FORMATS


class CSVFieldMappingFactory:
    @staticmethod
    def create(language: str) -> Dict[str, List[str]]:
        return CSV_FIELD_MAPPINGS.get(language.lower(), CSV_FIELD_MAPPINGS["english"])


class CSVRowAdapter:
    def __init__(self, row: Dict[str, str], resolved_fields: Dict[str, Optional[str]]):
        self.row = row
        self.resolved_fields = resolved_fields

    def get(self, field_type: str, required: bool = False) -> str:
        column = self.resolved_fields.get(field_type)
        value = self.row.get(column, "").strip() if column else ""
        if required and not value:
            raise ValueError(f"Missing required field: {field_type}")
        return value


class CSVService:
    def __init__(self, language: str = "english"):
        self._encodings = ["utf-8-sig", "utf-8", "cp1251", "latin1"]
        self.set_language(language)

    def set_language(self, language: str) -> None:
        self.language = language.lower()
        self._field_mapping = CSVFieldMappingFactory.create(self.language)

    def read_csv(self, filepath: str) -> List[Transaction]:
        raw_rows = self._read_rows(filepath)
        self._ensure_required_fields()
        builder = TransactionBuilder()
        transactions: List[Transaction] = []
        for row in raw_rows:
            adapter = CSVRowAdapter(row, self._resolved_fields)
            try:
                transaction = self._parse_row(adapter, builder)
                transactions.append(transaction)
                builder.reset()
            except ValueError:
                builder.reset()
                continue
        return transactions

    def _read_rows(self, filepath: str) -> List[Dict[str, str]]:
        last_error: Optional[Exception] = None
        for encoding in self._encodings:
            try:
                with open(filepath, "r", encoding=encoding, newline="") as file:
                    sample = file.read(2048)
                    file.seek(0)
                    try:
                        dialect = csv.Sniffer().sniff(sample, delimiters=[",", ";", "\t", "|"])
                    except csv.Error:
                        dialect = csv.excel
                    reader = csv.DictReader(file, dialect=dialect)
                    headers = reader.fieldnames or []
                    if len(headers) == 1 and "," in headers[0]:
                        file.seek(0)
                        lines = [line.strip() for line in file.readlines() if line.strip()]
                        header_line = lines[0].strip('"')
                        headers = header_line.split(",")
                        raw_rows: List[Dict[str, str]] = []
                        for line in lines[1:]:
                            parts = line.strip('"').split(",")
                            if len(parts) != len(headers):
                                continue
                            raw_rows.append(dict(zip(headers, parts)))
                        self._resolved_fields = self._resolve_headers(headers)
                        return raw_rows
                    self._resolved_fields = self._resolve_headers(headers)
                    return list(reader)
            except Exception as exc:
                last_error = exc
                continue
        raise ValueError(f"Unable to read CSV: {last_error}")

    def _resolve_headers(self, headers: List[str]) -> Dict[str, Optional[str]]:
        resolved: Dict[str, Optional[str]] = {}
        for field_type, expected_keys in self._field_mapping.items():
            resolved[field_type] = self._find_header(headers, expected_keys)
        return resolved

    def _find_header(self, headers: List[str], expected_keys: List[str]) -> Optional[str]:
        normalized_headers = {self._normalize(header): header for header in headers}
        for key in expected_keys:
            target = self._normalize(key)
            if target in normalized_headers:
                return normalized_headers[target]
            for header_norm, header in normalized_headers.items():
                if target in header_norm or header_norm in target:
                    return header
        return None

    def _normalize(self, value: str) -> str:
        return value.replace(" ", "").replace("_", "").lower()

    def _ensure_required_fields(self) -> None:
        if not self._resolved_fields.get("date") or not self._resolved_fields.get("amount"):
            raise ValueError("CSV must include date and amount columns")

    def _parse_row(self, adapter: CSVRowAdapter, builder: TransactionBuilder) -> Transaction:
        date_str = adapter.get("date", required=True)
        amount_str = adapter.get("amount", required=True)
        description = adapter.get("description", required=False)
        merchant = adapter.get("merchant", required=False)
        date = self._parse_date(date_str)
        amount = self._parse_amount(amount_str)
        return (
            builder.with_date(date)
            .with_amount(amount)
            .with_description(description)
            .with_merchant(merchant)
            .build()
        )

    def _parse_date(self, date_str: str) -> datetime:
        for fmt in SUPPORTED_DATE_FORMATS:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        try:
            return datetime.fromisoformat(date_str)
        except ValueError:
            raise ValueError(f"Invalid date format: {date_str}")

    def _parse_amount(self, amount_str: str) -> float:
        cleaned = amount_str.replace("\xa0", "").replace(" ", "")
        if cleaned.count(",") > 0 and cleaned.count(".") == 0:
            cleaned = cleaned.replace(",", ".")
        elif cleaned.count(",") > 0 and cleaned.count(".") > 0:
            if cleaned.rfind(",") > cleaned.rfind("."):
                cleaned = cleaned.replace(".", "").replace(",", ".")
            else:
                cleaned = cleaned.replace(",", "")
        return float(cleaned)

