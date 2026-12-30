from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return response

    payload = {"detail": "Ошибка запроса", "errors": {}}
    data = response.data
    if isinstance(data, dict):
        if "detail" in data and len(data) == 1:
            payload["detail"] = data["detail"]
        else:
            payload["detail"] = data.get("detail", "Проверьте заполнение полей")
            payload["errors"] = {k: v for k, v in data.items() if k != "detail"}
    elif isinstance(data, list):
        payload["detail"] = data[0] if data else payload["detail"]
        payload["errors"] = {"non_field_errors": data}
    else:
        payload["detail"] = str(data)
    response.data = payload
    return response
