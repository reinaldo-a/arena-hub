from django.db import migrations


def cadastrar_modalidades(apps, schema_editor):
    modalidade = apps.get_model('modalidades', 'Modalidade')
    modalidades = modalidade.objects.using(schema_editor.connection.alias)
    for nome in ('Futebol', 'Baralho', 'Sinuca'):
        if not modalidades.filter(nome__iexact=nome).exists():
            modalidades.create(nome=nome)


class Migration(migrations.Migration):
    dependencies = [('modalidades', '0001_initial')]
    operations = [migrations.RunPython(cadastrar_modalidades, migrations.RunPython.noop)]
