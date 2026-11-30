"""Bill arithmetic is deterministic, with decimal strings at the API boundary."""
from decimal import ROUND_HALF_UP, Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BillItem(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    description: str = Field(min_length=1, max_length=200)
    quantity: str = Field(pattern=r'^(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,3})?$')
    unit_price: str = Field(pattern=r'^(?:0|[1-9][0-9]{0,8})(?:\.[0-9]{1,2})?$')

    @field_validator('quantity')
    @classmethod
    def positive_quantity(cls, value):
        if Decimal(value) <= 0:
            raise ValueError('Quantity must be positive')
        return value

    @field_validator('description')
    @classmethod
    def safe_description(cls, value):
        if not value.isprintable():
            raise ValueError('Use a single printable item description')
        return value


class Bill(BaseModel):
    model_config = ConfigDict(extra='forbid')
    currency: str | None = Field(pattern=r'^[A-Z]{3}$')
    items: list[BillItem] = Field(min_length=1, max_length=30)
    tax_percent: str | None = Field(pattern=r'^(?:0|[1-9][0-9]?|100)(?:\.[0-9]{1,2})?$')

    @field_validator('tax_percent')
    @classmethod
    def bounded_tax(cls, value):
        if value is not None and Decimal(value) > 100:
            raise ValueError('Tax must be between 0 and 100 percent')
        return value


def calculate_bill(bill: Bill):
    def money(value):
        return value.quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
    amounts = [money(Decimal(item.quantity) * Decimal(item.unit_price)) for item in bill.items]
    subtotal = sum(amounts, Decimal('0.00'))
    tax = None if bill.tax_percent is None else money(subtotal * Decimal(bill.tax_percent) / 100)
    total = None if tax is None else subtotal + tax
    currency = bill.currency or '[Currency not provided]'
    lines = ['Itemized amounts (calculated in code)', f'Currency: {currency}']
    for item, amount in zip(bill.items, amounts):
        lines.append(f'{item.description} | Quantity: {item.quantity} | Unit price: {Decimal(item.unit_price):.2f} | Amount: {amount:.2f}')
    lines.append(f'Subtotal: {currency} {subtotal:.2f}')
    lines.append('Tax: [Not provided]' if tax is None else f'Tax ({bill.tax_percent}%): {currency} {tax:.2f}')
    lines.append(f'Total before unspecified tax: {currency} {subtotal:.2f}' if total is None else f'Total: {currency} {total:.2f}')
    return {'line_amounts': [f'{x:.2f}' for x in amounts], 'subtotal': f'{subtotal:.2f}',
            'tax': None if tax is None else f'{tax:.2f}', 'total': None if total is None else f'{total:.2f}',
            'ledger': '\n'.join(lines)}


def export_body(body: str, bill: Bill | None):
    return body if bill is None else body + '\n\n' + calculate_bill(bill)['ledger']


def bill_header(body: str, bill: Bill):
    """Remove only exact duplicate structured rows; reject ambiguous financial prose.

    This never extracts prices from natural language or uses model arithmetic.
    Remaining facts stay in body; the verified ledger carries these structured facts.
    """
    import re
    patterns = [r'Items\s*:', r'Currency\s*:\s*' + re.escape(bill.currency or '[Not provided]')]
    if bill.tax_percent is not None:
        patterns.append(r'Tax(?:\s+Percent)?\s*:\s*' + re.escape(bill.tax_percent) + r'\s*%?')
    for item in bill.items:
        patterns.append(r'[-*]?\s*' + re.escape(item.description) + r'\s*:\s*(?:Quantity|Qty)\s*:?[ ]*' + re.escape(item.quantity) + r'\s*,?\s*Unit\s+Price\s*:?[ ]*' + re.escape(item.unit_price))
    result=[]
    for line in body.splitlines():
        if any(re.fullmatch(pattern+r'\s*\.?', line.strip(), re.IGNORECASE) for pattern in patterns):
            continue
        if re.search(r'\b(?:quantity|qty|unit\s+price|subtotal|grand\s+total|tax\s+percent)\b\s*:?\s*[0-9]',line,re.IGNORECASE):
            raise ValueError('Unreconciled financial text in bill header')
        result.append(line)
    return '\n'.join(result).strip() or 'Invoice details: [Not provided]'
