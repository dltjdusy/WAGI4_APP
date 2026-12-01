from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    # DRF가 처리하지 못한 예외는 기존 Django 처리 방식에 맡긴다.
    if response is None:
        return None

    status_code = response.status_code
    error_data = response.data

    if status_code == 400:
        message = "입력값이 올바르지 않습니다."
        data = error_data

    elif status_code == 401:
        message = "인증이 필요하거나 인증 정보가 유효하지 않습니다."
        data = {}

    elif status_code == 403:
        message = "해당 요청에 대한 권한이 없습니다."
        data = {}

    elif status_code == 404:
        message = "요청한 리소스를 찾을 수 없습니다."
        data = {}

    else:
        message = "요청 처리 중 오류가 발생했습니다."
        data = error_data if isinstance(error_data, dict) else {}

    response.data = {
        "status": status_code,
        "message": message,
        "data": data
    }

    return response
