import csv
import io
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from geih_batch import run_month


def payload(rows):
    stream = io.StringIO(newline='')
    w = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=';')
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue().encode('latin-1')


class BatchTests(unittest.TestCase):
    def build(self, output, nested, year='2024'):
        key = dict(DIRECTORIO='1', SECUENCIA_P='1', ORDEN='2', MES='04', PER=year)
        g = [dict(key, P6040='28', extra='á')]
        n = [dict(key, FEX_C18='4', DSI='1', P7430='1', P7250='52',
                  P7440S1='3', P7440S2='0')]
        target = io.BytesIO() if nested else output
        with ZipFile(target, 'w') as z:
            z.writestr('CSV/Características generales.CSV', payload(g))
            z.writestr('CSV/No ocupados.CSV', payload(n))
        if nested:
            with ZipFile(output, 'w') as z:
                z.writestr('CSV.zip', target.getvalue())

    def test_nested_and_flat_agree(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b = (Path(tmp)/name for name in ('flat.zip','nested.zip'))
            self.build(a,False)
            self.build(b,True)
            result = run_month(b,'2024-04')
            self.assertEqual(run_month(a,'2024-04'), result)
            self.assertEqual([r['lower_pp'] for r in result], [100,0])
            self.assertNotIn('DIRECTORIO', result[0])

    def test_mismatched_reference_date_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'month.zip'
            self.build(p,True)
            with self.assertRaises(ValueError):
                run_month(p,'2024-07')
            self.build(p,False,'2023')
            with self.assertRaises(ValueError):
                run_month(p,'2024-04')
