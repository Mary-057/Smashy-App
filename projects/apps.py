from django.apps import AppConfig


class ProjectsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'projects'

    def ready(self):
        import os
        # Prevent scheduler from running twice in development due to the reloader
        if os.environ.get('RUN_MAIN', None) == 'true':
            from . import scheduler
            scheduler.start()
