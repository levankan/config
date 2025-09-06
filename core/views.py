from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ExportDocumentForm
from .models import ExportLineItem
import pandas as pd
from .models import ExportDocument, ExportLineItem
from django.db.models import Sum

import io
import pandas as pd
from django.http import HttpResponse


@login_required
def home(request):
    return render(request, 'home.html')


@login_required
def exports(request):
    # ყველა ExportDocument
    exports = ExportDocument.objects.all().order_by('-id')

    export_summaries = []

    for export in exports:
        lineitems = export.line_items.all()

        total_quantity = 0
        total_price = 0
        total_boxes = 0
        total_pallets = 0

        for item in lineitems:
            data = item.data

            quantity = float(data.get('Quantity', 0)) if data.get('Quantity') else 0
            price = float(data.get('Total Price', 0)) if data.get('Total Price') else 0
            box = int(data.get('Box', 0)) if data.get('Box') else 0
            pallet = int(data.get('Pallet', 0)) if data.get('Pallet') else 0

            total_quantity += quantity
            total_price += price
            total_boxes += box
            total_pallets += pallet

        export_summaries.append({
            'code': export.unique_code,
            'shipped_to': export.shipped_to.name,
            'quantity': total_quantity,
            'price': total_price,
            'boxes': total_boxes,
            'pallets': total_pallets,
        })

    return render(request, 'exports.html', {
        'export_summaries': export_summaries
    })


@login_required
def prepare_exports(request):
    export_saved = False
    export_code = None

    if request.method == 'POST' and request.POST.get('confirm') == 'yes':
        form = ExportDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            export_doc = form.save()
            export_code = export_doc.unique_code
            export_saved = True

            # Excel ფაილის წაკითხვა
            excel_file = request.FILES['excel_file']
            df = pd.read_excel(excel_file)

            # Export Code სვეტის დამატება პირველ სვეტად
            df.insert(0, 'Export Code', export_code)

            # თითოეული row-ს შენახვა ExportLineItem-ში
            for _, row in df.iterrows():
                cleaned_row = {}

                for key, value in row.drop(labels='Export Code').items():
                    if pd.isna(value):
                        cleaned_row[key] = None
                    elif isinstance(value, pd.Timestamp):
                        cleaned_row[key] = value.strftime('%Y-%m-%d')
                    else:
                        cleaned_row[key] = str(value)

                ExportLineItem.objects.create(
                    export=export_doc,
                    export_code=export_code,
                    data=cleaned_row
                )

            return render(request, 'prepare_exports.html', {
                'form': ExportDocumentForm(),  # ცარიელი ფორმა წარმატების შემდეგ
                'export_saved': export_saved,
                'export_code': export_code,
            })

    else:
        form = ExportDocumentForm()

    return render(request, 'prepare_exports.html', {
        'form': form,
        'export_saved': export_saved,
        'export_code': export_code,
    })






from django.http import HttpResponse
import pandas as pd
import io

@login_required
def download_all_exports_excel(request):
    all_rows = []

    lineitems = ExportLineItem.objects.select_related('export', 'export__shipped_to')

    for item in lineitems:
        row_data = item.data.copy()  # JSONField-ის კოპია
        
        # დაამატე დამატებითი სვეტები
        row_data['Export Code'] = item.export.unique_code
        row_data['Shipped To'] = item.export.shipped_to.name
        row_data['Project Name'] = item.export.project_name.name
        row_data['Created At'] = item.export.created_at.strftime('%Y-%m-%d %H:%M')

        all_rows.append(row_data)

    # Excel ფაილის გენერაცია
    df = pd.DataFrame(all_rows)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='All Export Data', index=False)

    output.seek(0)

    response = HttpResponse(
        output,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="all_export_data.xlsx"'
    return response
