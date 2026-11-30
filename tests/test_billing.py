import sys
import unittest
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from pydantic import ValidationError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from billing import Bill, calculate_bill, bill_header
from fastapi.testclient import TestClient
from main import app

SAMPLE={'currency':'INR','tax_percent':'18','items':[{'description':'Inspection service','quantity':'2','unit_price':'1250.50'},{'description':'Replacement seals','quantity':'3','unit_price':'199.95'}]}
class BillCalculations(unittest.TestCase):
    def test_decimal_totals_and_revised_quantity(self):
        first=calculate_bill(Bill(**SAMPLE))
        self.assertEqual((first['subtotal'],first['tax'],first['total']),('3100.85','558.15','3659.00'))
        bill=Bill(**SAMPLE);bill.items[1].quantity='4';result=calculate_bill(bill)
        self.assertEqual((result['subtotal'],result['tax'],result['total']),('3300.80','594.14','3894.94'))
    def test_half_up_per_line_then_tax(self):
        bill=Bill(currency='INR',tax_percent='5',items=[{'description':'Fractional service','quantity':'0.5','unit_price':'0.01'}])
        self.assertEqual(calculate_bill(bill)['line_amounts'],['0.01'])
    def test_unknown_tax_and_currency_are_not_assumed_zero(self):
        bill=Bill(**{**SAMPLE,'currency':None,'tax_percent':None});result=calculate_bill(bill)
        self.assertIsNone(result['total']);self.assertIsNone(result['tax']);self.assertIn('[Not provided]',result['ledger']);self.assertIn('[Currency not provided]',result['ledger'])
    def test_rejects_invalid_or_unbounded_values(self):
        for value in ['-1','NaN','1e4','0','1000000']:
            with self.subTest(value=value),self.assertRaises(ValidationError):
                Bill(**{**SAMPLE,'items':[{'description':'Item','quantity':value,'unit_price':'1.00'}]})
        with self.assertRaises(ValidationError):Bill(**{**SAMPLE,'tax_percent':'100.01'})
    def test_exact_duplicate_rows_become_one_authoritative_ledger(self):
        bill=Bill(**SAMPLE)
        header='Invoice DEMO-204\nCurrency: INR\nItems:\n- Inspection service: Quantity 2, Unit Price 1250.50\nTax Percent: 18\nPayment terms unknown'
        self.assertEqual(bill_header(header,bill),'Invoice DEMO-204\nPayment terms unknown')
        with self.assertRaises(ValueError):
            bill_header('Inspection service: Quantity 99, Unit Price 1250.50',bill)

    def test_api_and_docx_export_use_same_code_totals(self):
        with TestClient(app) as client:
            self.assertEqual(client.post('/api/bills/calculate',json=SAMPLE).json()['total'],'3659.00')
            response=client.post('/api/documents/export',json={'title':'Fictional invoice','body':'Invoice DEMO-204','format':'docx','bill':SAMPLE})
        self.assertEqual(response.status_code,200)
        with ZipFile(BytesIO(response.content)) as archive:
            self.assertIn('Total: INR 3659.00',archive.read('word/document.xml').decode())
