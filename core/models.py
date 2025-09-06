from django.db import models

# --------------------------------------
# კომპანიების მოდელი (მყიდველი / მიმღები)
# --------------------------------------
class Company(models.Model):
    name = models.CharField(max_length=255)
    is_sold_to = models.BooleanField(default=False)
    is_shipped_to = models.BooleanField(default=False)

    def __str__(self):
        return self.name

# -----------------------
# პროექტის სახელების მოდელი
# -----------------------
class Project(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name

# -------------------------------
# ექსპორტის დოკუმენტის მთავარი მოდელი
# -------------------------------
class ExportDocument(models.Model):
    sold_to = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='sold_exports')
    shipped_to = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='shipped_exports')
    incoterms = models.CharField(max_length=50)
    project_name = models.ForeignKey(Project, on_delete=models.CASCADE)
    excel_file = models.FileField(upload_to='exports/')
    created_at = models.DateTimeField(auto_now_add=True)
    unique_code = models.CharField(max_length=20, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.unique_code:
            last = ExportDocument.objects.order_by('-id').first()
            next_id = last.id + 1 if last else 1
            self.unique_code = f"EXP{next_id:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.unique_code

# -----------------------------------------
# ატვირთული Excel ფაილის თითოეული row-ის მოდელი
# -----------------------------------------
class ExportLineItem(models.Model):
    export = models.ForeignKey(ExportDocument, on_delete=models.CASCADE, related_name='line_items')
    export_code = models.CharField(max_length=20)
    data = models.JSONField()

    def __str__(self):
        return f"Item of {self.export_code}"
