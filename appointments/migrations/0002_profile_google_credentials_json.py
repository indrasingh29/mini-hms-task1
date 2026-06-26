from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("appointments", "0001_initial")]
    operations = [migrations.AddField(model_name="profile", name="google_credentials_json", field=models.TextField(blank=True))]
