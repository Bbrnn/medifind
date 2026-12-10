from rest_framework.decorators import api_view
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, inline_serializer
from drf_spectacular.types import OpenApiTypes

@extend_schema(
    responses={200: inline_serializer(
        "HealthCheck",
        fields={
            "status": OpenApiTypes.STR,
            "timestamp": OpenApiTypes.DATETIME,
        },
    )},
)

@api_view(['GET'])
def health_check(request):
    return Response({
        "message": "MediFind API is running!",
        "status": "success"
        
    })