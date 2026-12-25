from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

    def validate_parent(self, value):
        if value is None:
            return value

        # A category cannot be its own parent.
        if self.instance and value.id == self.instance.id:
            raise serializers.ValidationError(
                "A category cannot be its own parent."
            )

        # Allow only one level of subcategories.
        if value.parent is not None:
            raise serializers.ValidationError(
                "A subcategory cannot have another subcategory."
            )

        return value


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(
        source='category.name',
        read_only=True
    )

    class Meta:
        model = Product
        fields = '__all__'

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Product price cannot be negative."
            )
        return value