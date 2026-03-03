from rest_framework import serializers

class ContractSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    title = serializers.CharField(max_length=255)
    company = serializers.CharField(max_length=255)
    client_name = serializers.CharField(max_length=255)
    contract_type = serializers.CharField(max_length=50, default='individual')
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    salary = serializers.FloatField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    status = serializers.CharField(max_length=50, required=False)
    created_at = serializers.DateTimeField(required=False)

class SearchSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=255)

class ChatSerializer(serializers.Serializer):
    message = serializers.CharField()
    chat_id = serializers.CharField(required=False, allow_null=True)