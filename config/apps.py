"""AppConfigs de Django adaptados a MongoDB.

MongoDB no soporta los campos AutoField/BigAutoField de SQL, por lo que los
apps de Django que tienen modelos (admin, auth, contenttypes y sessions)
deben usar ``ObjectIdAutoField`` como campo primario automático.
"""

from django.contrib.admin.apps import AdminConfig
from django.contrib.auth.apps import AuthConfig
from django.contrib.contenttypes.apps import ContentTypesConfig
from django.contrib.sessions.apps import SessionsConfig


class MongoAdminConfig(AdminConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"


class MongoAuthConfig(AuthConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"


class MongoContentTypesConfig(ContentTypesConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"


class MongoSessionsConfig(SessionsConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"
