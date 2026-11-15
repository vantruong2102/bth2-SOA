
class ProductDatabaseRouter:

    def db_for_read(self, model, **hints):
        if model._meta.app_label == 'products':
            return 'product_db'

        return None

    def db_for_write(self, model, **hints):
        if model._meta.app_label == 'products':
            return 'product_db'

        return None

    def allow_relation(self, obj1, obj2, **hints):
        if (
            obj1._meta.app_label == 'products'
            or obj2._meta.app_label == 'products'
        ):
            return (
                obj1._meta.app_label == 'products'
                and obj2._meta.app_label == 'products'
            )

        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if app_label == 'products':
            return db == 'product_db'

        if db == 'product_db':
            return False

        return None


class OrderDatabaseRouter:

    def db_for_read(self, model, **hints):
        if model._meta.app_label == 'orders':
            return 'orders'

        return None

    def db_for_write(self, model, **hints):
        if model._meta.app_label == 'orders':
            return 'orders'

        return None

    def allow_relation(self, obj1, obj2, **hints):
        if (
            obj1._meta.app_label == 'orders'
            or obj2._meta.app_label == 'orders'
        ):
            return (
                obj1._meta.app_label == 'orders'
                and obj2._meta.app_label == 'orders'
            )

        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if app_label == 'orders':
            return db == 'orders'

        if db == 'orders':
            return False

        return None
