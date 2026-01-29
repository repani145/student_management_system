from django.shortcuts import render
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from rest_framework.response import Response
from .exceptions import SerializerError
from .validators import UserLoginValidator
from rest_framework_simplejwt.tokens import RefreshToken

# Create your views here.
class LoginPage(APIView):

    # def get(self,request):
    #     return render(request,'login_page.html')
    
    def post(self,request):
        context = {
            "success":1,
            "message":"logged successfully!",
            "data":[]
        }
        validator = UserLoginValidator(data=request.data)
        if not validator.is_valid():
            raise SerializerError(validator.errors)
        request_params = validator.validated_data
        auth_user = authenticate(request,username=request_params['username'],password=request_params['password'])
        token = RefreshToken.for_user(auth_user)
        context['refresh_token']=str(token)
        context['access_token']=str(token.access_token)
        return Response(context)
        
