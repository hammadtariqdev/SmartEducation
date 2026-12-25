from django.db import migrations


def approve_existing_teachers(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    User.objects.filter(role="teacher").update(teacher_status="approved")


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_user_teacher_status"),
    ]

    operations = [
        migrations.RunPython(
            approve_existing_teachers,
            migrations.RunPython.noop,
        ),
    ]
