from rest_framework.response import Response


def success_response(message, data=None, status_code=200):
    return Response(
        {
            "status": status_code,
            "message": message,
            "data": data if data is not None else {}
        },
        status=status_code
    )