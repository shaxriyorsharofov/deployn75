from django.shortcuts import render
from rest_framework.generics import CreateAPIView, UpdateAPIView
from rest_framework import permissions, status
from .serializers import SignUpSerializer, UserChangeInfoSerializer, UserPhotoStatusSerializer\
    , LoginSerializer, ResetPasswordSerializer, ForgotPasswordSerializer
from .models import CustomUser, NEW, CODE_VERIFY, DONE, PHOTO_DONE, VIA_EMAIL, VIA_PHONE
from rest_framework.views import APIView
from datetime import datetime
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
# Create your views here.


class SignUpView(CreateAPIView):
    permission_classes = (permissions.AllowAny, )
    serializer_class = SignUpSerializer
    queryset = CustomUser
    

class CodeVerifyView(APIView):
    permission_classes = (permissions.IsAuthenticated, )
    def post(self, request):
        user = request.user
        code = self.request.data.get('code')
        
        codes = user.verify_codes.filter(code = code, expiration_time__gte = datetime.now(), is_active=False)
        if not codes.exists():
            raise ValidationError({"message": 'Kodingiz xato yoki eskirgan', 'status': status.HTTP_400_BAD_REQUEST})
        else:
            codes.update(is_active = True)
    
        user.auth_status = CODE_VERIFY
        user.save()
            
        response_data = {
            'message': 'Kod tasdiqlandi',
            'status': status.HTTP_200_OK,
            'access': user.token()['access'],
            'refresh': user.token()['refresh']
        }    
        return Response(response_data)
    
    
class GetNewCodeView(APIView):
    permission_classes = (permissions.IsAuthenticated, )

    def get(self, request):
        
        user = request.user  #13:50  13:53    13:52
        code = user.verify_codes.filter(expiration_time__gte = datetime.now(), is_active=False)
        if code.exists():
            raise ValidationError({"message": 'Sizda hali active kod bor', 'status': status.HTTP_400_BAD_REQUEST})
        else:
            if user.auth_type == VIA_EMAIL:
                code = user.generate_code(VIA_EMAIL)
                print(code, '|||||||||||||||||||||||||||||||||||||||||||||')
                #send_mail(user.email, code)
            elif user.auth_type == VIA_PHONE:
                code = user.generate_code(VIA_PHONE)
                print(code, '|||||||||||||||||||||||||||||||||||||||||||||')
        response_data = {
            'message': 'Kod yuborildi',
            'status': status.HTTP_201_CREATED,
            }    
        return Response(response_data)
        
        

class UserChangeInfoView(APIView):
    permission_classes = (permissions.IsAuthenticated, )
    def put(self, request):
        user = request.user
        serializer = UserChangeInfoSerializer(data= request.data)
        serializer.is_valid(raise_exception=True)
        serializer.update(instance=user, validated_data=serializer.validated_data)
        
        response = {
            'message': "Malumotlaringiz qo'shildi.",
            'status': status.HTTP_200_OK,
            'access': user.token()['access'],
            'refresh': user.token()['refresh'],
        }
        return Response(response)
    

class UserPhotoStatusView(APIView):
    permission_classes = (permissions.IsAuthenticated, )
    def patch(self, request):
        user = request.user
        serializer = UserPhotoStatusSerializer(data= request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.update(instance=user, validated_data=serializer.validated_data)
        
        response = {
            'message': "Rasm qo'shildi.",
            'status': status.HTTP_200_OK,
            'access': user.token()['access'],
            'refresh': user.token()['refresh'],
        }
        return Response(response)
    

class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    
    
class LogoutView(APIView):
    permission_classes = (permissions.IsAuthenticated, )
    
    def post(self, request):
        refresh = self.request.data.get('refresh', None)      
        try:
            refresh_token = RefreshToken(refresh)
            refresh_token.blacklist()
        except Exception as e:
            raise ValidationError(detail=f'Xatolik: {e}')
        
        else:
            response_data = {
                'status': status.HTTP_200_OK,
                'message': 'Tizimdan chiqdingiz'
            }            
            
            return Response(response_data)
        
class LoginRefresh(APIView):
    permission_classes = (permissions.AllowAny, )
    def get(self, request):
        refresh = self.request.data.get('refresh', None)      
        try:
            refresh_token = RefreshToken(refresh)
        except Exception as e:
            raise ValidationError(detail=f'Xatolik: {e}')
        else:
            response_data = {
                'status': status.HTTP_201_CREATED,
                'access': str(refresh_token.access_token)
            }            
            
            return Response(response_data)        
        
class ForgotPasswordView(APIView):
    permission_classes = (permissions.AllowAny, )

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            return Response(serializer.validated_data)

class ResetPasswordView(APIView):
    permission_classes = (permissions.IsAuthenticated, )

    def post(self, request):
        user = self.request.user
        if user.auth_status != CODE_VERIFY:
            raise ValidationError("Avval kodni tasdiqlashingiz kerak.")

        serializer = ResetPasswordSerializer(instance=user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        user.auth_status = DONE
        user.save()

        return Response({
            'status': True,
            'message': "Parolingiz muvaffaqiyatli o'zgartirildi.",
            'access': user.token()['access'],
            'refresh': user.token()['refresh']
        }, status=status.HTTP_200_OK)        