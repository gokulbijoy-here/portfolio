from django.db import migrations


def replace_recruiter_agent(apps, schema_editor):
    Project = apps.get_model("projects", "Project")
    projects = Project.objects.using(schema_editor.connection.alias)
    project = projects.select_for_update().filter(slug="recruiter-agent").first()
    if project is None:
        return
    if project.title != "Recruiter Agent" or projects.filter(title__iexact="ApplyPilot").exists():
        raise RuntimeError("Project records changed. Review before replacing Recruiter Agent.")
    project.title = "ApplyPilot"
    project.slug = "applypilot"
    project.short_description = "Track job applications and interview progress in one place."
    project.description = (
        "ApplyPilot is an AI job application agent that helps you keep track of applications and interviews."
    )
    project.live_url = "https://applypilot.d2m66dnnqrws1c.amplifyapp.com/"
    project.github_url = ""
    project.save(using=schema_editor.connection.alias)


class Migration(migrations.Migration):
    dependencies = [("projects", "0001_initial")]
    operations = [migrations.RunPython(replace_recruiter_agent, migrations.RunPython.noop)]
