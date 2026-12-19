import logging

from django.http import HttpResponse

logger = logging.getLogger(__name__)


class MyMiddleware:

    # get_response is the next step in the chain.
    def __init__(self, get_response):
        self.get_response = get_response

    # Name of this method has be to __call__
    def __call__(self, request):
        # Our Logic = Block COPY requests
        logger.info(f"Request: {request.method} {request.path}")
        if request.method == "COPY":
            return HttpResponse("Not allowed", status=405)
        # Go ahead
        response = self.get_response(request)
        response["MyHeader"] = "Shantanu"
        return response
