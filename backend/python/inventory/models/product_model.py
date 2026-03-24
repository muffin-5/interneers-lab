from datetime import datetime
from mongoengine import Document, StringField, IntField, FloatField, DateTimeField


class Product(Document):
    name = StringField(required=True)
    description = StringField()
    category = StringField()
    price = FloatField(requested=True)
    brand = StringField()
    quantity = IntField(requested=True)

    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
