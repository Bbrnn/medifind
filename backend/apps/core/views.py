from django.shortcuts import render

from django.http import JsonResponse


def health_check(request):
    """
    Simple API health-check endpoint.
    Confirms that the MediFind backend is responding.
    """
    return JsonResponse({
        "message": "MediFind API is running!",
        "status": "success"
    })