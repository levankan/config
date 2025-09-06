from django import forms
from .models import ExportDocument, Company

INCOTERMS_CHOICES = [
    ('EXW', 'EXW – Ex Works'),
    ('FCA', 'FCA – Free Carrier'),
    ('CPT', 'CPT – Carriage Paid To'),
    ('CIP', 'CIP – Carriage and Insurance Paid To'),
    ('DAP', 'DAP – Delivered at Place'),
    ('DPU', 'DPU – Delivered at Place Unloaded'),
    ('DDP', 'DDP – Delivered Duty Paid'),
    ('FAS', 'FAS – Free Alongside Ship'),
    ('FOB', 'FOB – Free On Board'),
    ('CFR', 'CFR – Cost and Freight'),
    ('CIF', 'CIF – Cost Insurance Freight'),
]

class ExportDocumentForm(forms.ModelForm):
    incoterms = forms.ChoiceField(choices=INCOTERMS_CHOICES)

    class Meta:
        model = ExportDocument
        fields = ['sold_to', 'shipped_to', 'incoterms', 'project_name', 'excel_file']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sold_to'].queryset = Company.objects.filter(is_sold_to=True)
        self.fields['shipped_to'].queryset = Company.objects.filter(is_shipped_to=True)
