from datetime import datetime
from mongoengine import (
    Document,
    StringField,
    IntField,
    FloatField,
    DateTimeField,
    ReferenceField,
)


class Product(Document):
    name = StringField(required=True)
    description = StringField()
    category = ReferenceField("ProductCategory", null=True)
    price = FloatField(requested=True, min_value=0)
    brand = StringField(required=True)
    quantity = IntField(requested=True, min_value=0)

    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {"indexes": ["brand", "category", "-updated_at"]}
