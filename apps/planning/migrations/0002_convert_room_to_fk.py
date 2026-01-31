# Generated migration for room CharField to ForeignKey conversion
from django.db import migrations, models
import django.db.models.deletion


def convert_room_names_to_fk(apps, schema_editor):
    """Convert room names (CharField) to Room ForeignKey"""
    Assignment = apps.get_model('planning', 'Assignment')
    Room = apps.get_model('rooms', 'Room')
    
    for assignment in Assignment.objects.all():
        # Find the room by name
        try:
            room = Room.objects.get(name=assignment.room_temp)
            assignment.room_fk = room
            assignment.save()
        except Room.DoesNotExist:
            # If room doesn't exist, create it
            room = Room.objects.create(name=assignment.room_temp, group=assignment.group or 'Multi')
            assignment.room_fk = room
            assignment.save()


class Migration(migrations.Migration):

    dependencies = [
        ('planning', '0001_initial'),
        ('rooms', '0001_initial'),
    ]

    operations = [
        # Step 1: Rename current room field to room_temp
        migrations.RenameField(
            model_name='assignment',
            old_name='room',
            new_name='room_temp',
        ),
        
        # Step 2: Add new room ForeignKey field (nullable for now)
        migrations.AddField(
            model_name='assignment',
            name='room_fk',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='assignments_temp',
                to='rooms.room'
            ),
        ),
        
        # Step 3: Copy data from room_temp to room_fk
        migrations.RunPython(convert_room_names_to_fk),
        
        # Step 4: Remove old room_temp field
        migrations.RemoveField(
            model_name='assignment',
            name='room_temp',
        ),
        
        # Step 5: Rename room_fk to room
        migrations.RenameField(
            model_name='assignment',
            old_name='room_fk',
            new_name='room',
        ),
        
        # Step 6: Make room non-nullable
        migrations.AlterField(
            model_name='assignment',
            name='room',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='assignments',
                to='rooms.room'
            ),
        ),
    ]
